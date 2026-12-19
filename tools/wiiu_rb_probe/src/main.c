/*
 * rb_probe: the console measurement plugin of docs/rollback-console.md (P0). Smash 4 v288 (its cross_f.rpx; update v304 runs
 * the same file) on a Wii U with Aroma.
 *
 * What it does, and nothing else:
 *   - reads where the console's loader put the game (code and data moves: the game's own relocated words; nothing if
 *     they don't agree);
 *   - replaces, for the game's process only (WUPS function replacement of system library functions; the game's code is not
 *     touched): VPADRead, and since v0.2 the waits OSWaitEvent / OSWaitEventWithTimeout / GX2WaitForVsync / GX2WaitForFlip
 *     (they time the game's main thread's waits and call the real function; every other thread passes straight through).
 *     The game's pad wrapper (0x03370848, buffer 0x10574160) reads the GamePad once a main-loop pass on the game's main
 *     thread, at the start of the scene step: that call is this plugin's tick;
 *   - at each tick: the wall time since the last one; the time the main thread waited in that pass (its display wait is
 *     OSWaitEvent on the scene render's done event, called from 0x033026EC at the main loop's top, 0x033FA75C), so the busy
 *     time = the pass less its waits; the main thread's core time (the system's context counters, coretime.c) and its core;
 *     in a battle the Cemu probe's G line (src/ghash.c) with the battle's frame counter; every 600 battle ticks a summary,
 *     the waits by call site and every thread's core time (rb_probe.log); a CSV line per tick (rb_frames.csv);
 *   - once, in the menus, the core-time calibration and the copy and memory measurements (src/bench.c) on a thread of its own;
 *   - optional (rb_probe.ini): record the GamePad's reads of a battle to sd:/wiiu/rb_probe/rb_tape.bin, or replay them; and
 *     write fixed RNG state at a battle frame (the only write to the game's memory, off by default).
 * It opens no socket and touches no save: its only files are under sd:/wiiu/rb_probe/.
 */
#include <wups.h>

#include <coreinit/cache.h>
#include <coreinit/core.h>
#include <coreinit/debug.h>
#include <coreinit/event.h>
#include <coreinit/memory.h>
#include <coreinit/memorymap.h>
#include <coreinit/thread.h>
#include <coreinit/time.h>
#include <coreinit/title.h>
#include <gx2/event.h>
#include <vpad/input.h>

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

#include "bench.h"
#include "coretime.h"
#include "fstats.h"
#include "ghash.h"
#include "logbuf.h"

WUPS_PLUGIN_NAME("rb_probe");
WUPS_PLUGIN_DESCRIPTION("Smash 4 rollback measurements: frame times, copy speed, gameplay checksums (offline, SD card only)");
WUPS_PLUGIN_VERSION("v0.4");
WUPS_PLUGIN_AUTHOR("Smash4ModdingTests");
WUPS_PLUGIN_LICENSE("MIT");

WUPS_USE_WUT_DEVOPTAB();

#define DIR "fs:/vol/external01/wiiu/rb_probe"

/* ---- the game (v288's link addresses; docs/rollback-console.md "Where the console puts the game") */
#define CODE_LINK 0x02000000u
#define SCENE_STEP 0x033FA7D4u   /* lwz r11,0x160(r31) ... bctrl; cmpwi r18,1: no relocation in these six words */
static const uint32_t SCENE_SIG[6] = {0x817F0160, 0x818B0014, 0x7D8903A6, 0x7FE3FB78, 0x4E800421, 0x2C120001};
/* two lis / d(rA) pairs the loader relocates, and the data address each names at the link addresses */
static const struct {
    uint32_t hi, lo, target;
} DATA_PROBES[2] = {{0x02FFFB5C, 0x02FFFB60, 0x104976D4}, {0x03370860, 0x03370864, 0x10574150}};
#define PAD_BUF 0x10574160u      /* the pad wrapper's VPADRead buffer (addi r4, r31, 0x10) */
/* the main loop's display wait: 0x033FA75C bl 0x033026E0 -> 0x033026EC bl 0x033026D8 -> 0x033026DC b OSWaitEvent (the scene
 * render's done event, renderer + 0x2618): OSWaitEvent is entered with this return address (+ the code's move) */
#define RENDER_WAIT_LR 0x033026F0u
#define RNG_BASE 0x105759C0u
#define OBJ_HOLDER 0x1035184Cu
#define FIGHTER_MGR 0x102F7024u
#define BATTLE 0x10470D00u
#define MATCH_CLOCK 0x104881F0u
#define DATA_START 0x102F6C00u   /* .data / .bss: the bench's read-only source */
#define DATA_END 0x10CFAAD4u

/* ---- settings (rb_probe.ini: key=value lines) */
static struct {
    int g_every;        /* a G line every N battle frames (1) */
    int v_every;        /* V fighter lines every N (60; the V world line goes with every G line) */
    int bench;          /* 1: the copy tests once (1); "bench=dma" (v0.3): the DMA engine's tests only */
    int dma_only;
    int bench_delay_s;  /* (20) */
    int dmae;           /* the DMA engine's copies (1 since v0.2) */
    int lc;             /* the locked cache's DMA copies (1) */
    int stall_ms;       /* a [stall] line for each main-loop pass longer than this, battle or not (50; 0: none) */
    int threads_every;  /* the threads' table every N battle ticks (600) */
    int tape;           /* 0 off, 1 record, 2 replay */
    int rng_frame;      /* write rng[] at this battle frame (-1: never) */
    uint8_t rng[64];
} sCfg;

