/* Copy bandwidth and memory, measured (bench.h). Reads the game's memory, never writes it. */
#include "bench.h"

#include "ghash.h"
#include "logbuf.h"

#include <coreinit/cache.h>
#include <coreinit/memexpheap.h>
#include <coreinit/memheap.h>
#include <coreinit/memory.h>
#include <coreinit/memorymap.h>
#include <coreinit/thread.h>
#include <coreinit/time.h>
#include <dmae/mem.h>
#include <dmae/sync.h>
#include <memory/mappedmemory.h>

#include <stdlib.h>
#include <string.h>

#define MB (1024u * 1024u)
#define REPS 7

static OSThread sThread __attribute__((aligned(16)));
static uint8_t sStack[0x8000] __attribute__((aligned(16)));
static volatile int sRunning = 0, sStop = 0, sCreated = 0;
static rbp_bench_cfg sCfg;

static uint64_t us_since(OSTick t0) {
    return OSTicksToMicroseconds((uint32_t) (OSGetTick() - t0));
}

static int cmp_u64(const void *a, const void *b) {
    uint64_t x = *(const uint64_t *) a, y = *(const uint64_t *) b;
    return x < y ? -1 : x > y;
}

/* 32-byte lines: dcbz the destination line (no read of it from memory), then copy it */
static void copy_dcbz(void *dst, const void *src, uint32_t n) {
    uint32_t *d = (uint32_t *) dst;
    const uint32_t *s = (const uint32_t *) src;
    for (uint32_t i = 0; i < n / 32; i++, d += 8, s += 8) {
        __asm__ volatile("dcbz 0,%0" : : "r"(d) : "memory");
        d[0] = s[0]; d[1] = s[1]; d[2] = s[2]; d[3] = s[3];
        d[4] = s[4]; d[5] = s[5]; d[6] = s[6]; d[7] = s[7];
    }
}

static volatile uint32_t sSink;
static void read_only(const void *src, uint32_t n) {
    const uint32_t *s = (const uint32_t *) src;
    uint32_t x = 0;
    for (uint32_t i = 0; i < n / 4; i += 8)   /* one word per 32-byte line: the line's fetch is the cost */
        x += s[i];
    sSink = x;
}

typedef enum { M_MEMCPY, M_DCBZ, M_READ, M_HASH, M_MEMCMP, M_DMAE } method_t;
static const char *MNAME[] = {"memcpy", "dcbz copy", "read only", "hash (G's HashBytes)", "memcmp", "DMA engine"};

/* one measurement: REPS runs, the minimum and the median, in us; the first run (cold caches) is reported apart */
static void measure(int core, method_t m, const char *what, void *dst, const void *src, uint32_t n) {
    uint64_t t[REPS];
    uint64_t flush = 0, inval = 0;
    for (int r = 0; r < REPS && !sStop; r++) {
        if (m == M_DMAE) {
            OSTick f0 = OSGetTick();
            DCFlushRange((void *) src, n);   /* the source's lines in memory (no value changes) */
            flush += us_since(f0);
        }
        OSTick t0 = OSGetTick();
        switch (m) {
            case M_MEMCPY: memcpy(dst, src, n); break;
            case M_DCBZ: copy_dcbz(dst, src, n); break;
            case M_READ: read_only(src, n); break;
            case M_HASH: sSink = (uint32_t) rbp_hash_bytes((const uint8_t *) src, n, 0); break;
            case M_MEMCMP: sSink = (uint32_t) memcmp(dst, src, n); break;
            case M_DMAE: DMAEWaitDone(DMAECopyMem(dst, src, n / 4, DMAE_SWAP_NONE)); break;
        }
        t[r] = us_since(t0);
        if (m == M_DMAE) {
            OSTick i0 = OSGetTick();
            DCInvalidateRange(dst, n);
            inval += us_since(i0);
        }
    }
    uint64_t first = t[0];
    qsort(t, REPS, sizeof(t[0]), cmp_u64);
    uint64_t med = t[REPS / 2], mn = t[0];
    unsigned mbps = med ? (unsigned) ((uint64_t) n / med) : 0;   /* bytes / us = MB/s */
    rbp_log(RBP_LOG_PROBE,
            "[bench] core %d %-20s %-34s %5u KiB: median %6llu us (%4u MB/s), min %6llu, first %6llu%s%llu%s%llu",
            core, MNAME[m], what, (unsigned) (n / 1024), (unsigned long long) med, mbps, (unsigned long long) mn,
            (unsigned long long) first, m == M_DMAE ? "; per run: source flush " : "",
            (unsigned long long) (m == M_DMAE ? flush / REPS : 0), m == M_DMAE ? " us, destination invalidate " : "",
            (unsigned long long) (m == M_DMAE ? inval / REPS : 0));
}

