/* Copy bandwidth and memory, measured (bench.h). Reads the game's memory, never writes it.
 *
 * v0.3: the DMA engine's tests are their own suite (dmae_suite, below; `[dmae]` lines): run 2's DMA copies were all wrong,
 * most likely because this plugin's heap is where the GPU can't reach. bench=dma (rb_probe.ini) runs that suite alone.
 *
 * v0.2 adds, after run 1 (CPU copies of 1 - 4 MiB at 72 MB/s with memcpy and 152 MB/s with dcbz, reads at 200 MB/s on every
 * core, from the game's MEM2 as from plugin memory: the speed of a core that waits for each 32-byte line):
 *   - software prefetch (dcbt N lines ahead) for a copy (with dcbz on the destination) and for a read, N = 2, 4, 8, 16;
 *   - a write-only pass (dcbz + stores), to split a copy's cost into its read and its write;
 *   - the locked cache's DMA (coreinit's LC API): memory -> locked cache (load only), memory -> locked cache -> CPU stores,
 *     and memory -> locked cache -> memory, in 1 KiB chunks (one 32-block request each), double-buffered in 2 KiB of the
 *     16 KiB: the game holds 14 KiB of it per core at times (0x036F754C, which traps if LCAlloc fails), so an LC test runs
 *     only while nobody holds any of it and takes it for that one measurement (lc_measure);
 *   - the DMA engine (DMAECopyMem, run 2's default), now in 64 KiB requests and only on buffers whose every 4 KiB page the
 *     system translates to one contiguous physical range (v0.3: replaced by dmae_suite);
 *   - a check of every copy's result (the destination against the source; a read's sum against a plain read's);
 *   - whether each buffer is cached (a re-read of 16 KiB) and its physical address;
 *   - Aroma's mapped memory's free space in all, not only its biggest block.
 * The tests run only while the game sits in a menu (no load, no battle): they pause otherwise. */
#include "bench.h"

#include "coretime.h"
#include "dcheck.h"
#include "fstats.h"
#include "ghash.h"
#include "logbuf.h"

#include <coreinit/cache.h>
#include <coreinit/core.h>
#include <coreinit/memexpheap.h>
#include <coreinit/memheap.h>
#include <coreinit/memory.h>
#include <coreinit/memorymap.h>
#include <coreinit/thread.h>
#include <coreinit/time.h>
#include <dmae/mem.h>
#include <dmae/sync.h>
#include <memory/mappedmemory.h>

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* coreinit's locked-cache API. coreinit.rpl exports it and wut's stub library (libwut.a, May 2024) links it, but wut's headers
 * of that date don't declare it; these are the Cafe SDK's signatures, as decaf-emu's coreinit_lockedcache.h has them. A
 * "block" is one 32-byte line; a request moves 1 - 127 blocks (this file uses 32: 1 KiB). */
BOOL LCHardwareIsAvailable(void);
void *LCAlloc(uint32_t size);
void LCDealloc(void *addr);
uint32_t LCGetMaxSize(void);
uint32_t LCGetAllocatableSize(void);
uint32_t LCGetUnallocated(void);
BOOL LCEnableDMA(void);
void LCDisableDMA(void);
BOOL LCIsDMAEnabled(void);
uint32_t LCGetDMAQueueLength(void);
void LCLoadDMABlocks(void *lc, const void *mem, uint32_t blocks);
void LCStoreDMABlocks(void *mem, const void *lc, uint32_t blocks);
void LCWaitDMAQueue(uint32_t length);

#define MB (1024u * 1024u)
#define REPS 7
/* The locked cache is the game's too: per core, 0x036F754C takes 0x3800 bytes (14 KiB) of the 16 KiB with LCAlloc and traps
 * (twu) when it gets nothing, and its jobs (0x0333D880 -> 0x033744AC) take whatever is unallocated. So the tests take 2 KiB
 * (two 1 KiB chunks), which leaves the game its 14 KiB, only on a core where nobody holds any of it, and only for one
 * measurement at a time (lc_measure). */
#define LC_CHUNK 1024u
#define LC_REQ_BLOCKS 32u          /* one request a chunk */
#define LC_BUF (2u * LC_CHUNK)
#define DMAE_REQ (64u * 1024u)     /* the DMA engine's requests: 64 KiB (16384 words) each */

static OSThread sThread __attribute__((aligned(16)));
static uint8_t sStack[0x8000] __attribute__((aligned(16)));
static volatile int sRunning = 0, sStop = 0, sCreated = 0;
static rbp_bench_cfg sCfg;
static uint64_t sPausedUs = 0;

static uint64_t us_since(uint64_t t0) {
    return OSTicksToMicroseconds(rbp_tb() - t0);
}

static inline void dcbz(void *p) {
    __asm__ volatile("dcbz 0,%0" : : "r"(p) : "memory");
}
static inline void dcbt(const void *p) {
    __asm__ volatile("dcbt 0,%0" : : "r"(p));
}

/* 32-byte lines: dcbz the destination line (no read of it from memory), then copy it */
static void copy_dcbz(void *dst, const void *src, uint32_t n) {
    uint32_t *d = (uint32_t *) dst;
    const uint32_t *s = (const uint32_t *) src;
    for (uint32_t i = 0; i < n / 32; i++, d += 8, s += 8) {
        dcbz(d);
        d[0] = s[0]; d[1] = s[1]; d[2] = s[2]; d[3] = s[3];
        d[4] = s[4]; d[5] = s[5]; d[6] = s[6]; d[7] = s[7];
    }
}

/* the same with the source's line `ahead` lines on asked for (dcbt: a hint, the core goes on while the line comes) */
static void copy_pf(void *dst, const void *src, uint32_t n, uint32_t ahead) {
    uint32_t *d = (uint32_t *) dst;
    const uint32_t *s = (const uint32_t *) src;
    const uint32_t lines = n / 32;
    for (uint32_t i = 0; i < ahead && i < lines; i++)
        dcbt(s + 8 * i);
    for (uint32_t i = 0; i < lines; i++, d += 8, s += 8) {
        if (i + ahead < lines)
            dcbt(s + 8 * ahead);
        dcbz(d);
        d[0] = s[0]; d[1] = s[1]; d[2] = s[2]; d[3] = s[3];
        d[4] = s[4]; d[5] = s[5]; d[6] = s[6]; d[7] = s[7];
    }
}

static volatile uint32_t sSink;
static uint32_t read_only(const void *src, uint32_t n) {
    const uint32_t *s = (const uint32_t *) src;
    uint32_t x = 0;
    for (uint32_t i = 0; i < n / 4; i += 8)   /* one word per 32-byte line: the line's fetch is the cost */
        x += s[i];
    return x;
}

static uint32_t read_pf(const void *src, uint32_t n, uint32_t ahead) {
    const uint32_t *s = (const uint32_t *) src;
    const uint32_t lines = n / 32;
    uint32_t x = 0;
    for (uint32_t i = 0; i < ahead && i < lines; i++)
        dcbt(s + 8 * i);
    for (uint32_t i = 0; i < lines; i++, s += 8) {
        if (i + ahead < lines)
            dcbt(s + 8 * ahead);
        x += s[0];
    }
    return x;
}

static void write_only(void *dst, uint32_t n) {
    uint32_t *d = (uint32_t *) dst;
    for (uint32_t i = 0; i < n / 32; i++, d += 8) {
        dcbz(d);
        d[0] = i; d[1] = i; d[2] = i; d[3] = i; d[4] = i; d[5] = i; d[6] = i; d[7] = i;
    }
}

/* ---- the locked cache: two 1 KiB halves (sLc) of this core's locked cache */
static uint8_t *sLc = NULL;

static void lc_load(uint8_t *lc, const uint8_t *mem) {
    LCLoadDMABlocks(lc, mem, LC_REQ_BLOCKS);
}
static void lc_store(uint8_t *mem, const uint8_t *lc) {
    LCStoreDMABlocks(mem, lc, LC_REQ_BLOCKS);
}

/* memory -> locked cache, chunk after chunk into the two halves (a read by DMA: what the core would see of it is the last
 * chunk, checked after) */
static void lc_load_only(const uint8_t *src, uint32_t n) {
    for (uint32_t i = 0; i < n / LC_CHUNK; i++) {
        LCWaitDMAQueue(1);   /* the chunk before this half's last one done */
        lc_load(sLc + (i & 1) * LC_CHUNK, src + i * LC_CHUNK);
    }
    LCWaitDMAQueue(0);
}

/* memory -> locked cache by DMA, the next chunk on its way while the core stores this one to memory (dcbz + stores) */
static void lc_load_cpu(uint8_t *dst, const uint8_t *src, uint32_t n) {
    const uint32_t chunks = n / LC_CHUNK;
    lc_load(sLc, src);
    for (uint32_t i = 0; i < chunks; i++) {
        if (i + 1 < chunks)
            lc_load(sLc + ((i + 1) & 1) * LC_CHUNK, src + (i + 1) * LC_CHUNK);
        LCWaitDMAQueue(i + 1 < chunks ? 1 : 0);   /* this chunk's request done (the queue runs in order) */
        copy_dcbz(dst + i * LC_CHUNK, sLc + (i & 1) * LC_CHUNK, LC_CHUNK);
    }
}