static uint32_t sCodeDelta, sDataDelta;
static int sLocated = 0, sFailed = 0, sIsSmash = 0;
static rbp_mem sMem;
static uint32_t sMem2Lo = 0, sMem2Hi = 0, sImgLo = 0, sImgHi = 0;
static OSThread *volatile sMain = NULL;

/* readable for the G line: the game's own data image (moved) or the MEM2 arena its heaps are made in; nothing between (a
 * pointer read while another thread rewrites it must not fault the game) */
static int mem_ok(void *ctx, uint32_t a, uint32_t n) {
    (void) ctx;
    if (a + n <= a)
        return 0;
    return (a >= sImgLo && a + n <= sImgHi) || (a >= sMem2Lo && a + n <= sMem2Hi);
}
static const uint8_t *mem_bytes(void *ctx, uint32_t a) {
    (void) ctx;
    return (const uint8_t *) a;
}

static uint32_t rd(uint32_t a) {
    return OSIsAddressValid(a) ? *(volatile uint32_t *) a : 0;
}

static int locate(void) {
    static const uint32_t cand[2] = {0x0A000000u, 0};   /* a console's loader; the file's own addresses */
    for (int c = 0; c < 2; c++) {
        int ok = 1;
        for (int i = 0; i < 6 && ok; i++)
            ok = rd(SCENE_STEP + cand[c] + 4 * i) == SCENE_SIG[i];
        if (!ok)
            continue;
        uint32_t d[2];
        for (int k = 0; k < 2; k++) {
            uint32_t hi = rd(DATA_PROBES[k].hi + cand[c]), lo = rd(DATA_PROBES[k].lo + cand[c]);
            if ((hi >> 26) != 15u) {      /* addis (lis) */
                rbp_log(RBP_LOG_PROBE, "[locate] code at +0x%08x, but the probe at 0x%08x is 0x%08x (not a lis)",
                        (unsigned) cand[c], (unsigned) DATA_PROBES[k].hi, (unsigned) hi);
                return 0;
            }
            uint32_t at = (hi << 16) + (uint32_t) (int32_t) (int16_t) (lo & 0xFFFF);
            d[k] = at - DATA_PROBES[k].target;
        }
        if (d[0] != d[1]) {
            rbp_log(RBP_LOG_PROBE, "[locate] code at +0x%08x; the data's two probes disagree (+0x%08x, +0x%08x): nothing done",
                    (unsigned) cand[c], (unsigned) d[0], (unsigned) d[1]);
            return 0;
        }
        sCodeDelta = cand[c];
        sDataDelta = d[0];
        return 1;
    }
    return 0;
}

static void setup_mem(void) {
    uint32_t a2 = 0, s2 = 0;
    OSGetMemBound(OS_MEM2, &a2, &s2);
    sMem2Lo = a2;
    sMem2Hi = a2 + s2;
    sImgLo = 0x10000000u + sDataDelta;   /* the data image: .rodata, .data, .bss (to DATA_END) */
    sImgHi = DATA_END + sDataDelta;
    if (!OSIsAddressValid(sImgLo) || !OSIsAddressValid(sImgHi - 4) || !OSIsAddressValid(sMem2Lo)) {
        rbp_log(RBP_LOG_PROBE, "[locate] the data image 0x%08x-0x%08x or the arena 0x%08x isn't mapped: no G lines",
                (unsigned) sImgLo, (unsigned) sImgHi, (unsigned) sMem2Lo);
        sImgLo = sImgHi = sMem2Lo = sMem2Hi = 0;
    }
    sMem.ok = mem_ok;
    sMem.bytes = mem_bytes;
    sMem.ctx = NULL;
    sMem.rng_base = RNG_BASE + sDataDelta;
    sMem.obj_holder = OBJ_HOLDER + sDataDelta;
    sMem.fighter_mgr = FIGHTER_MGR + sDataDelta;
    sMem.battle = BATTLE + sDataDelta;
    sMem.match_clock = MATCH_CLOCK + sDataDelta;
}

/* ---- the settings file */
static int hexval(char c) {
    return c >= '0' && c <= '9' ? c - '0' : c >= 'a' && c <= 'f' ? c - 'a' + 10 : c >= 'A' && c <= 'F' ? c - 'A' + 10 : -1;
}

/* what read_cfg found (v0.4: run 3's log showed no sign of its rb_probe.ini): -1 no file, else the settings it took; the keys
 * it didn't know */
static int sIniTaken = -1;
static char sIniUnknown[96] = "";

static char *trim(char *p) {
    while (*p == ' ' || *p == '\t')
        p++;
    char *e = p + strlen(p);
    while (e > p && (e[-1] == ' ' || e[-1] == '\t' || e[-1] == '\r' || e[-1] == '\n'))
        *--e = 0;
    return p;
}

