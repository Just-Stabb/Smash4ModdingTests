/* Copy bandwidth and memory, measured (bench.h). Reads the game's memory, never writes it.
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
 *     system translates to one contiguous physical range;
 *   - a check of every copy's result (the destination against the source; a read's sum against a plain read's);
 *   - whether each buffer is cached (a re-read of 16 KiB) and its physical address;
 *   - Aroma's mapped memory's free space in all, not only its biggest block.
 * The tests run only while the game sits in a menu (no load, no battle): they pause otherwise. */
#include "bench.h"

#include "coretime.h"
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

static void dmae_copy(uint8_t *dst, const uint8_t *src, uint32_t n) {
    DMAETimeStamp last = 0;
    for (uint32_t o = 0; o < n; o += DMAE_REQ) {
        uint32_t k = n - o < DMAE_REQ ? n - o : DMAE_REQ;
        last = DMAECopyMem(dst + o, src + o, k / 4, DMAE_SWAP_NONE);
    }
    DMAEWaitDone(last);
}

typedef enum {
    M_MEMCPY, M_DCBZ, M_PFCOPY, M_READ, M_PFREAD, M_WRITE, M_HASH, M_MEMCMP, M_LCLOAD, M_LCCPU, M_LCCOPY, M_DMAE
} method_t;
static const char *MNAME[] = {"memcpy", "dcbz copy", "dcbt+dcbz copy", "read only", "dcbt read", "write only (dcbz)",
                              "hash (G's HashBytes)", "memcmp", "LC DMA load only", "LC DMA load + CPU store",
                              "LC DMA copy", "DMA engine"};

static int is_dma(method_t m) {
    return m == M_LCLOAD || m == M_LCCPU || m == M_LCCOPY || m == M_DMAE;
}
static int has_dst(method_t m) {
    return m == M_MEMCPY || m == M_DCBZ || m == M_PFCOPY || m == M_WRITE || m == M_LCCPU || m == M_LCCOPY || m == M_DMAE;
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
        case M_DMAE: dmae_copy(dst, src, n); break;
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
        if (m == M_LCCOPY || m == M_DMAE) {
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
        if (sCfg.dmae && B->da) {
            if (si == 0) {
                rbp_log(RBP_LOG_PROBE, "[bench] core %d: the DMA engine's tests start", core);
                rbp_log_sync(1000);
            }
            measure(core, M_DMAE, 0, "DMA-able -> DMA-able", B->db, B->da, n, 1);
            if (game && B->gameDma)
                measure(core, M_DMAE, 0, "game MEM2 -> DMA-able (a save)", B->db, B->game, n, 0);
        }
    }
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
    rbp_log(RBP_LOG_PROBE, "[bench] starts at %.1f s (the copy tests pause while the game loads or plays a battle)",
            rbp_log_uptime_s());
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
        if (sCfg.dmae || sCfg.lc) {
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
                    rbp_log(RBP_LOG_PROBE, "[bench] no buffer the system translates: the DMA tests to memory are skipped "
                            "(the LC load + CPU store from the game's data still runs)");
                }
            }
        }
        /* the full set on core 2 (where a helper would run), the main ones on core 0 and on the game's core 1 */
        run_core(2, 1, &B);
        run_core(0, 0, &B);
        run_core(1, 0, &B);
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