/* memory -> locked cache -> memory, all by DMA: load chunk i + 1 into the other half, then store chunk i (in order: a half is
 * stored before it is loaded again) */
static void lc_copy(uint8_t *dst, const uint8_t *src, uint32_t n) {
    const uint32_t chunks = n / LC_CHUNK;
    lc_load(sLc, src);
    for (uint32_t i = 0; i < chunks; i++) {
        LCWaitDMAQueue(2);   /* at most the last load and store still queued */
        if (i + 1 < chunks)
            lc_load(sLc + ((i + 1) & 1) * LC_CHUNK, src + (i + 1) * LC_CHUNK);
        lc_store(dst + i * LC_CHUNK, sLc + (i & 1) * LC_CHUNK);
    }
    LCWaitDMAQueue(0);
}

typedef enum {
    M_MEMCPY, M_DCBZ, M_PFCOPY, M_READ, M_PFREAD, M_WRITE, M_HASH, M_MEMCMP, M_LCLOAD, M_LCCPU, M_LCCOPY
} method_t;
static const char *MNAME[] = {"memcpy", "dcbz copy", "dcbt+dcbz copy", "read only", "dcbt read", "write only (dcbz)",
                              "hash (G's HashBytes)", "memcmp", "LC DMA load only", "LC DMA load + CPU store",
                              "LC DMA copy"};

static int is_dma(method_t m) {
    return m == M_LCLOAD || m == M_LCCPU || m == M_LCCOPY;
}
static int has_dst(method_t m) {
    return m == M_MEMCPY || m == M_DCBZ || m == M_PFCOPY || m == M_WRITE || m == M_LCCPU || m == M_LCCOPY;
}

/* one run, timed; returns the read methods' sum */
static uint32_t run(method_t m, uint32_t ahead, uint8_t *dst, const uint8_t *src, uint32_t n) {
    switch (m) {
        case M_MEMCPY: memcpy(dst, src, n); break;
        case M_DCBZ: copy_dcbz(dst, src, n); break;
        case M_PFCOPY: copy_pf(dst, src, n, ahead); break;
        case M_READ: return read_only(src, n);
        case M_PFREAD: return read_pf(src, n, ahead);
        case M_WRITE: write_only(dst, n); break;
        case M_HASH: return (uint32_t) rbp_hash_bytes(src, n, 0);
        case M_MEMCMP: return (uint32_t) memcmp(dst, src, n);
        case M_LCLOAD: lc_load_only(src, n); break;
        case M_LCCPU: lc_load_cpu(dst, src, n); break;
        case M_LCCOPY: lc_copy(dst, src, n); break;
    }
    return 0;
}

/* the words of a and b that differ */
static uint32_t differ(const uint8_t *a, const uint8_t *b, uint32_t n) {
    if (!memcmp(a, b, n))
        return 0;
    uint32_t c = 0;
    for (uint32_t i = 0; i < n / 4; i++)
        c += ((const uint32_t *) a)[i] != ((const uint32_t *) b)[i];
    return c;
}

static int wait_calm(void) {
    if (!sCfg.calm)
        return !sStop;
    uint64_t t0 = rbp_tb();
    int waited = 0;
    while (!sStop && !sCfg.calm()) {
        OSSleepTicks(OSMillisecondsToTicks(100));
        if (++waited == 1800) {
            /* 3 minutes with no calm menu (a menu that runs slower than 50 passes a second would look like a load): go on */
            rbp_log(RBP_LOG_PROBE, "[bench] no calm menu for 3 minutes: the tests go on without waiting for one");
            sCfg.calm = NULL;
            break;
        }
    }
    if (waited)
        sPausedUs += us_since(t0);
    return !sStop;
}

/* REPS runs: the median, the minimum and the first (cold) run in us; the DMA methods' cache work (the source's flush, the
 * destination's flush before and invalidate after) apart, a run's average. The first run's result is checked: the
 * destination against the source (exact: plugin memory; the game's own data may change while it is copied, so a game
 * source's differing words are only counted), a read's sum against a plain read's, the locked cache's last chunk. */
static void measure_now(int core, method_t m, uint32_t ahead, const char *what, uint8_t *dst, const uint8_t *src, uint32_t n,
                        int exact) {
    uint64_t t[REPS], first = 0, flush = 0, inval = 0;
    char res[160] = "";
    if (has_dst(m)) {
        memset(dst, 0xC3, n);   /* poison: a copy that doesn't happen is seen */
        if (is_dma(m))
            DCFlushRange(dst, n);
    }
    const uint32_t ref = (m == M_READ || m == M_PFREAD) && exact ? read_only(src, n) : 0;
    int r;
    for (r = 0; r < REPS && !sStop; r++) {
        if (is_dma(m)) {
            uint64_t f0 = rbp_tb();
            DCFlushRange((void *) src, n);   /* the source's lines in memory (no value changes) */
            if (has_dst(m) && m != M_LCCPU)
                DCFlushRange(dst, n);         /* no dirty line of the destination left to land on the DMA's data */
            flush += us_since(f0);
        }
        uint64_t t0 = rbp_tb();
        uint32_t sum = run(m, ahead, dst, src, n);
        t[r] = us_since(t0);
        sSink = sum;
        if (m == M_LCCOPY) {
            uint64_t i0 = rbp_tb();
            DCInvalidateRange(dst, n);
            inval += us_since(i0);
        }
        if (r == 0) {
            first = t[0];
            if ((m == M_READ || m == M_PFREAD) && exact)
                snprintf(res, sizeof(res), "; check %s", sum == ref ? "ok" : "WRONG (the sum differs from a plain read's)");
            else if (m == M_LCLOAD) {
                const uint32_t last = n / LC_CHUNK - 1;
                const uint32_t d = differ(sLc + (last & 1) * LC_CHUNK, src + last * LC_CHUNK, LC_CHUNK);
                if (exact)
                    snprintf(res, sizeof(res), "; check %s (the locked cache's last chunk)", d ? "WRONG" : "ok");
                else
                    snprintf(res, sizeof(res), "; the last chunk: %u words differ (the game may change it meanwhile)", d);
            } else if (has_dst(m) && m != M_WRITE && m != M_MEMCMP) {
                uint32_t d = differ(dst, src, n);
                if (exact)
                    snprintf(res, sizeof(res), d ? "; check WRONG: %u of %u words differ" : "; check ok", d, n / 4);
                else
                    snprintf(res, sizeof(res), "; %u of %u words differ from the source after the copy (the game writes its "
                             "data meanwhile)", d, n / 4);
            }
        }
    }
    if (r < REPS)
        return;
    uint64_t mn = t[0];
    for (int i = 1; i < REPS; i++)
        if (t[i] < mn)
            mn = t[i];
    uint64_t med = rbp_median_u64(t, REPS);
    char name[40], cache[96] = "";
    if (m == M_PFCOPY || m == M_PFREAD)
        snprintf(name, sizeof(name), "%s, %u ahead", MNAME[m], (unsigned) ahead);
    else
        snprintf(name, sizeof(name), "%s", MNAME[m]);
    if (is_dma(m))
        snprintf(cache, sizeof(cache), "; a run's cache work apart: flush %llu us, invalidate %llu us",
                 (unsigned long long) (flush / REPS), (unsigned long long) (inval / REPS));
    rbp_log(RBP_LOG_PROBE, "[bench] core %d | %s | %s | %u KiB: median %llu us (%u MB/s), min %llu, first %llu%s%s", core, name,
            what, (unsigned) (n / 1024), (unsigned long long) med, (unsigned) rbp_mbps(n, med), (unsigned long long) mn,
            (unsigned long long) first, cache, res);
}

static void measure(int core, method_t m, uint32_t ahead, const char *what, uint8_t *dst, const uint8_t *src, uint32_t n,
                    int exact) {
    if (wait_calm())
        measure_now(core, m, ahead, what, dst, src, n, exact);
}

/* one LC measurement: only if nobody holds any of this core's locked cache and its DMA is off; the DMA on and 2 KiB taken for
 * the measurement only; after it, the DMA off again unless the game took some of the locked cache meanwhile (then it is left
 * on, as the game wants it) */