static void read_cfg(void) {
    sCfg.g_every = 1;
    sCfg.v_every = 60;
    sCfg.bench = 1;
    sCfg.dma_only = 0;
    sCfg.bench_delay_s = 20;
    sCfg.dmae = 1;
    sCfg.lc = 1;
    sCfg.stall_ms = 50;
    sCfg.threads_every = 600;
    sCfg.tape = 0;
    sCfg.rng_frame = -1;
    sIniTaken = -1;
    sIniUnknown[0] = 0;
    FILE *f = fopen(DIR "/rb_probe.ini", "r");
    if (!f)
        return;
    sIniTaken = 0;
    char line[256];
    int first = 1;
    while (fgets(line, sizeof(line), f)) {
        char *l = line;
        if (first && (uint8_t) l[0] == 0xEF && (uint8_t) l[1] == 0xBB && (uint8_t) l[2] == 0xBF)
            l += 3;   /* a UTF-8 byte order mark (Notepad's) */
        first = 0;
        l = trim(l);
        char *eq = strchr(l, '=');
        if (!eq || l[0] == '#' || l[0] == ';')
            continue;
        *eq = 0;
        const char *k = trim(l), *v = trim(eq + 1);
        int n = atoi(v);
        const int taken0 = sIniTaken++;
        if (!strcmp(k, "g_every") && n > 0) sCfg.g_every = n;
        else if (!strcmp(k, "v_every") && n >= 0) sCfg.v_every = n;
        else if (!strcmp(k, "bench")) {
            sCfg.dma_only = !strncmp(v, "dma", 3);
            sCfg.bench = sCfg.dma_only ? 1 : n;
        }
        else if (!strcmp(k, "bench_delay_s") && n >= 0) sCfg.bench_delay_s = n;
        else if (!strcmp(k, "dmae")) sCfg.dmae = n;
        else if (!strcmp(k, "lc")) sCfg.lc = n;
        else if (!strcmp(k, "stall_ms") && n >= 0) sCfg.stall_ms = n;
        else if (!strcmp(k, "threads_every") && n >= 0) sCfg.threads_every = n;
        else if (!strcmp(k, "tape")) sCfg.tape = !strncmp(v, "record", 6) ? 1 : !strncmp(v, "replay", 6) ? 2 : 0;
        else if (!strcmp(k, "rng_frame")) sCfg.rng_frame = n;
        else if (!strcmp(k, "rng")) {
            int i = 0;
            for (const char *p = v; p[0] && p[1] && i < 64; p += 2) {
                int a = hexval(p[0]), b = hexval(p[1]);
                if (a < 0 || b < 0)
                    break;
                sCfg.rng[i++] = (uint8_t) (a << 4 | b);
            }
            if (i != 64)
                sCfg.rng_frame = -2;   /* refused below */
        }
        else {
            sIniTaken = taken0;
            const size_t u = strlen(sIniUnknown);
            if (u + strlen(k) + 3 < sizeof(sIniUnknown))
                snprintf(sIniUnknown + u, sizeof(sIniUnknown) - u, "%s%s", u ? ", " : "", k);
        }
    }
    fclose(f);
}

/* ---- the GamePad tape (rb_tape.bin): "RBPTAPE1", then {u32 battle frame, u16 read in the frame, u16 samples, s32 ret,
 * s32 error, samples x VPADStatus} big-endian as the console writes them */
#define TAPE_MAX (4u * 1024u * 1024u)
static uint8_t *sTape = NULL;
static uint32_t sTapeLen = 0, sTapePos = 0;
static int sTapeOn = 0;

static void tape_load(void) {
    FILE *f = fopen(DIR "/rb_tape.bin", "rb");
    sTape = (uint8_t *) malloc(TAPE_MAX);
    if (!f || !sTape) {
        rbp_log(RBP_LOG_PROBE, "[tape] replay asked for, but no rb_tape.bin (or no memory): the pads stay live");
        if (f) fclose(f);
        sCfg.tape = 0;
        return;
    }
    sTapeLen = (uint32_t) fread(sTape, 1, TAPE_MAX, f);
    fclose(f);
    if (sTapeLen < 8 || memcmp(sTape, "RBPTAPE1", 8)) {
        rbp_log(RBP_LOG_PROBE, "[tape] rb_tape.bin isn't a tape: the pads stay live");
        sCfg.tape = 0;
        return;
    }
    rbp_log(RBP_LOG_PROBE, "[tape] replaying rb_tape.bin (%u bytes)", (unsigned) sTapeLen);
}

static void tape_save(void) {
    if (sCfg.tape != 1 || !sTape || sTapeLen <= 8)
        return;
    FILE *f = fopen(DIR "/rb_tape.bin", "wb");
    if (f) {
        fwrite(sTape, 1, sTapeLen, f);
        fclose(f);
    }
    rbp_log(RBP_LOG_PROBE, "[tape] recorded %u bytes to rb_tape.bin", (unsigned) sTapeLen);
    sTapeLen = 8;
}

/* ---- the main thread's waits (the WUPS replacements below add to these; only the main thread writes them) */
#define NSITES 8
typedef struct {
    uint32_t lr, calls;
    uint64_t ticks;
} site_t;
enum { W_EVENT, W_EVENT_TO, W_VSYNC, W_FLIP, W_KINDS };
static const char *WNAME[W_KINDS] = {"OSWaitEvent", "OSWaitEventWithTimeout", "GX2WaitForVsync", "GX2WaitForFlip"};
static volatile uint64_t sWaitTicks = 0, sRenderWaitTicks = 0;   /* since the last tick */
static site_t sSites[W_KINDS][NSITES];                             /* since the last [waits] line */
static uint32_t sSiteOther[W_KINDS];
/* the display waits of the other threads (who swaps): the first thread seen, its calls and time */
static OSThread *volatile sDispThread[2];
static volatile uint32_t sDispCalls[2];
static volatile uint64_t sDispTicks[2];

static void wait_add(int kind, uint32_t lr, uint64_t ticks) {
    sWaitTicks += ticks;
    if (kind == W_EVENT && lr == RENDER_WAIT_LR + sCodeDelta)
        sRenderWaitTicks += ticks;
    site_t *s = sSites[kind];
    for (int i = 0; i < NSITES; i++) {
        if (s[i].lr == lr || !s[i].lr) {
            s[i].lr = lr;
            s[i].calls++;
            s[i].ticks += ticks;
            return;
        }
    }
    sSiteOther[kind]++;
}