/* the biggest block an allocator gives, found by halving (then freed at once) */
static uint32_t biggest(void *(*alloc)(uint32_t, int32_t), void (*release)(void *)) {
    uint32_t lo = 0, hi = 256 * MB;
    while (hi - lo > MB / 4) {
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

static int bench(int argc, const char **argv) {
    (void) argc;
    (void) argv;
    for (int s = 0; s < sCfg.delay_s * 10 && !sStop; s++)
        OSSleepTicks(OSMillisecondsToTicks(100));
    if (sStop) {
        sRunning = 0;
        return 0;
    }
    rbp_memory_report("before the copy tests");
    uint32_t big = biggest(mm_alloc, mm_free);
    uint32_t bigGx2 = biggest(mm_gx2_alloc, mm_free);
    rbp_log(RBP_LOG_PROBE,
            "[mem] Aroma's mapped memory (this plugin's heap, shared with every Aroma module): the biggest block now %u KiB; "
            "GPU-visible (for the DMA engine): %u KiB", (unsigned) (big / 1024), (unsigned) (bigGx2 / 1024));
    const uint32_t N = 4 * MB;
    uint8_t *a = (uint8_t *) MEMAllocFromMappedMemoryEx(N, 64);
    uint8_t *b = (uint8_t *) MEMAllocFromMappedMemoryEx(N, 64);
    uint8_t *ga = sCfg.dmae ? (uint8_t *) MEMAllocFromMappedMemoryForGX2Ex(N, 256) : NULL;
    uint8_t *gb = sCfg.dmae ? (uint8_t *) MEMAllocFromMappedMemoryForGX2Ex(N, 256) : NULL;
    if (ga && gb) {
        /* the DMA engine works on physical memory: only if the system's own translation knows these buffers (Aroma maps
         * them itself) and the game's range; a wrong translation would make it write somewhere else */
        uint32_t pa = OSEffectiveToPhysical((uint32_t) ga), pb = OSEffectiveToPhysical((uint32_t) gb);
        uint32_t ps = sCfg.game_src ? OSEffectiveToPhysical(sCfg.game_src) : 0;
        int okA = pa && pa == MemoryMappingEffectiveToPhysical((uint32_t) ga);
        int okB = pb && pb == MemoryMappingEffectiveToPhysical((uint32_t) gb);
        rbp_log(RBP_LOG_PROBE, "[bench] the DMA engine's buffers: %p -> phys 0x%08x (%s), %p -> 0x%08x (%s); the game's range "
                "0x%08x -> 0x%08x", ga, (unsigned) pa, okA ? "agrees" : "NOT known to the system", gb, (unsigned) pb,
                okB ? "agrees" : "NOT known to the system", (unsigned) sCfg.game_src, (unsigned) ps);
        if (!okA || !okB) {
            rbp_log(RBP_LOG_PROBE, "[bench] the DMA engine's tests are skipped (the system can't translate the buffers)");
            MEMFreeToMappedMemory(ga);
            MEMFreeToMappedMemory(gb);
            ga = gb = NULL;
        }
        if (!ps)
            sCfg.game_src_dmae = 0;
    }
    if (!a || !b) {
        rbp_log(RBP_LOG_PROBE, "[bench] no room for two 4 MiB buffers in the mapped memory: the copy tests are skipped");
    } else {
        memset(a, 0x5A, N);
        memset(b, 0xA5, N);
        static const uint32_t sizes[] = {64 * 1024, 1 * MB, 4 * MB};
        /* the game's own thread runs on core 1; the others are where a helper could run */
        static const int cores[] = {2, 0, 1};
        for (int ci = 0; ci < 3 && !sStop; ci++) {
            int core = cores[ci];
            OSSetThreadAffinity(OSGetCurrentThread(), (OSThreadAttributes) (1u << core));
            OSYieldThread();
            for (int si = 0; si < 3 && !sStop; si++) {
                uint32_t n = sizes[si];
                measure(core, M_MEMCPY, "plugin -> plugin", b, a, n);
                measure(core, M_DCBZ, "plugin -> plugin", b, a, n);
                measure(core, M_READ, "plugin", NULL, a, n);
                measure(core, M_HASH, "plugin", NULL, a, n);
                measure(core, M_MEMCMP, "plugin vs plugin", b, a, n);
                if (sCfg.game_src && n <= sCfg.game_src_size) {
                    measure(core, M_MEMCPY, "game MEM2 -> plugin (a save)", b, (const void *) sCfg.game_src, n);
                    measure(core, M_DCBZ, "game MEM2 -> plugin (a save)", b, (const void *) sCfg.game_src, n);
                    measure(core, M_READ, "game MEM2", NULL, (const void *) sCfg.game_src, n);
                }
                if (ga && gb) {
                    measure(core, M_DMAE, "GPU-visible -> GPU-visible", gb, ga, n);
                    if (sCfg.game_src_dmae && n <= sCfg.game_src_size)
                        measure(core, M_DMAE, "game MEM2 -> GPU-visible", gb, (const void *) sCfg.game_src, n);
                }
            }
        }
        rbp_log(RBP_LOG_PROBE, "[bench] done (the copies read the game's memory and wrote only this plugin's)");
    }
    if (a) MEMFreeToMappedMemory(a);
    if (b) MEMFreeToMappedMemory(b);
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
    sCfg.game_src_dmae = cfg->game_src != 0;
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