static uint32_t sLcSkipped[3], sLcLeftOn = 0;
static void lc_measure(int core, method_t m, const char *what, uint8_t *dst, const uint8_t *src, uint32_t n, int exact) {
    if (!wait_calm())
        return;
    const uint32_t mx = LCGetMaxSize(), un = LCGetUnallocated();
    const BOOL en = LCIsDMAEnabled();
    if (en || un != mx || mx < LC_BUF) {
        if (!sLcSkipped[core]++)
            rbp_log(RBP_LOG_PROBE, "[bench] core %d: the locked cache is in use (%u of %u bytes unallocated, DMA %s): an LC test "
                    "skipped", core, (unsigned) un, (unsigned) mx, en ? "on" : "off");
        return;
    }
    if (!LCEnableDMA()) {
        if (!sLcSkipped[core]++)
            rbp_log(RBP_LOG_PROBE, "[bench] core %d: LCEnableDMA refused: an LC test skipped", core);
        return;
    }
    sLc = (uint8_t *) LCAlloc(LC_BUF);
    if (!sLc) {
        LCDisableDMA();
        if (!sLcSkipped[core]++)
            rbp_log(RBP_LOG_PROBE, "[bench] core %d: LCAlloc(%u) failed: an LC test skipped", core, (unsigned) LC_BUF);
        return;
    }
    measure_now(core, m, 0, what, dst, src, n, exact);
    LCDealloc(sLc);
    sLc = NULL;
    if (LCGetUnallocated() == LCGetMaxSize()) {
        LCDisableDMA();
    } else if (!sLcLeftOn++) {
        rbp_log(RBP_LOG_PROBE, "[bench] core %d: the game took the locked cache during an LC test: its DMA left on", core);
    }
}

/* the biggest block an allocator gives, found by halving (then freed at once) */
static uint32_t biggest(void *(*alloc)(uint32_t, int32_t), void (*release)(void *)) {
    uint32_t lo = 0, hi = 256 * MB;
    while (hi - lo > MB / 8) {
        uint32_t mid = lo + (hi - lo) / 2;
        void *p = alloc(mid, 64);
        if (p) {
            release(p);
            lo = mid;
        } else {
            hi = mid;
        }
    }
    return lo;
}

static void *mm_alloc(uint32_t n, int32_t a) {
    return MEMAllocFromMappedMemoryEx(n, a);
}
static void *mm_gx2_alloc(uint32_t n, int32_t a) {
    return MEMAllocFromMappedMemoryForGX2Ex(n, a);
}
static void mm_free(void *p) {
    MEMFreeToMappedMemory(p);
}

/* everything the mapped memory has free: its biggest block taken again and again (then all freed) */
static void mapped_free_total(void) {
    void *held[24];
    uint32_t n = 0, total = 0, sizes[24];
    while (n < 24) {
        uint32_t b = biggest(mm_alloc, mm_free);
        if (b < 256 * 1024)
            break;
        held[n] = MEMAllocFromMappedMemoryEx(b, 64);
        if (!held[n])
            break;
        sizes[n++] = b;
        total += b;
    }
    char list[200] = "";
    size_t o = 0;
    for (uint32_t i = 0; i < n && o + 12 < sizeof(list); i++)
        o += (size_t) snprintf(list + o, sizeof(list) - o, "%s%u", i ? " + " : "", (unsigned) (sizes[i] / 1024));
    for (uint32_t i = 0; i < n; i++)
        MEMFreeToMappedMemory(held[i]);
    rbp_log(RBP_LOG_PROBE, "[mem] Aroma's mapped memory free in all: %u KiB in blocks of 256 KiB or more (%s KiB)",
            (unsigned) (total / 1024), n ? list : "none");
}

void rbp_memory_report(const char *when) {
    uint32_t a1 = 0, s1 = 0, a2 = 0, s2 = 0, fa = 0, fs = 0;
    OSGetMemBound(OS_MEM1, &a1, &s1);
    OSGetMemBound(OS_MEM2, &a2, &s2);
    BOOL fg = OSGetForegroundBucket(&fa, &fs);
    MEMHeapHandle h = MEMGetBaseHeapHandle(MEM_BASE_HEAP_MEM2);
    uint32_t freeSz = h ? MEMGetTotalFreeSizeForExpHeap(h) : 0;
    uint32_t allocSz = h ? MEMGetAllocatableSizeForExpHeapEx(h, 4) : 0;
    rbp_log(RBP_LOG_PROBE,
            "[mem] %s: MEM1 0x%08x + %u KiB, MEM2 0x%08x + %u MiB, the foreground bucket %s0x%08x + %u KiB; the game's MEM2 base "
            "heap %p: %u KiB free, %u KiB in its biggest block (the game's own memory: not used by this plugin)",
            when, (unsigned) a1, (unsigned) (s1 / 1024), (unsigned) a2, (unsigned) (s2 / MB), fg ? "" : "(none) ",
            (unsigned) fa, (unsigned) (fs / 1024), (void *) h, (unsigned) (freeSz / 1024), (unsigned) (allocSz / 1024));
}

/* 1 when the system translates every 4 KiB page of [p, p + n) to one contiguous physical range (what a DMA needs: it is given
 * one physical address), and, for Aroma's memory, the same as Aroma's own translation */
static int phys_ok(const char *what, uint32_t p, uint32_t n, int aroma) {
    const uint32_t p0 = OSEffectiveToPhysical(p), m0 = aroma ? MemoryMappingEffectiveToPhysical(p) : 0;
    uint32_t bad = 0, firstBad = 0;
    for (uint32_t o = 0; o < n; o += 4096) {
        uint32_t q = OSEffectiveToPhysical(p + o);
        int ok = p0 && q == p0 + o && (!aroma || MemoryMappingEffectiveToPhysical(p + o) == q);
        if (!ok && !bad++)
            firstBad = o;
    }
    rbp_log(RBP_LOG_PROBE, "[bench] %s 0x%08x + %u KiB: physical 0x%08x (the system's), 0x%08x (Aroma's); %s", what, (unsigned) p,
            (unsigned) (n / 1024), (unsigned) p0, (unsigned) m0,
            bad ? "NOT one contiguous range the system knows: no DMA to or from it" : "every 4 KiB page contiguous: DMA allowed");
    if (bad)
        rbp_log(RBP_LOG_PROBE, "[bench]   %u pages fail, the first at +0x%x", (unsigned) bad, (unsigned) firstBad);
    return !bad;
}

/* whether a buffer is cached: a 16 KiB block read twice, the second time timed (a cache-inhibited one reads at a fraction of
 * this) */
static void cached_check(const char *what, const uint8_t *p) {
    sSink = read_only(p, 16384);
    uint64_t t0 = rbp_tb();
    for (int i = 0; i < 8; i++)
        sSink += read_only(p, 16384);
    uint64_t us = us_since(t0);
    uint32_t mbps = rbp_mbps(8u * 16384u, us);   /* one word read a line: the lines' bytes */
    rbp_log(RBP_LOG_PROBE, "[mem] %s %p: a 16 KiB block re-read at %u MB/s: %s", what, (const void *) p, (unsigned) mbps,
            mbps > 1000 ? "cached" : "looks cache-inhibited (or very slow)");
}

static void fill_pattern(uint8_t *p, uint32_t n) {
    uint32_t *w = (uint32_t *) p, x = 0x12345678u;
    for (uint32_t i = 0; i < n / 4; i++) {
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        w[i] = x;
    }
}

typedef struct {
    uint8_t *a, *b;           /* plugin memory: a source (a pattern) and a destination */
    uint8_t *da, *db;         /* DMA-able (a and b, or GPU-visible ones), NULL: none */
    const uint8_t *game;      /* the game's .data / .bss */
    int gameDma;              /* the game's range is one contiguous physical range */
    uint32_t n;
} bufs_t;