static void disp_other(int k, uint64_t ticks) {
    OSThread *me = OSGetCurrentThread();
    if (!sDispThread[k])
        sDispThread[k] = me;
    if (sDispThread[k] == me) {
        sDispCalls[k]++;
        sDispTicks[k] += ticks;
    }
}

/* ---- the battle session and its statistics */
typedef struct {
    rbp_dist pass, wait, busy, game, core;
    uint64_t gSum, renderSum;
    uint32_t gMax, cores[4];
} stats_t;

static uint32_t sSession = 0, sInSession = 0, sQuiet = 0, sLastBf = 0xFFFFFFFFu, sReadInFrame = 0;
static uint64_t sTicks = 0;
static volatile uint64_t sLastTb = 0;     /* the last tick (the timebase), read by the bench's and the writer's gates */
static volatile uint32_t sCalm = 0;       /* passes in a row of 20 ms or less */
static uint64_t sLastCore = 0;
static uint32_t sStalls = 0, sMenuPasses = 0;
static stats_t sWin, sAll;
static int sRngDone = 0;

static void stats_add(stats_t *s, uint32_t passUs, uint32_t waitUs, uint32_t coreUs, uint32_t gUs, uint32_t renderUs, int core) {
    const uint32_t busy = rbp_busy_us(passUs, waitUs);
    rbp_dist_add(&s->pass, passUs);
    rbp_dist_add(&s->wait, waitUs);
    rbp_dist_add(&s->busy, busy);
    rbp_dist_add(&s->game, rbp_busy_us(busy, gUs));
    if (rbp_ct_ok())
        rbp_dist_add(&s->core, coreUs);
    s->gSum += gUs;
    s->renderSum += renderUs;
    if (gUs > s->gMax) s->gMax = gUs;
    s->cores[core >= 0 && core < 3 ? core : 3]++;
}

#define MS(us) ((double) (us) / 1000.0)
static void stats_line(const char *what, const stats_t *s) {
    const uint32_t n = s->pass.n;
    if (!n)
        return;
    char core[120] = "no core-time counter (see [coretime])";
    if (s->core.n)
        snprintf(core, sizeof(core), "%.3f ms avg, p50 %.2f, p99 %.2f, max %.3f", MS(rbp_dist_avg(&s->core)),
                 MS(rbp_dist_pct(&s->core, 0.50)), MS(rbp_dist_pct(&s->core, 0.99)), MS(s->core.max));
    rbp_log(RBP_LOG_PROBE,
            "[frames] session %u %s: %u ticks on cores 0/1/2 %u/%u/%u; the main loop's pass %.3f ms avg, p50 %.2f, p99 %.2f, "
            "p99.9 %.2f, max %.3f, %u over 17.5 ms, %u over 25 ms; the main thread's waits %.3f ms avg (the render's done "
            "event %.3f), max %.3f; busy (the pass less its waits) %.3f ms avg, p50 %.2f, p95 %.2f, p99 %.2f, max %.3f; the "
            "game's own (busy less the G line) %.3f ms avg, p99 %.2f; core time %s; this plugin's G line %.3f ms avg, %.3f max",
            (unsigned) sSession, what, (unsigned) n, (unsigned) s->cores[0], (unsigned) s->cores[1], (unsigned) s->cores[2],
            MS(rbp_dist_avg(&s->pass)), MS(rbp_dist_pct(&s->pass, 0.50)), MS(rbp_dist_pct(&s->pass, 0.99)),
            MS(rbp_dist_pct(&s->pass, 0.999)), MS(s->pass.max), (unsigned) rbp_dist_over(&s->pass, 17500),
            (unsigned) rbp_dist_over(&s->pass, 25000), MS(rbp_dist_avg(&s->wait)), MS((double) s->renderSum / n),
            MS(s->wait.max), MS(rbp_dist_avg(&s->busy)), MS(rbp_dist_pct(&s->busy, 0.50)), MS(rbp_dist_pct(&s->busy, 0.95)),
            MS(rbp_dist_pct(&s->busy, 0.99)), MS(s->busy.max), MS(rbp_dist_avg(&s->game)), MS(rbp_dist_pct(&s->game, 0.99)),
            core, MS((double) s->gSum / n), MS(s->gMax));
}

/* the waits by call site since the last line, a pass's share of each (passes: the ticks they cover) */
static void waits_line(uint32_t passes) {
    if (!passes)
        return;
    const uint32_t hz = OSTimerClockSpeed;
    char out[1400];
    size_t o = (size_t) snprintf(out, sizeof(out), "[waits] the main thread, the last %u passes:", (unsigned) passes);
    for (int k = 0; k < W_KINDS; k++) {
        for (int i = 0; i < NSITES && sSites[k][i].lr && o + 160 < sizeof(out); i++) {
            const site_t *st = &sSites[k][i];
            o += (size_t) snprintf(out + o, sizeof(out) - o, " %s from 0x%08x (0x%08x in the file%s) %u calls, %.3f ms a pass;",
                                   WNAME[k], (unsigned) st->lr, (unsigned) (st->lr - sCodeDelta),
                                   k == W_EVENT && st->lr == RENDER_WAIT_LR + sCodeDelta ? ": the render's done event" : "",
                                   (unsigned) st->calls, (double) st->ticks * 1000.0 / hz / passes);
        }
        if (sSiteOther[k] && o + 80 < sizeof(out))
            o += (size_t) snprintf(out + o, sizeof(out) - o, " %s from other sites %u calls;", WNAME[k],
                                   (unsigned) sSiteOther[k]);
    }
    for (int k = 0; k < 2 && o + 160 < sizeof(out); k++) {
        OSThread *t = sDispThread[k];
        if (!t)
            continue;
        const char *nm = OSGetThreadName(t);
        o += (size_t) snprintf(out + o, sizeof(out) - o, " %s by %s (cores 0x%x, last on %d): %u calls, %.3f ms avg;",
                               WNAME[W_VSYNC + k], nm ? nm : "(no name)", (unsigned) OSGetThreadAffinity(t), rbp_ct_core(t),
                               (unsigned) sDispCalls[k],
                               sDispCalls[k] ? (double) sDispTicks[k] * 1000.0 / hz / sDispCalls[k] : 0.0);
        sDispCalls[k] = 0;
        sDispTicks[k] = 0;
    }
    rbp_log(RBP_LOG_PROBE, "%s", out);
    memset(sSites, 0, sizeof(sSites));
    memset(sSiteOther, 0, sizeof(sSiteOther));
}