static void run_core(int core, int full, const bufs_t *B) {
    static const uint32_t sizes[] = {64 * 1024, 1 * MB, 4 * MB};
    static const uint32_t aheads[] = {2, 4, 8, 16};
    OSSetThreadAffinity(OSGetCurrentThread(), (OSThreadAttributes) (1u << core));
    OSYieldThread();
    const int lc = sCfg.lc && LCHardwareIsAvailable();
    if (sCfg.lc)
        rbp_log(RBP_LOG_PROBE, "[bench] core %d: the locked cache %s: max %u bytes, %u unallocated, DMA %s (for this thread)", core,
                lc ? "is available" : "ISN'T available (no LC tests)", (unsigned) LCGetMaxSize(), (unsigned) LCGetUnallocated(),
                LCIsDMAEnabled() ? "on" : "off");
    for (int si = 0; si < 3 && !sStop; si++) {
        const uint32_t n = sizes[si];
        if (n > B->n)
            break;
        const int game = B->game && n <= sCfg.game_src_size;
        measure(core, M_MEMCPY, 0, "plugin -> plugin", B->b, B->a, n, 1);
        measure(core, M_DCBZ, 0, "plugin -> plugin", B->b, B->a, n, 1);
        for (int k = 0; k < 4; k++)
            if (full || aheads[k] == 8)
                measure(core, M_PFCOPY, aheads[k], "plugin -> plugin", B->b, B->a, n, 1);
        measure(core, M_READ, 0, "plugin", NULL, B->a, n, 1);
        for (int k = 0; k < 4; k++)
            if (full || aheads[k] == 8)
                measure(core, M_PFREAD, aheads[k], "plugin", NULL, B->a, n, 1);
        if (full) {
            measure(core, M_HASH, 0, "plugin", NULL, B->a, n, 1);
            measure(core, M_MEMCMP, 0, "plugin vs plugin", B->b, B->a, n, 1);   /* b = a here: the last copy's */
            measure(core, M_WRITE, 0, "plugin", B->b, NULL, n, 1);
        }
        if (game) {
            if (full)
                measure(core, M_MEMCPY, 0, "game MEM2 -> plugin (a save)", B->b, B->game, n, 0);
            measure(core, M_DCBZ, 0, "game MEM2 -> plugin (a save)", B->b, B->game, n, 0);
            for (int k = 1; k < 4; k++)
                if (full || aheads[k] == 8)
                    measure(core, M_PFCOPY, aheads[k], "game MEM2 -> plugin (a save)", B->b, B->game, n, 0);
            if (full) {
                measure(core, M_READ, 0, "game MEM2", NULL, B->game, n, 0);
                measure(core, M_PFREAD, 8, "game MEM2", NULL, B->game, n, 0);
            }
        }
        /* every LC test reads (and the LC copy writes) memory by physical address: only buffers phys_ok() passed. The
         * first DMA of each kind on a core is announced and the log synced first: if it ever crashed, the line says where */
        if (lc && (B->da || (game && B->gameDma)) && si == 0) {
            rbp_log(RBP_LOG_PROBE, "[bench] core %d: the locked cache's DMA tests start", core);
            rbp_log_sync(1000);
        }
        if (lc && B->da) {
            if (full)
                lc_measure(core, M_LCLOAD, "DMA-able -> LC", NULL, B->da, n, 1);
            lc_measure(core, M_LCCPU, "DMA-able -> LC -> plugin", B->b, B->da, n, 1);
            lc_measure(core, M_LCCOPY, "DMA-able -> LC -> DMA-able", B->db, B->da, n, 1);
        }
        if (lc && game && B->gameDma) {
            if (full)
                lc_measure(core, M_LCLOAD, "game MEM2 -> LC", NULL, B->game, n, 0);
            lc_measure(core, M_LCCPU, "game MEM2 -> LC -> plugin (a save)", B->b, B->game, n, 0);
            if (B->db)
                lc_measure(core, M_LCCOPY, "game MEM2 -> LC -> DMA-able (a save)", B->db, B->game, n, 0);
        }
    }
}

/* ---- the DMA engine (v0.3). Run 2 (v0.2) copied between this plugin's heap buffers (physical 0x2F954000 / 0x31001000) and
 * from the game's .data into them in 64 KiB requests: every word of every destination differed from its source, at "3 GB/s".
 * Aroma's MemoryMappingModule says why that is likely (source/memory_mapping.h, mem_vals_video): "The GPU doesn't have access
 * to the 0x28000000 - 0x32000000 area", where its plugin heaps are; its GPU-visible heap (MEMAllocFromMappedMemoryForGX2Ex)
 * is the loader's shared heap at physical 0x1A020000 instead. The DMA engine is the GPU's. So v0.3 tries every buffer a
 * plugin may use without taking it from the game, each with its physical address: this plugin's heap, the GPU-visible heap,
 * the system heap (OSAllocFromSystem, coreinit's own heap at the bottom of the app's MEM2, not the game's: v0.4 takes a 4
 * or 16 KiB block for a few ms, dmae_app_range) and this plugin's .bss; the game's .data only as a source. Each test:
 *   - a DMAEFillMem and a DMAEFillMemPhys (the physical address given by this plugin: the simplest "does the engine write
 *     here at all", with and without dmae.rpl's own address translation), then copies (DMAECopyMem) between every pair;
 *   - 64 KiB requests as v0.2, and one request for the whole copy (the game itself submits whole copies of 64 KiB and up in
 *     one DMAECopyMem: 0x034007A0, which flushes both ranges, calls DMAECopyMem(dst, src, size / 4, 0) and DMAEWaitDone, and
 *     submits again while DMAEWaitDone returns 0): the per-request cost apart from the transfer;
 *   - the time to submit apart from the time to wait; DMAEWaitDone's result; the timestamps (returned, last submitted, retired);
 *   - the destination's words checked (dcheck.c): right, still the poison, zero, byte-swapped, or other data (then where its
 *     first words are in the source), and the first 4 words of source and destination at the start and at the last request;
 *   - a verdict first on the line: "OK, N MB/s" or "WRONG: ...: no speed". A wrong copy's time is no speed;
 *   - (v0.4) a wrong result read again, 2 ms later after a second DCInvalidateRange and on another core (the CPU's cache?).
 * A restore (the save copied back into a buffer standing in for the game's memory) is timed on the first kind the engine
 * writes correctly. The game's memory is never written: it is only a source. */
DMAETimeStamp DMAEGetLastSubmittedTimeStamp(void);   /* dmae.rpl exports them, wut links them, its headers don't declare them */
DMAETimeStamp DMAEGetRetiredTimeStamp(void);
uint32_t DMAEGetTimeout(void);

#define FILL_V 0xA1B2C3D4u        /* every byte different: its swaps differ from it */
#define FILL_VP 0x5A6B7C8Du       /* the physical-address fill's */
#define DMAE_BSS (64u * 1024u)
/* v0.4: the system heap's block (dmae_app_range): 16 KiB if its biggest free block is 64 KiB or more, 4 KiB if 16 KiB or more,
 * else none: three quarters of the biggest block always stay free, and the block goes back within milliseconds */
#define DMAE_SYS_BIG (16u * 1024u)
#define DMAE_SYS_SMALL (4u * 1024u)
static uint8_t sBss[DMAE_BSS] __attribute__((aligned(32)));   /* a cache line: the flush / invalidate stay on it (and the
                                                                    * loader places sections aligned to 64 bytes at most) */

enum { K_GPU, K_SYS, K_BSS, K_PLUGIN, K_GAME, K_N };   /* the order the tests go in: the likeliest to work first */
static const char *KNAME[K_N] = {"GPU-visible", "system heap", "plugin .bss", "plugin heap", "game .data"};

typedef struct {
    uint8_t *src, *dst;       /* read from (a pattern; the game's data for K_GAME) / written (the kind's second buffer, or src) */
    uint32_t n, srcPhys, dstPhys;
    int ok;                   /* every page translated, one contiguous range: DMA allowed */
    int gone;                 /* v0.4, the system heap's block: it was ok and its tests ran, then it was given back */
    int fill, fillPhys;       /* -1 not run, 0 wrong, 1 ok (64 KiB) */
    uint32_t inOk, inBad, outOk, outBad;   /* copies into / out of it: right / wrong */
    uint32_t bestMbps, bestKiB;
    char best[160];
} dkind_t;

typedef enum { D_COPY, D_FILL, D_FILLPHYS } dop_t;

typedef struct {
    uint64_t t, submit, wait;
    DMAETimeStamp ts0, ts, lastSub, retBefore, retAfter;
    BOOL done;
} drun_t;

static void dmae_run(dop_t op, uint8_t *dst, uint32_t dstPhys, const uint8_t *src, uint32_t n, uint32_t req, drun_t *r) {
    DMAETimeStamp ts = 0, ts0 = 0;
    r->retBefore = DMAEGetRetiredTimeStamp();
    const uint64_t t0 = rbp_tb();
    for (uint32_t o = 0; o < n; o += req) {
        const uint32_t k = n - o < req ? n - o : req;
        if (op == D_COPY)
            ts = DMAECopyMem(dst + o, src + o, k / 4, DMAE_SWAP_NONE);
        else if (op == D_FILL)
            ts = DMAEFillMem(dst + o, FILL_V, k / 4);
        else
            ts = DMAEFillMemPhys((void *) (dstPhys + o), FILL_VP, k / 4);
        if (!o)
            ts0 = ts;
    }
    const uint64_t t1 = rbp_tb();
    r->done = DMAEWaitDone(ts);
    const uint64_t t2 = rbp_tb();
    r->retAfter = DMAEGetRetiredTimeStamp();
    r->lastSub = DMAEGetLastSubmittedTimeStamp();
    r->ts0 = ts0;
    r->ts = ts;
    r->submit = OSTicksToMicroseconds(t1 - t0);
    r->wait = OSTicksToMicroseconds(t2 - t1);
    r->t = OSTicksToMicroseconds(t2 - t0);
}

static int words4(char *o, size_t sz, const char *tag, const uint8_t *p, uint32_t off) {
    const uint32_t *w = (const uint32_t *) (p + off);
    return snprintf(o, sz, "%s+0x%x %08x %08x %08x %08x", tag, (unsigned) off, (unsigned) w[0], (unsigned) w[1], (unsigned) w[2],
                    (unsigned) w[3]);
}