/* every thread on the active list: its core time since the last table, per battle tick */
#define MAXT 64
static struct {
    OSThread *t;
    uint64_t us;
} sPrevT[MAXT];
static uint32_t sPrevTN = 0, sPrevTTicks = 0;

static void thread_table(void) {
    if (!rbp_ct_ok())
        return;
    OSThread *list[MAXT];
    uint64_t now[MAXT];
    uint32_t n = 0;
    OSThread *t = sMain;
    for (uint32_t guard = 0; t && guard < 256 && OSIsAddressValid((uint32_t) t->activeLink.prev); guard++)
        t = t->activeLink.prev;   /* to the head */
    for (uint32_t guard = 0; t && n < MAXT && guard < 256; guard++) {
        list[n++] = t;
        OSThread *nx = t->activeLink.next;
        if (!nx || !OSIsAddressValid((uint32_t) nx))
            break;
        t = nx;
    }
    const uint32_t ticks = (uint32_t) sTicks - sPrevTTicks;
    double sum[3] = {0, 0, 0};
    for (uint32_t i = 0; i < n; i++) {
        now[i] = rbp_ct_us(list[i], list[i] == sMain);
        int seen = 0;
        uint64_t prev = 0;
        for (uint32_t k = 0; k < sPrevTN; k++)
            if (sPrevT[k].t == list[i]) {
                prev = sPrevT[k].us;
                seen = 1;
            }
        if (!seen || !ticks || now[i] < prev)
            continue;
        const double ms = (double) (now[i] - prev) / 1000.0 / ticks;
        const int core = rbp_ct_core(list[i]);
        if (core >= 0)
            sum[core] += ms;
        if (ms < 0.005)
            continue;   /* idle threads: in the per-core sums only */
        const char *name = OSGetThreadName(list[i]);
        rbp_log(RBP_LOG_PROBE, "[threads] %-34s cores 0x%x (last on %d) prio %2d: %.3f ms a tick%s", name ? name : "(no name)",
                (unsigned) OSGetThreadAffinity(list[i]), core, (int) OSGetThreadPriority(list[i]), ms,
                list[i] == sMain ? "  <- the game's main thread" : "");
    }
    if (sPrevTN && ticks)
        rbp_log(RBP_LOG_PROBE, "[threads] %u threads; by the core each last ran on: core 0 %.3f, core 1 %.3f, core 2 %.3f ms a tick",
                (unsigned) n, sum[0], sum[1], sum[2]);
    for (uint32_t i = 0; i < n; i++) {
        sPrevT[i].t = list[i];
        sPrevT[i].us = now[i];
    }
    sPrevTN = n;
    sPrevTTicks = (uint32_t) sTicks;
}

/* the gates: the bench runs only in calm menus (no battle, no load: 2 s of normal passes, the last one recent); the log
 * writer writes when the main loop has run normally for 1 s (a battle included) */
static int recent(void) {
    const uint64_t t = sLastTb;
    return t && rbp_tb() - t < (uint64_t) OSTimerClockSpeed / 10u;
}
static int calm_menus(void) {
    return !sInSession && sCalm >= 120 && recent();
}
static int io_gate(void) {
    return sCalm >= 60 && recent();
}

/* one main-loop pass: the state after the last scene step, before the next one's pad read */
static void tick(void) {
    const uint64_t now = rbp_tb();
    const uint32_t hz = OSTimerClockSpeed;
    const uint64_t coreNow = rbp_ct_us(sMain, 1);
    const uint32_t periodUs = sLastTb ? (uint32_t) ((now - sLastTb) * 1000000ull / hz) : 0;
    const uint32_t waitUs = (uint32_t) (sWaitTicks * 1000000ull / hz), renderUs = (uint32_t) (sRenderWaitTicks * 1000000ull / hz);
    const uint32_t coreUs = sLastCore && coreNow >= sLastCore ? (uint32_t) (coreNow - sLastCore) : 0;
    const int core = (int) OSGetCoreId();
    sWaitTicks = 0;
    sRenderWaitTicks = 0;
    sLastTb = now;
    sLastCore = coreNow;
    sTicks++;
    sCalm = periodUs && periodUs <= 20000 ? sCalm + 1 : 0;
    if (sCfg.stall_ms && periodUs > (uint32_t) sCfg.stall_ms * 1000u && sStalls < 400) {
        sStalls++;
        rbp_log(RBP_LOG_PROBE, "[stall] a main-loop pass of %.1f ms (%.1f ms of it waiting) ending at %.2f s, %s", MS(periodUs),
                MS(waitUs), rbp_log_uptime_s(), sInSession ? "in a battle session" : "outside a battle");
    }
    if (!sInSession) {
        /* outside a battle only the fighters are counted (v0.1 hashed the whole G line every pass, menus and loads too) */
        sMenuPasses++;
        if (!rbp_live_fighters(&sMem))
            return;
    }
    static char fields[1600];
    rbp_gworld w;
    const uint64_t g0 = rbp_tb();
    uint64_t total = rbp_gline(&sMem, fields, sizeof(fields), &w);
    const uint32_t gUs = (uint32_t) ((rbp_tb() - g0) * 1000000ull / hz);
    const int battle = w.fighters > 0;
    if (battle && !sInSession) {
        sInSession = 1;
        sSession++;
        sRngDone = 0;
        sLastBf = 0xFFFFFFFFu;
        memset(&sWin, 0, sizeof(sWin));
        memset(&sAll, 0, sizeof(sAll));
        memset(sSites, 0, sizeof(sSites));
        memset(sSiteOther, 0, sizeof(sSiteOther));
        rbp_log(RBP_LOG_SUMS, "S %u console code+0x%08x data+0x%08x battle_frames %u", (unsigned) sSession,
                (unsigned) sCodeDelta, (unsigned) sDataDelta, (unsigned) w.battle_frames);
        rbp_log(RBP_LOG_PROBE, "[session] %u starts at battle frame %u (%u fighters) at %.2f s, after %u passes outside a battle",
                (unsigned) sSession, (unsigned) w.battle_frames, (unsigned) w.fighters, rbp_log_uptime_s(),
                (unsigned) sMenuPasses);
        sMenuPasses = 0;
        rbp_memory_report("at the battle's start");
        if (sCfg.tape == 1 && sTape && sTapeLen < 8) {
            memcpy(sTape, "RBPTAPE1", 8);
            sTapeLen = 8;
        }
        if (sCfg.tape == 2 && sTape) {
            sTapeOn = 1;
            sTapePos = 8;
        }
    }
    if (!sInSession)
        return;
    sQuiet = battle ? 0 : sQuiet + 1;
    if (sQuiet > 120) {   /* two seconds without fighters: the battle is over */
        stats_line("ends: the whole battle", &sAll);
        rbp_log(RBP_LOG_PROBE, "[session] %u ends at %.2f s", (unsigned) sSession, rbp_log_uptime_s());
        sInSession = 0;
        sTapeOn = 0;
        tape_save();
        return;
    }
    if (w.battle_frames != sLastBf) {
        sReadInFrame = 0;
        if (sCfg.g_every && w.battle_frames % (uint32_t) sCfg.g_every == 0) {
            rbp_log(RBP_LOG_SUMS, "G %u %u %016llx%s", (unsigned) sSession, (unsigned) w.battle_frames,
                    (unsigned long long) total, fields);
            float sp;
            memcpy(&sp, &w.speed_bits, 4);
            rbp_log(RBP_LOG_SUMS, "V %u %u world speed=%.4f battle_frames=%u timer=%u fighters=%u objects=%u",
                    (unsigned) sSession, (unsigned) w.battle_frames, (double) sp, (unsigned) w.battle_frames,
                    (unsigned) w.timer, (unsigned) w.fighters, (unsigned) w.objects);
        }
        if (sCfg.v_every && w.battle_frames % (uint32_t) sCfg.v_every == 0) {
            static char v[1200];
            rbp_vfighters(&sMem, v, sizeof(v));
            for (char *p = v, *e; *p; p = e + 1) {
                e = strchr(p, '\n');
                if (e) *e = 0;
                rbp_log(RBP_LOG_SUMS, "V %u %u %s", (unsigned) sSession, (unsigned) w.battle_frames, p);
                if (!e) break;
            }
        }
        if ((int) w.battle_frames == sCfg.rng_frame && !sRngDone) {
            memcpy((void *) sMem.rng_base, sCfg.rng, 64);
            DCFlushRange((void *) sMem.rng_base, 64);
            sRngDone = 1;
            rbp_log(RBP_LOG_PROBE, "[rng] the 4 RNG states set at battle frame %u (rb_probe.ini)", (unsigned) w.battle_frames);
        }
        sLastBf = w.battle_frames;
    }
    if (periodUs) {
        stats_add(&sWin, periodUs, waitUs, coreUs, gUs, renderUs, core);
        stats_add(&sAll, periodUs, waitUs, coreUs, gUs, renderUs, core);
        rbp_log(RBP_LOG_FRAMES_CSV, "%u,%u,%u,%u,%u,%u,%u,%u,%u,%d", (unsigned) sSession, (unsigned) w.battle_frames,
                (unsigned) periodUs, (unsigned) waitUs, (unsigned) rbp_busy_us(periodUs, waitUs), (unsigned) renderUs,
                rbp_ct_ok() ? (unsigned) coreUs : 0u, (unsigned) gUs, (unsigned) w.fighters, core);
    }
    if (sWin.pass.n >= 600) {
        char what[48];
        snprintf(what, sizeof(what), "battle frame %u: the last 600", (unsigned) w.battle_frames);
        stats_line(what, &sWin);
        waits_line(sWin.pass.n);
        memset(&sWin, 0, sizeof(sWin));
    }
    if (sCfg.threads_every && sTicks % (uint64_t) sCfg.threads_every == 0)
        thread_table();
}