static void set_core(int core);

/* the checks of dst after a DMA (a copy against src, a fill against its value): 1 right; verdict's text in out */
static int dcheck_now(dop_t op, const uint8_t *dst, const uint8_t *src, uint32_t n, int exact, rbp_dcheck *c, char *out,
                      size_t sz) {
    memset(c, 0, sizeof(*c));
    if (op == D_COPY)
        rbp_dcheck_copy((const uint32_t *) dst, (const uint32_t *) src, n / 4, c);
    else
        rbp_dcheck_fill((const uint32_t *) dst, op == D_FILL ? FILL_V : FILL_VP, n / 4, c);
    return rbp_dcheck_verdict(c, exact, op != D_COPY, out, sz);
}

/* v0.4: while the system heap's block is held (dmae_app_range) the tests don't wait for a calm menu (the block goes back
 * within milliseconds) and a wrong result isn't re-read */
static int sDNoWait = 0;

/* one DMA engine test: REPS runs, the first checked. Returns 1 right, 0 wrong, -1 not run. A wrong result is read again
 * (v0.4: is it the CPU's cache?): 2 ms later after a second DCInvalidateRange, and on another core after its own. */
static int dmeasure(int core, dop_t op, const char *opname, dkind_t *S, int sk, dkind_t *D, int dk, uint32_t n, uint32_t req) {
    if (sDNoWait ? sStop : !wait_calm())
        return -1;
    uint8_t *dst = D->dst;
    const uint8_t *src = op == D_COPY ? S->src : NULL;
    const int exact = op != D_COPY || sk != K_GAME;
    if (op == D_COPY && sk != K_GAME && S->src == S->dst)
        fill_pattern(S->src, n);   /* a one-buffer kind written by an earlier test: its pattern again */
    memset(dst, 0xC3, n);          /* the poison (RBP_POISON): a DMA that writes nothing is seen */
    DCFlushRange(dst, n);
    uint64_t tt[REPS], tsub[REPS], twait[REPS], flush = 0, inval = 0;
    int done = 0, r;
    drun_t first;
    memset(&first, 0, sizeof(first));
    rbp_dcheck c;
    memset(&c, 0, sizeof(c));
    char verdict[160] = "", words[400] = "", found[80] = "";
    int ok = 0;
    for (r = 0; r < REPS && !sStop; r++) {
        const uint64_t f0 = rbp_tb();
        if (src)
            DCFlushRange((void *) src, n);
        DCFlushRange(dst, n);
        flush += us_since(f0);
        drun_t x;
        dmae_run(op, dst, D->dstPhys, src, n, req, &x);
        const uint64_t i0 = rbp_tb();
        DCInvalidateRange(dst, n);
        inval += us_since(i0);
        tt[r] = x.t;
        tsub[r] = x.submit;
        twait[r] = x.wait;
        done += x.done != 0;
        if (r)
            continue;
        first = x;
        ok = dcheck_now(op, dst, src, n, exact, &c, verdict, sizeof(verdict));
        const uint32_t last = n > req ? n - req : (n > DMAE_REQ ? n - DMAE_REQ : 0);
        size_t o = 0;
        if (src)
            o += (size_t) words4(words + o, sizeof(words) - o, "src", src, 0);
        o += (size_t) words4(words + o, sizeof(words) - o, src ? ", dst" : "dst", dst, 0);
        if (last) {
            if (src)
                o += (size_t) words4(words + o, sizeof(words) - o, "; src", src, last);
            words4(words + o, sizeof(words) - o, src ? ", dst" : "; dst", dst, last);
        }
        uint32_t da = 0, sa = 0;
        int sw = 0;
        if (!ok && src && c.poison != c.words && c.zero != c.words &&
            rbp_dfind((const uint32_t *) dst, (const uint32_t *) src, n / 4, &da, &sa, &sw))
            snprintf(found, sizeof(found), "; dst+0x%x is src+0x%x%s", (unsigned) (da * 4), (unsigned) (sa * 4),
                     sw ? " byte-swapped" : "");
        else if (!ok && src && c.poison != c.words && c.zero != c.words)
            snprintf(found, sizeof(found), "; dst's words aren't anywhere in src");
    }
    if (r < REPS)
        return -1;
    /* a wrong result read again: every run wrote dst the same way, the last one just now */
    char reread[420] = "";
    if (!ok && !sDNoWait) {
        rbp_dcheck c2;
        char v1[160], v2[160];
        OSSleepTicks(OSMillisecondsToTicks(2));
        DCInvalidateRange(dst, n);
        const int ok1 = dcheck_now(op, dst, src, n, exact, &c2, v1, sizeof(v1));
        const int other = core == 2 ? 0 : 2;
        set_core(other);
        DCInvalidateRange(dst, n);
        const int ok2 = dcheck_now(op, dst, src, n, exact, &c2, v2, sizeof(v2));
        set_core(core);
        snprintf(reread, sizeof(reread), "; re-read 2 ms later after a second invalidate: %s; on core %d after its own "
                 "invalidate: %s", ok1 ? "OK" : v1, other, ok2 ? "OK" : v2);
    }
    const uint64_t med = rbp_median_u64(tt, REPS);   /* sorts tt in place: tt[0] is then the minimum */
    const uint64_t mn = tt[0], msub = rbp_median_u64(tsub, REPS), mwait = rbp_median_u64(twait, REPS);
    char what[64], reqs[40], speed[48];
    if (op == D_COPY)
        snprintf(what, sizeof(what), "%s -> %s", KNAME[sk], KNAME[dk]);
    else
        snprintf(what, sizeof(what), "%s", KNAME[dk]);
    if (req >= n)
        snprintf(reqs, sizeof(reqs), "1 request");
    else
        snprintf(reqs, sizeof(reqs), "%u x %u KiB", (unsigned) ((n + req - 1) / req), (unsigned) (req / 1024));
    if (ok)
        snprintf(speed, sizeof(speed), ", %u MB/s", (unsigned) rbp_mbps(n, med));
    else
        snprintf(speed, sizeof(speed), ": no speed");
    rbp_log(RBP_LOG_PROBE, "[dmae] core %d | %s | %s | %u KiB in %s | %s%s | median %llu us (submit %llu, wait %llu), min %llu, "
            "first %llu; DMAEWaitDone TRUE %d of %d; a run's cache work apart: flush %llu us, invalidate %llu us", core, opname, what,
            (unsigned) (n / 1024), reqs, verdict, speed, (unsigned long long) med, (unsigned long long) msub,
            (unsigned long long) mwait, (unsigned long long) mn, (unsigned long long) first.t, done, REPS,
            (unsigned long long) (flush / REPS), (unsigned long long) (inval / REPS));
    rbp_log(RBP_LOG_PROBE, "[dmae]   the first run: timestamps returned 0x%llx (the first request 0x%llx), last submitted 0x%llx, "
            "retired 0x%llx -> 0x%llx; %s; of %u words: right %u, the poison %u, zero %u, swapped 16-bit %u, 32-bit %u, 64-bit "
            "%u%s%s", (unsigned long long) first.ts, (unsigned long long) first.ts0, (unsigned long long) first.lastSub,
            (unsigned long long) first.retBefore, (unsigned long long) first.retAfter, words, (unsigned) c.words, (unsigned) c.eq,
            (unsigned) c.poison, (unsigned) c.zero, (unsigned) c.sw16, (unsigned) c.sw32, (unsigned) c.sw64, found, reread);
    if (op == D_COPY) {
        if (ok) {
            D->inOk++;
            S->outOk++;
        } else {
            D->inBad++;
            S->outBad++;
        }
    }
    if (ok && n >= 1024 * 1024 && (n / 1024 > D->bestKiB || (n / 1024 == D->bestKiB && rbp_mbps(n, med) > D->bestMbps))) {
        D->bestKiB = n / 1024;
        D->bestMbps = rbp_mbps(n, med);
        snprintf(D->best, sizeof(D->best), "%s %s, %u KiB in %s", opname, what, (unsigned) (n / 1024), reqs);
    }
    return ok;
}

/* the physical range a buffer lands in, as far as this plugin knows the console's map */
static const char *phys_note(uint32_t pa) {
    uint32_t da = 0, ds = 0;
    OSGetDataPhysAddrRange(&da, &ds);
    if (pa >= 0x28000000u && pa < 0x32000000u)
        return "Aroma's heaps (physical 0x28000000 - 0x32000000: Aroma's MemoryMappingModule says the GPU has no access there)";
    if (pa >= 0x1A020000u && pa < 0x1AE80000u)
        return "Aroma's GPU-visible heap (the loader's shared heap, physical 0x1A020000 + 14720 KiB)";
    if (pa >= da && pa - da < ds)
        return "the app's own data range (where the game's memory is)";
    return "none of the ranges this plugin knows";
}

/* every 4 KiB page of [p, p + n) translated by the system to one contiguous physical range (and, aroma: the same as Aroma's own
 * translation); *bad / *firstBad: the pages that fail */