/* after the real call: record or replay this read */
static void tape_after(VPADStatus *buf, uint32_t count, int32_t *ret, VPADReadError *err) {
    if (!sInSession)
        return;
    const uint32_t bf = sLastBf, idx = sReadInFrame++;
    if (sCfg.tape == 1 && sTape) {
        uint32_t ns = *ret > 0 ? (uint32_t) *ret : 0;
        if (ns > count) ns = count;
        uint32_t need = 16 + ns * sizeof(VPADStatus);
        if (sTapeLen + need > TAPE_MAX)
            return;
        uint8_t *p = sTape + sTapeLen;
        uint32_t h[4] = {bf, (idx << 16) | ns, (uint32_t) *ret, err ? (uint32_t) *err : 0};
        memcpy(p, h, 16);
        memcpy(p + 16, buf, ns * sizeof(VPADStatus));
        sTapeLen += need;
    } else if (sTapeOn) {
        if (sTapePos + 16 > sTapeLen) {
            rbp_log(RBP_LOG_PROBE, "[tape] the tape ended at battle frame %u: the pads are live from here", (unsigned) bf);
            sTapeOn = 0;
            return;
        }
        uint32_t h[4];
        memcpy(h, sTape + sTapePos, 16);
        uint32_t ns = h[1] & 0xFFFF;
        if (h[0] != bf || (h[1] >> 16) != idx || ns > count || sTapePos + 16 + ns * sizeof(VPADStatus) > sTapeLen) {
            rbp_log(RBP_LOG_PROBE, "[tape] replay stopped at battle frame %u read %u: the tape's next read is frame %u read %u",
                    (unsigned) bf, (unsigned) idx, (unsigned) h[0], (unsigned) (h[1] >> 16));
            sTapeOn = 0;
            return;
        }
        memcpy(buf, sTape + sTapePos + 16, ns * sizeof(VPADStatus));
        *ret = (int32_t) h[2];
        if (err)
            *err = (VPADReadError) h[3];
        sTapePos += 16 + ns * sizeof(VPADStatus);
    }
}

DECL_FUNCTION(int32_t, VPADRead, VPADChan chan, VPADStatus *buffers, uint32_t count, VPADReadError *error) {
    int game = 0;
    if (sIsSmash && chan == VPAD_CHAN_0 && !sFailed) {
        if (!sLocated) {
            if (locate()) {
                sLocated = 1;
                setup_mem();
                rbp_log(RBP_LOG_PROBE, "[locate] the game's code at +0x%08x from its link addresses, its data at +0x%08x "
                        "(image 0x%08x-0x%08x); the MEM2 arena 0x%08x-0x%08x", (unsigned) sCodeDelta, (unsigned) sDataDelta,
                        (unsigned) sImgLo, (unsigned) sImgHi, (unsigned) sMem2Lo, (unsigned) sMem2Hi);
                rbp_memory_report("found the game");
                /* the core-time calibration always; the copy tests if bench=1 */
                rbp_bench_cfg b = {.game_src = sImgHi ? DATA_START + sDataDelta : 0, .game_src_size = 4u * 1024u * 1024u,
                                   .bench = sCfg.bench, .dma_only = sCfg.dma_only, .dmae = sCfg.dmae, .lc = sCfg.lc,
                                   .delay_s = sCfg.bench_delay_s, .calm = calm_menus};
                rbp_bench_start(&b);
            } else {
                sFailed = 1;
                rbp_log(RBP_LOG_PROBE, "[locate] the game's code isn't where a console or Cemu puts v288's: nothing measured");
            }
        }
        if (sLocated && (uint32_t) buffers == PAD_BUF + sDataDelta) {
            if (!sMain)
                sMain = OSGetCurrentThread();
            if (OSGetCurrentThread() == sMain) {
                game = 1;
                tick();
            }
        }
    }
    int32_t r = real_VPADRead(chan, buffers, count, error);
    if (game && sCfg.tape)
        tape_after(buffers, count, &r, error);
    return r;
}
WUPS_MUST_REPLACE_FOR_PROCESS(VPADRead, WUPS_LOADER_LIBRARY_VPAD, VPADRead, WUPS_FP_TARGET_PROCESS_GAME);

/* The waits. Each one calls the real function at once; only the game's main thread (once VPADRead has found it) is timed,
 * and, for the display waits, the first other thread that calls them (who swaps). The return address is the caller's: the
 * replacement is reached by a branch that keeps the link register (Aroma's function patcher), and the [waits] lines show it
 * (0x033026F0 + the code's move for the render's done event). */
DECL_FUNCTION(void, OSWaitEvent, OSEvent *event) {
    OSThread *m = sMain;
    if (!m || OSGetCurrentThread() != m) {
        real_OSWaitEvent(event);
        return;
    }
    const uint32_t lr = (uint32_t) __builtin_return_address(0);
    const uint64_t t0 = rbp_tb();
    real_OSWaitEvent(event);
    wait_add(W_EVENT, lr, rbp_tb() - t0);
}
WUPS_MUST_REPLACE_FOR_PROCESS(OSWaitEvent, WUPS_LOADER_LIBRARY_COREINIT, OSWaitEvent, WUPS_FP_TARGET_PROCESS_GAME);

DECL_FUNCTION(BOOL, OSWaitEventWithTimeout, OSEvent *event, OSTime timeout) {
    OSThread *m = sMain;
    if (!m || OSGetCurrentThread() != m)
        return real_OSWaitEventWithTimeout(event, timeout);
    const uint32_t lr = (uint32_t) __builtin_return_address(0);
    const uint64_t t0 = rbp_tb();
    BOOL r = real_OSWaitEventWithTimeout(event, timeout);
    wait_add(W_EVENT_TO, lr, rbp_tb() - t0);
    return r;
}
WUPS_MUST_REPLACE_FOR_PROCESS(OSWaitEventWithTimeout, WUPS_LOADER_LIBRARY_COREINIT, OSWaitEventWithTimeout,
                              WUPS_FP_TARGET_PROCESS_GAME);