static int phys_scan(uint32_t p, uint32_t n, int aroma, uint32_t *bad, uint32_t *firstBad) {
    const uint32_t p0 = OSEffectiveToPhysical(p);
    *bad = 0;
    *firstBad = 0;
    for (uint32_t o = 0; o < n; o += 4096) {
        const uint32_t q = OSEffectiveToPhysical(p + o);
        const int ok = p0 && q == p0 + o && (!aroma || MemoryMappingEffectiveToPhysical(p + o) == q);
        if (!ok && !(*bad)++)
            *firstBad = o;
    }
    return !*bad;
}

static int dbuf(int kind, const char *role, const uint8_t *p, uint32_t n, int aroma) {
    uint32_t bad, firstBad;
    const int ok = phys_scan((uint32_t) p, n, aroma, &bad, &firstBad);
    const uint32_t pa = OSEffectiveToPhysical((uint32_t) p);
    rbp_log(RBP_LOG_PROBE, "[dmae] buffer %s%s %p + %u KiB: physical 0x%08x (the system's), 0x%08x (Aroma's): %s; %s", KNAME[kind],
            role, (const void *) p, (unsigned) (n / 1024), (unsigned) pa, (unsigned) MemoryMappingEffectiveToPhysical((uint32_t) p),
            phys_note(pa), ok ? "every 4 KiB page contiguous: DMA tests run" : "NOT one contiguous range: no DMA test");
    if (!ok)
        rbp_log(RBP_LOG_PROBE, "[dmae]   %u pages fail, the first at +0x%x", (unsigned) bad, (unsigned) firstBad);
    return ok;
}

/* a kind of buffer: src (and dst, its second buffer, or src again), n bytes each; aroma: Aroma's translation must agree */
static void dkind_init(dkind_t *k, int kind, uint8_t *src, uint8_t *dst, uint32_t n, int aroma) {
    memset(k, 0, sizeof(*k));
    k->fill = k->fillPhys = -1;
    k->src = src;
    k->dst = dst;
    k->n = n;
    if (!src || !n)
        return;
    const int two = dst && dst != src;
    k->ok = dbuf(kind, two ? " (source)" : "", src, n, aroma);
    k->srcPhys = OSEffectiveToPhysical((uint32_t) src);
    if (two)
        k->ok = dbuf(kind, " (destination)", dst, n, aroma) && k->ok;
    k->dstPhys = dst ? OSEffectiveToPhysical((uint32_t) dst) : 0;
}

static void set_core(int core) {
    OSSetThreadAffinity(OSGetCurrentThread(), (OSThreadAttributes) (1u << core));
    OSYieldThread();
}

/* v0.4: the app's own physical range. Run 3 (v0.3): no DMA wrote anything this plugin could read back, into any buffer it
 * has (Aroma's GPU-visible heap at physical 0x1A12C000, its plugin heap at 0x2F951000 / 0x31001000, its .bss), with
 * dmae.rpl's translation or with this plugin's physical address, on every core; yet DMAEWaitDone said done every time, the
 * timestamps advanced one a request, the engine's time grew with the size (64 KiB in 30 us, 4 MiB in 1.3 ms, fills as
 * copies) and the game's own 247 DMAs before (its movable-block heap's compaction, 0x032D35F8 -> 0x034007A0, which copies
 * blocks of 64 KiB and up inside its MEM2 heap and reads them with the CPU) work. Every one of those destinations is outside
 * the app's own physical range (OSGetDataPhysAddrRange: 0x50000000 + 959 MiB); the game's are inside it. So: does the engine
 * write there? The only memory inside it this plugin can have without taking the game's is coreinit's system heap
 * (OSAllocFromSystem; the game never calls it, coreinit and the system libraries do): a 4 or 16 KiB block (DMAE_SYS_*), its
 * halves the source and the destination, taken after a calm menu and given back as soon as its tests are done (a few ms:
 * they don't wait, sDNoWait). The game's memory is only read (a source), as before. */
static void dmae_app_range(int core, int full, dkind_t *K, int res[K_N][K_N]) {
    if (!wait_calm())
        return;
    static const uint32_t probes[] = {256u * 1024u, 128u * 1024u, 64u * 1024u, 32u * 1024u, 16u * 1024u, 8u * 1024u};
    uint32_t big = 0;
    for (unsigned i = 0; i < sizeof(probes) / sizeof(probes[0]) && !big; i++) {
        void *q = OSAllocFromSystem(probes[i], 64);
        if (q) {
            OSFreeToSystem(q);
            big = probes[i];
        }
    }
    const uint32_t take = big >= 64u * 1024u ? DMAE_SYS_BIG : big >= 16u * 1024u ? DMAE_SYS_SMALL : 0;
    if (!take) {
        rbp_log(RBP_LOG_PROBE, "[dmae] core %d: the system heap (OSAllocFromSystem): its biggest free block %s: none taken (a "
                "block is taken only when three quarters of the biggest stay free)", core, big ? "8 KiB" : "under 8 KiB");
        return;
    }
    uint8_t *sys = (uint8_t *) OSAllocFromSystem(take, 64);
    if (!sys) {
        rbp_log(RBP_LOG_PROBE, "[dmae] core %d: the system heap: %u KiB refused: none", core, (unsigned) (take / 1024));
        return;
    }
    const uint64_t t0 = rbp_tb();
    const uint32_t half = take / 2;
    fill_pattern(sys, half);
    dkind_init(&K[K_SYS], K_SYS, sys, sys + half, half, 0);
    sDNoWait = 1;
    if (K[K_SYS].ok) {
        K[K_SYS].fill = dmeasure(core, D_FILL, "fill", NULL, -1, &K[K_SYS], K_SYS, half, DMAE_REQ);
        K[K_SYS].fillPhys = dmeasure(core, D_FILLPHYS, "fill (physical address)", NULL, -1, &K[K_SYS], K_SYS, half, DMAE_REQ);
        static const int srcs[] = {K_SYS, K_GAME, K_GPU, K_PLUGIN, K_BSS};
        for (unsigned i = 0; i < sizeof(srcs) / sizeof(srcs[0]) && !sStop; i++) {
            const int s = srcs[i];
            if (!K[s].ok || K[s].n < half || (!full && s != K_SYS && s != K_GAME && s != K_GPU))
                continue;
            res[s][K_SYS] = dmeasure(core, D_COPY, "copy", &K[s], s, &K[K_SYS], K_SYS, half, DMAE_REQ);
        }
    }
    sDNoWait = 0;
    K[K_SYS].gone = K[K_SYS].ok;
    K[K_SYS].ok = 0;   /* given back: no later test uses it (its results stay for the verdict) */
    K[K_SYS].src = K[K_SYS].dst = NULL;
    OSFreeToSystem(sys);
    rbp_log(RBP_LOG_PROBE, "[dmae] core %d: the system heap's %u KiB (its biggest free block %u KiB or more) held %llu us for "
            "its tests, then given back", core, (unsigned) (take / 1024), (unsigned) (big / 1024),
            (unsigned long long) us_since(t0));
}

/* the run's answer on one core: does the engine write inside the app's own range, and outside it */
static void dmae_answer(int core, const dkind_t *K) {
    const dkind_t *s = &K[K_SYS];
    const int sysTried = s->fill >= 0 || s->fillPhys >= 0 || s->inOk || s->inBad;
    const int sysW = s->fill == 1 || s->fillPhys == 1 || s->inOk;
    int outT = 0, outW = 0;
    for (int k = 0; k < K_GAME; k++) {
        if (k == K_SYS)
            continue;
        outT |= K[k].fill >= 0 || K[k].fillPhys >= 0 || K[k].inOk || K[k].inBad;
        outW |= K[k].fill == 1 || K[k].fillPhys == 1 || K[k].inOk;
    }
    rbp_log(RBP_LOG_PROBE, "[dmae] the answer, core %d: the engine writes the app's own range (the system heap, physical "
            "0x%08x): %s; outside it (GPU-visible, plugin heap, .bss): %s", core, (unsigned) s->dstPhys,
            !sysTried ? "not tried" : sysW ? "YES" : "NO", !outT ? "not tried" : outW ? "YES" : "NO");
}

/* the DMA engine's tests on one core. full: every buffer and pair (core 2); else the main ones (cores 0 and 1) */
static void dmae_suite(int core, int full, const bufs_t *B) {
    set_core(core);
    dkind_t K[K_N];
    int res[K_N][K_N];   /* the 64 KiB copies: -1 not run, 0 wrong, 1 right */
    for (int i = 0; i < K_N; i++)
        for (int j = 0; j < K_N; j++)
            res[i][j] = -1;
    /* GPU-visible memory (Aroma's, shared with every Aroma module): two buffers only while 4 MiB of it stay free */
    uint8_t *ga = NULL, *gb = NULL;
    uint32_t gn = 0;
    {
        const uint32_t big = biggest(mm_gx2_alloc, mm_free);
        gn = big >= 12 * MB ? 4 * MB : big >= 6 * MB ? 1 * MB : 0;
        if (gn) {
            ga = (uint8_t *) MEMAllocFromMappedMemoryForGX2Ex(gn, 4096);
            gb = (uint8_t *) MEMAllocFromMappedMemoryForGX2Ex(gn, 4096);
            if (!ga || !gb) {
                if (ga) MEMFreeToMappedMemory(ga);
                if (gb) MEMFreeToMappedMemory(gb);
                ga = gb = NULL;
                gn = 0;
            }
        }
        if (ga)
            fill_pattern(ga, gn);
        rbp_log(RBP_LOG_PROBE, "[dmae] core %d: GPU-visible memory's biggest block %u KiB: %s", core, (unsigned) (big / 1024),
                gn ? "two buffers taken for these tests (freed after them)" : "too little to take two buffers and leave 4 MiB: none");
        if (gn)
            rbp_log(RBP_LOG_PROBE, "[dmae] core %d: GPU-visible buffers of %u KiB", core, (unsigned) (gn / 1024));
    }
    dkind_init(&K[K_GPU], K_GPU, ga, gb, gn, 1);
    memset(&K[K_SYS], 0, sizeof(K[K_SYS]));   /* the system heap: dmae_app_range, below */
    K[K_SYS].fill = K[K_SYS].fillPhys = -1;
    dkind_init(&K[K_BSS], K_BSS, sBss, sBss, DMAE_BSS, 0);
    dkind_init(&K[K_PLUGIN], K_PLUGIN, B->a, B->b, B->n, 1);
    {
        const uint32_t gs = B->game ? (sCfg.game_src_size < B->n ? sCfg.game_src_size : B->n) : 0;
        dkind_init(&K[K_GAME], K_GAME, (uint8_t *) B->game, NULL, gs, 0);
    }
    rbp_log(RBP_LOG_PROBE, "[dmae] core %d: the DMA engine's tests start (DMAEGetTimeout %u; last submitted 0x%llx, retired 0x%llx; "
            "OSGetTime 0x%llx)", core, (unsigned) DMAEGetTimeout(), (unsigned long long) DMAEGetLastSubmittedTimeStamp(),
            (unsigned long long) DMAEGetRetiredTimeStamp(), (unsigned long long) OSGetTime());
    if (full) {
        /* where the app's memory is, physically (read only): the bucket's free area is the game's (it takes all of
         * MEM_BASE_HEAP_FG at boot, 0x033749AC), the rest of the bucket the system's (the HOME Menu's saved screens etc.) */
        uint32_t m1 = 0, m1s = 0, ba = 0, bs = 0, fa = 0, fs = 0, da = 0, ds = 0;
        OSGetMemBound(OS_MEM1, &m1, &m1s);
        const BOOL fg = OSGetForegroundBucket(&ba, &bs);
        OSGetForegroundBucketFreeArea(&fa, &fs);
        OSGetDataPhysAddrRange(&da, &ds);
        rbp_log(RBP_LOG_PROBE, "[dmae] the app's memory, physically (read only): the data range 0x%08x + %u KiB; MEM1 0x%08x -> "
                "0x%08x; the foreground bucket%s 0x%08x + %u KiB -> 0x%08x, its free area (the game's) 0x%08x + %u KiB -> 0x%08x; "
                "the game's .data 0x%08x -> 0x%08x", (unsigned) da, (unsigned) (ds / 1024), (unsigned) m1,
                (unsigned) OSEffectiveToPhysical(m1), fg ? "" : " (not in the foreground)", (unsigned) ba, (unsigned) (bs / 1024),
                (unsigned) (ba ? OSEffectiveToPhysical(ba) : 0), (unsigned) fa, (unsigned) (fs / 1024),
                (unsigned) (fa ? OSEffectiveToPhysical(fa) : 0), (unsigned) (uint32_t) B->game,
                (unsigned) (B->game ? OSEffectiveToPhysical((uint32_t) B->game) : 0));
    }
    rbp_log_sync(1000);
    const uint32_t S64 = 64 * 1024;
    /* 0. (v0.4) the app's own physical range: a small block of the system heap, held only for these few tests */
    dmae_app_range(core, full, K, res);
    /* 1. fills of 64 KiB: does the engine write here at all (with dmae.rpl's translation, then with this plugin's) */
    for (int k = 0; k < K_GAME && !sStop; k++) {
        if (!K[k].ok || (!full && k != K_GPU && k != K_PLUGIN))
            continue;
        K[k].fill = dmeasure(core, D_FILL, "fill", NULL, -1, &K[k], k, S64, DMAE_REQ);
        K[k].fillPhys = dmeasure(core, D_FILLPHYS, "fill (physical address)", NULL, -1, &K[k], k, S64, DMAE_REQ);
    }
    /* 2. copies of 64 KiB between every pair (cores 0 / 1: into GPU-visible from it and from the game, plugin heap to itself) */
    static const int srcs[] = {K_GPU, K_GAME, K_SYS, K_BSS, K_PLUGIN}, dsts[] = {K_GPU, K_SYS, K_BSS, K_PLUGIN};
    for (int i = 0; i < 5 && !sStop; i++) {
        for (int j = 0; j < 4 && !sStop; j++) {
            const int s = srcs[i], d = dsts[j];
            if (!K[s].ok || !K[d].ok || K[s].n < S64 || K[d].n < S64 || (s == d && K[s].src == K[s].dst))
                continue;
            if (!full && !((d == K_GPU && (s == K_GPU || s == K_GAME)) || (s == K_PLUGIN && d == K_PLUGIN)))
                continue;
            res[s][d] = dmeasure(core, D_COPY, "copy", &K[s], s, &K[d], d, S64, DMAE_REQ);
        }
    }
    /* 3. 1 and 4 MiB, in 64 KiB requests and in one (the per-request cost apart from the transfer) */
    static const int pairs[][2] = {{K_GPU, K_GPU}, {K_GAME, K_GPU}, {K_PLUGIN, K_PLUGIN}, {K_GAME, K_PLUGIN}, {K_PLUGIN, K_GPU},
                                   {K_GPU, K_PLUGIN}};
    for (uint32_t n = 1 * MB; n <= 4 * MB && !sStop; n *= 4) {
        for (int p = 0; p < (full ? 6 : 2) && !sStop; p++) {
            const int s = pairs[p][0], d = pairs[p][1];
            if (!K[s].ok || !K[d].ok || K[s].n < n || K[d].n < n)
                continue;
            dmeasure(core, D_COPY, "copy", &K[s], s, &K[d], d, n, DMAE_REQ);
            dmeasure(core, D_COPY, "copy", &K[s], s, &K[d], d, n, n);
        }
        if (full)
            for (int k = 0; k < K_GAME; k++)
                if (K[k].ok && K[k].n >= n)
                    dmeasure(core, D_FILL, "fill", NULL, -1, &K[k], k, n, n);
    }
    /* 4. a restore: the save (a kind's first buffer) copied back into a buffer standing in for the game's memory (its second
     * buffer; the game's own memory is never written), on the first kind whose 64 KiB copy into itself was right */
    int rk = -1;
    for (int k = 0; k < K_GAME && rk < 0; k++)
        if (K[k].ok && K[k].src != K[k].dst && res[k][k] == 1)
            rk = k;
    if (rk < 0) {
        rbp_log(RBP_LOG_PROBE, "[dmae] core %d: a restore: not measured (no buffer pair the engine copies correctly)", core);
    } else {
        rbp_log(RBP_LOG_PROBE, "[dmae] core %d: a restore: %s's first buffer is the save, its second stands in for the game's "
                "memory (never written)", core, KNAME[rk]);
        for (uint32_t n = S64; n <= K[rk].n && !sStop; n *= (n == S64 ? 16 : 4)) {
            if (!full && n != 1 * MB)
                continue;
            if (n > S64 && full)
                dmeasure(core, D_COPY, "restore", &K[rk], rk, &K[rk], rk, n, DMAE_REQ);
            dmeasure(core, D_COPY, "restore", &K[rk], rk, &K[rk], rk, n, n);
        }
    }
    /* 5. the verdict, by buffer */
    for (int k = 0; k < K_N; k++) {
        dkind_t *x = &K[k];
        if (!x->n) {
            rbp_log(RBP_LOG_PROBE, "[dmae] verdict core %d: %s: not tried (no memory)", core, KNAME[k]);
            continue;
        }
        if (!x->ok && !x->gone) {
            rbp_log(RBP_LOG_PROBE, "[dmae] verdict core %d: %s: not tried (not one contiguous physical range)", core, KNAME[k]);
            continue;
        }
        if (k == K_GAME) {
            rbp_log(RBP_LOG_PROBE, "[dmae] verdict core %d: %s (physical 0x%08x): the engine reads it: %s; copies out of it %u "
                    "right / %u wrong (never written)", core, KNAME[k], (unsigned) x->srcPhys,
                    x->outOk ? "YES" : x->outBad ? "NO (every copy out of it wrong)" : "not tried", (unsigned) x->outOk,
                    (unsigned) x->outBad);
            continue;
        }
        const int writes = x->fill == 1 || x->fillPhys == 1 || x->inOk;
        char best[240] = "";
        if (x->bestKiB)
            snprintf(best, sizeof(best), "; the fastest right DMA into it of 1 MiB or more: %u MB/s (%s)", (unsigned) x->bestMbps,
                     x->best);
        rbp_log(RBP_LOG_PROBE, "[dmae] verdict core %d: %s (physical 0x%08x): the engine writes it: %s; reads it: %s; fill %s, "
                "fill by physical address %s, copies into it %u right / %u wrong, out of it %u right / %u wrong%s", core, KNAME[k],
                (unsigned) x->srcPhys, writes ? "YES" : "NO (every DMA into it wrong)",
                x->outOk ? "YES" : x->outBad ? "NO (every copy out of it wrong)" : "not tried",
                x->fill < 0 ? "not run" : x->fill ? "ok" : "WRONG", x->fillPhys < 0 ? "not run" : x->fillPhys ? "ok" : "WRONG",
                (unsigned) x->inOk, (unsigned) x->inBad, (unsigned) x->outOk, (unsigned) x->outBad, best);
    }
    dmae_answer(core, K);
    if (ga)
        MEMFreeToMappedMemory(ga);
    if (gb)
        MEMFreeToMappedMemory(gb);
}