DECL_FUNCTION(void, GX2WaitForVsync) {
    OSThread *m = sMain;
    if (!m) {
        real_GX2WaitForVsync();
        return;
    }
    const uint32_t lr = (uint32_t) __builtin_return_address(0);
    const uint64_t t0 = rbp_tb();
    real_GX2WaitForVsync();
    const uint64_t d = rbp_tb() - t0;
    if (OSGetCurrentThread() == m)
        wait_add(W_VSYNC, lr, d);
    else
        disp_other(0, d);
}
WUPS_MUST_REPLACE_FOR_PROCESS(GX2WaitForVsync, WUPS_LOADER_LIBRARY_GX2, GX2WaitForVsync, WUPS_FP_TARGET_PROCESS_GAME);

DECL_FUNCTION(void, GX2WaitForFlip) {
    OSThread *m = sMain;
    if (!m) {
        real_GX2WaitForFlip();
        return;
    }
    const uint32_t lr = (uint32_t) __builtin_return_address(0);
    const uint64_t t0 = rbp_tb();
    real_GX2WaitForFlip();
    const uint64_t d = rbp_tb() - t0;
    if (OSGetCurrentThread() == m)
        wait_add(W_FLIP, lr, d);
    else
        disp_other(1, d);
}
WUPS_MUST_REPLACE_FOR_PROCESS(GX2WaitForFlip, WUPS_LOADER_LIBRARY_GX2, GX2WaitForFlip, WUPS_FP_TARGET_PROCESS_GAME);

static int is_smash(uint64_t tid) {
    return tid == 0x0005000010144F00ULL || tid == 0x0005000010145000ULL || tid == 0x0005000010110E00ULL;
}

INITIALIZE_PLUGIN() {
}

DEINITIALIZE_PLUGIN() {
}

ON_APPLICATION_START() {
    sIsSmash = is_smash(OSGetTitleID());
    if (!sIsSmash)
        return;
    sLocated = sFailed = 0;
    sMain = NULL;
    sInSession = 0;
    sSession = 0;
    sTicks = 0;
    sLastTb = 0;
    sLastCore = 0;
    sCalm = 0;
    sStalls = sMenuPasses = 0;
    sWaitTicks = sRenderWaitTicks = 0;
    memset(sSites, 0, sizeof(sSites));
    memset(sSiteOther, 0, sizeof(sSiteOther));
    sDispThread[0] = sDispThread[1] = NULL;
    sDispCalls[0] = sDispCalls[1] = 0;
    sDispTicks[0] = sDispTicks[1] = 0;
    sPrevTN = 0;
    mkdir("fs:/vol/external01/wiiu", 0777);
    mkdir(DIR, 0777);
    read_cfg();
    if (!rbp_log_open(DIR)) {
        OSReport("[rb_probe] can't write to %s: nothing measured\n", DIR);
        sIsSmash = 0;
        return;
    }
    rbp_log_set_gate(io_gate);
    rbp_log(RBP_LOG_PROBE, "[rb_probe] v0.4, title %016llX; g_every %d, v_every %d, bench %s (after %d s, DMA engine %d, locked "
            "cache %d), threads_every %d, stall_ms %d, tape %d, rng_frame %d", (unsigned long long) OSGetTitleID(), sCfg.g_every,
            sCfg.v_every, sCfg.dma_only ? "dma" : sCfg.bench ? "1" : "0", sCfg.bench_delay_s, sCfg.dmae, sCfg.lc,
            sCfg.threads_every, sCfg.stall_ms, sCfg.tape, sCfg.rng_frame);
    if (sIniTaken < 0)
        rbp_log(RBP_LOG_PROBE, "[rb_probe] no %s/rb_probe.ini: every setting at its default", DIR);
    else
        rbp_log(RBP_LOG_PROBE, "[rb_probe] %s/rb_probe.ini: %d setting%s taken%s%s", DIR, sIniTaken, sIniTaken == 1 ? "" : "s",
                sIniUnknown[0] ? "; not taken (an unknown key or a value out of range): " : "", sIniUnknown);
    rbp_log(RBP_LOG_FRAMES_CSV, "session,battle_frames,pass_us,wait_us,busy_us,render_wait_us,core_us,gline_us,fighters,core");
    rbp_log(RBP_LOG_SUMS, "# rb_probe (Wii U console): G / V lines as the Cemu probe's; frames are the battle's own counter "
            "(tools/wiiu_rb_probe/align_frames.py moves them onto a Cemu log's)");
    if (sCfg.rng_frame == -2)
        rbp_log(RBP_LOG_PROBE, "[rng] rb_probe.ini's rng= isn't 128 hex digits: no RNG write");
    if (sCfg.tape == 2)
        tape_load();
    else if (sCfg.tape == 1) {
        sTape = (uint8_t *) malloc(TAPE_MAX);
        sTapeLen = 0;
        if (!sTape)
            sCfg.tape = 0;
    }
}

ON_APPLICATION_REQUESTS_EXIT() {
    rbp_bench_stop();
}

ON_APPLICATION_ENDS() {
    if (!sIsSmash)
        return;
    rbp_bench_stop();
    sMain = NULL;   /* the waits pass straight through from here */
    if (sInSession) {
        stats_line("ends with the game: the whole battle", &sAll);
        tape_save();
    }
    rbp_log_set_gate(NULL);
    rbp_log_close();
    free(sTape);
    sTape = NULL;
    sTapeLen = 0;
    sIsSmash = 0;
}