static int bench(int argc, const char **argv) {
    (void) argc;
    (void) argv;
    OSSetThreadAffinity(OSGetCurrentThread(), OS_THREAD_ATTRIB_AFFINITY_CPU2);
    OSYieldThread();
    rbp_ct_calibrate();
    if (!sCfg.bench) {
        sRunning = 0;
        return 0;
    }
    for (int s = 0; s < sCfg.delay_s * 10 && !sStop; s++)
        OSSleepTicks(OSMillisecondsToTicks(100));
    if (!wait_calm()) {
        sRunning = 0;
        return 0;
    }
    const uint64_t t0 = rbp_tb();
    sPausedUs = 0;
    rbp_log(RBP_LOG_PROBE, "[bench] starts at %.1f s (the copy tests pause while the game loads or plays a battle)%s",
            rbp_log_uptime_s(), sCfg.dma_only ? "; bench=dma: the DMA engine's only" : "");
    rbp_memory_report("before the copy tests");
    uint32_t big = biggest(mm_alloc, mm_free);
    uint32_t bigGx2 = biggest(mm_gx2_alloc, mm_free);
    rbp_log(RBP_LOG_PROBE,
            "[mem] Aroma's mapped memory (this plugin's heap, shared with every Aroma module): the biggest block now %u KiB; "
            "GPU-visible: %u KiB", (unsigned) (big / 1024), (unsigned) (bigGx2 / 1024));
    mapped_free_total();
    {
        uint32_t va = 0, vs = 0, pa = 0, ps = 0, da = 0, ds = 0;
        OSGetMapVirtAddrRange(&va, &vs);
        OSGetAvailPhysAddrRange(&pa, &ps);
        OSGetDataPhysAddrRange(&da, &ds);
        rbp_log(RBP_LOG_PROBE, "[mem] the system's ranges: mappable virtual 0x%08x + %u KiB, available physical 0x%08x + %u KiB, "
                "data physical 0x%08x + %u KiB", (unsigned) va, (unsigned) (vs / 1024), (unsigned) pa, (unsigned) (ps / 1024),
                (unsigned) da, (unsigned) (ds / 1024));
    }
    bufs_t B;
    memset(&B, 0, sizeof(B));
    B.n = 4 * MB;
    B.a = (uint8_t *) MEMAllocFromMappedMemoryEx(B.n, 4096);
    B.b = (uint8_t *) MEMAllocFromMappedMemoryEx(B.n, 4096);
    if (!B.a || !B.b) {
        if (B.a) MEMFreeToMappedMemory(B.a);
        if (B.b) MEMFreeToMappedMemory(B.b);
        B.n = 1 * MB;
        B.a = (uint8_t *) MEMAllocFromMappedMemoryEx(B.n, 4096);
        B.b = (uint8_t *) MEMAllocFromMappedMemoryEx(B.n, 4096);
    }
    uint8_t *ga = NULL, *gb = NULL;
    if (!B.a || !B.b) {
        rbp_log(RBP_LOG_PROBE, "[bench] no room for two 1 MiB buffers in the mapped memory: the copy tests are skipped");
    } else {
        fill_pattern(B.a, B.n);
        memset(B.b, 0xA5, B.n);
        cached_check("plugin buffer a", B.a);
        cached_check("plugin buffer b", B.b);
        if (sCfg.game_src) {
            B.game = (const uint8_t *) sCfg.game_src;
            cached_check("the game's .data", B.game);
            B.gameDma = phys_ok("the game's .data / .bss", sCfg.game_src, sCfg.game_src_size < B.n ? sCfg.game_src_size : B.n, 0);
        }
        if (sCfg.lc && !sCfg.dma_only) {
            /* the locked cache's DMA reads (and its copy writes) memory by physical address: the plugin's buffers if the system
             * translates them, else GPU-visible ones (held for the LC tests only) */
            int okA = phys_ok("plugin buffer a", (uint32_t) B.a, B.n, 1), okB = phys_ok("plugin buffer b", (uint32_t) B.b, B.n, 1);
            if (okA && okB) {
                B.da = B.a;
                B.db = B.b;
            } else {
                ga = (uint8_t *) MEMAllocFromMappedMemoryForGX2Ex(B.n, 4096);
                gb = (uint8_t *) MEMAllocFromMappedMemoryForGX2Ex(B.n, 4096);
                if (ga && gb && phys_ok("GPU-visible buffer a", (uint32_t) ga, B.n, 1) &&
                    phys_ok("GPU-visible buffer b", (uint32_t) gb, B.n, 1)) {
                    fill_pattern(ga, B.n);
                    memset(gb, 0xA5, B.n);
                    cached_check("GPU-visible buffer a", ga);
                    B.da = ga;
                    B.db = gb;
                } else {
                    rbp_log(RBP_LOG_PROBE, "[bench] no buffer the system translates: the LC tests to memory are skipped "
                            "(the LC load + CPU store from the game's data still runs)");
                }
            }
        }
        if (!sCfg.dma_only) {
            /* the full set on core 2 (where a helper would run), the main ones on core 0 and on the game's core 1 */
            run_core(2, 1, &B);
            run_core(0, 0, &B);
            run_core(1, 0, &B);
        } else {
            rbp_log(RBP_LOG_PROBE, "[bench] bench=dma: the DMA engine's tests only (no CPU copy, no locked cache)");
        }
        if (ga) MEMFreeToMappedMemory(ga);
        if (gb) MEMFreeToMappedMemory(gb);
        ga = gb = NULL;
        /* the DMA engine (v0.3): every buffer on core 2, the main ones on cores 0 and 1 (dmae_suite) */
        if (sCfg.dmae) {
            dmae_suite(2, 1, &B);
            if (!sStop)
                dmae_suite(0, 0, &B);
            if (!sStop)
                dmae_suite(1, 0, &B);
        }
        rbp_log(RBP_LOG_PROBE, "[bench] done at %.1f s: %.1f s, %.1f s of it paused (the copies read the game's memory and wrote "
                "only this plugin's)", rbp_log_uptime_s(), (double) us_since(t0) / 1e6, (double) sPausedUs / 1e6);
    }
    if (B.a) MEMFreeToMappedMemory(B.a);
    if (B.b) MEMFreeToMappedMemory(B.b);
    if (ga) MEMFreeToMappedMemory(ga);
    if (gb) MEMFreeToMappedMemory(gb);
    sRunning = 0;
    return 0;
}

void rbp_bench_start(const rbp_bench_cfg *cfg) {
    if (sRunning)
        return;
    if (sCreated) {
        int r;
        OSJoinThread(&sThread, &r);
        sCreated = 0;
    }
    sCfg = *cfg;
    sStop = 0;
    /* low priority: the game's threads first; the affinity is set per core in the thread */
    if (OSCreateThread(&sThread, bench, 0, NULL, sStack + sizeof(sStack), sizeof(sStack), 30,
                       OS_THREAD_ATTRIB_AFFINITY_CPU2)) {
        OSSetThreadName(&sThread, "rb_probe bench");
        sRunning = 1;
        sCreated = 1;
        OSResumeThread(&sThread);
    }
}

void rbp_bench_stop(void) {
    if (!sCreated)
        return;
    sStop = 1;
    int r;
    OSJoinThread(&sThread, &r);
    sCreated = 0;
    sRunning = 0;
}
