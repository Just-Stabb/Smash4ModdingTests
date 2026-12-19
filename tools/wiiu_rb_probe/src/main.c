/*
 * rb_probe: the console measurement plugin of docs/rollback-console.md (P0). Smash 4 v288 (its cross_f.rpx; update v304 runs
 * the same file) on a Wii U with Aroma.
 *
 * What it does, and nothing else:
 *   - reads where the console's loader put the game (code and data moves: the game's own relocated words; nothing if
 *     they don't agree);
 *   - replaces the system's VPADRead for the game (WUPS function replacement of a system library function; the game's
 *     code is not touched). The game's pad wrapper (0x03370848, buffer 0x10574160) reads the GamePad once a main-loop
 *     pass on the game's main thread, at the start of the scene step: that call is this plugin's tick;
 *   - at each tick: the wall time since the last one, the main thread's core time since the last one (coreinit's
 *     OSThread::coreTimeConsumedNs), and in a battle the Cemu probe's G line (src/ghash.c) with the battle's frame counter;
 *     every 600 battle ticks a summary and every thread's core time (rb_probe.log); a CSV line per tick (rb_frames.csv);
 *   - once, in the menus, the copy and memory measurements (src/bench.c) on a thread of its own;
 *   - optional (rb_probe.ini): record the GamePad's reads of a battle to sd:/wiiu/rb_probe/rb_tape.bin, or replay them; and
 *     write fixed RNG state at a battle frame (the only write to the game's memory, off by default).
 * It opens no socket and touches no save: its only files are under sd:/wiiu/rb_probe/.
 */
#include <wups.h>

#include <coreinit/cache.h>
#include <coreinit/debug.h>
#include <coreinit/memory.h>
#include <coreinit/memorymap.h>
#include <coreinit/thread.h>
#include <coreinit/time.h>
#include <coreinit/title.h>
#include <vpad/input.h>

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

#include "bench.h"
#include "ghash.h"
#include "logbuf.h"

WUPS_PLUGIN_NAME("rb_probe");
WUPS_PLUGIN_DESCRIPTION("Smash 4 rollback measurements: frame times, copy speed, gameplay checksums (offline, SD card only)");
WUPS_PLUGIN_VERSION("v0.1");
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
    int bench;          /* 1: the copy tests once (1) */
    int bench_delay_s;  /* (20) */
    int dmae;           /* the DMA engine's copies (0) */
    int threads_every;  /* the threads' table every N battle ticks (600) */
    int tape;           /* 0 off, 1 record, 2 replay */
    int rng_frame;      /* write rng[] at this battle frame (-1: never) */
    uint8_t rng[64];
} sCfg;

static uint32_t sCodeDelta, sDataDelta;
static int sLocated = 0, sFailed = 0, sIsSmash = 0;
static rbp_mem sMem;
static uint32_t sMem2Lo = 0, sMem2Hi = 0, sImgLo = 0, sImgHi = 0;
static OSThread *sMain = NULL;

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

static void read_cfg(void) {
    sCfg.g_every = 1;
    sCfg.v_every = 60;
    sCfg.bench = 1;
    sCfg.bench_delay_s = 20;
    sCfg.dmae = 0;
    sCfg.threads_every = 600;
    sCfg.tape = 0;
    sCfg.rng_frame = -1;
    FILE *f = fopen(DIR "/rb_probe.ini", "r");
    if (!f)
        return;
    char line[256];
    while (fgets(line, sizeof(line), f)) {
        char *eq = strchr(line, '=');
        if (!eq || line[0] == '#' || line[0] == ';')
            continue;
        *eq = 0;
        const char *k = line, *v = eq + 1;
        int n = atoi(v);
        if (!strcmp(k, "g_every") && n > 0) sCfg.g_every = n;
        else if (!strcmp(k, "v_every") && n >= 0) sCfg.v_every = n;
        else if (!strcmp(k, "bench")) sCfg.bench = n;
        else if (!strcmp(k, "bench_delay_s") && n >= 0) sCfg.bench_delay_s = n;
        else if (!strcmp(k, "dmae")) sCfg.dmae = n;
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

/* ---- the battle session and its statistics */
#define HB 160            /* 0.25 ms buckets to 40 ms */
typedef struct {
    uint32_t n, over, period[HB + 1], cpu[HB + 1];
    uint64_t periodSum, cpuSum, gSum;
    uint32_t periodMax, cpuMax, gMax;
} stats_t;

static uint32_t sSession = 0, sInSession = 0, sQuiet = 0, sLastBf = 0xFFFFFFFFu, sReadInFrame = 0;
static uint64_t sTicks = 0;
static OSTime sLastTime = 0;
static uint64_t sLastCpu = 0;
static stats_t sWin, sAll;
static int sRngDone = 0;

static void stats_add(stats_t *s, uint32_t periodUs, uint32_t cpuUs, uint32_t gUs) {
    s->n++;
    s->periodSum += periodUs;
    s->cpuSum += cpuUs;
    s->gSum += gUs;
    if (periodUs > s->periodMax) s->periodMax = periodUs;
    if (cpuUs > s->cpuMax) s->cpuMax = cpuUs;
    if (gUs > s->gMax) s->gMax = gUs;
    if (periodUs > 17500) s->over++;
    s->period[periodUs / 250 < HB ? periodUs / 250 : HB]++;
    s->cpu[cpuUs / 250 < HB ? cpuUs / 250 : HB]++;
}

static float pct(const uint32_t *h, uint32_t n, float p) {
    uint32_t want = (uint32_t) (p * (float) n), c = 0;
    for (int i = 0; i <= HB; i++) {
        c += h[i];
        if (c > want || (p >= 1.0f && c == n))
            return (float) (i + 1) * 0.25f;   /* the bucket's upper edge, ms */
    }
    return 40.25f;
}

static void stats_line(const char *what, const stats_t *s) {
    if (!s->n)
        return;
    rbp_log(RBP_LOG_PROBE,
            "[frames] session %u %s: %u ticks; the main loop's pass %.3f ms avg, %.3f max, %u over 17.5 ms; the main thread's "
            "core time a pass %.3f ms avg, p50 <= %.2f, p95 <= %.2f, p99 <= %.2f, max %.3f; this plugin's G line %.3f ms avg, "
            "%.3f max",
            (unsigned) sSession, what, (unsigned) s->n, (double) s->periodSum / s->n / 1000.0, s->periodMax / 1000.0,
            (unsigned) s->over, (double) s->cpuSum / s->n / 1000.0, (double) pct(s->cpu, s->n, 0.50f),
            (double) pct(s->cpu, s->n, 0.95f), (double) pct(s->cpu, s->n, 0.99f), s->cpuMax / 1000.0,
            (double) s->gSum / s->n / 1000.0, s->gMax / 1000.0);
}

/* every thread on the active list: its core time since the last table, per battle tick */
#define MAXT 64
static struct {
    OSThread *t;
    uint64_t ns;
} sPrevT[MAXT];
static uint32_t sPrevTN = 0, sPrevTTicks = 0;

static void thread_table(void) {
    OSThread *list[MAXT];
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
    uint32_t ticks = (uint32_t) sTicks - sPrevTTicks;
    for (uint32_t i = 0; i < n; i++) {
        uint64_t ns = list[i]->coreTimeConsumedNs, prev = 0;
        for (uint32_t k = 0; k < sPrevTN; k++)
            if (sPrevT[k].t == list[i])
                prev = sPrevT[k].ns;
        const char *name = OSGetThreadName(list[i]);
        if (prev && ticks)
            rbp_log(RBP_LOG_PROBE, "[threads] %-34s cores 0x%x prio %2d: %.3f ms a tick%s", name ? name : "(no name)",
                    (unsigned) OSGetThreadAffinity(list[i]), (int) OSGetThreadPriority(list[i]),
                    (double) (ns - prev) / 1e6 / ticks, list[i] == sMain ? "  <- the game's main thread" : "");
    }
    for (uint32_t i = 0; i < n; i++) {
        sPrevT[i].t = list[i];
        sPrevT[i].ns = list[i]->coreTimeConsumedNs;
    }
    sPrevTN = n;
    sPrevTTicks = (uint32_t) sTicks;
}

/* one main-loop pass: the state after the last scene step, before the next one's pad read */
static void tick(void) {
    OSTime now = OSGetSystemTime();
    uint64_t cpu = sMain->coreTimeConsumedNs;
    uint32_t periodUs = sLastTime ? (uint32_t) OSTicksToMicroseconds(now - sLastTime) : 0;
    uint32_t cpuUs = sLastCpu ? (uint32_t) ((cpu - sLastCpu) / 1000u) : 0;
    sLastTime = now;
    sLastCpu = cpu;
    sTicks++;
    static char fields[1600];
    rbp_gworld w;
    OSTick g0 = OSGetTick();
    uint64_t total = rbp_gline(&sMem, fields, sizeof(fields), &w);
    uint32_t gUs = (uint32_t) OSTicksToMicroseconds((uint32_t) (OSGetTick() - g0));
    const int battle = w.fighters > 0;
    if (battle && !sInSession) {
        sInSession = 1;
        sSession++;
        sRngDone = 0;
        sLastBf = 0xFFFFFFFFu;
        memset(&sWin, 0, sizeof(sWin));
        memset(&sAll, 0, sizeof(sAll));
        rbp_log(RBP_LOG_SUMS, "S %u console code+0x%08x data+0x%08x battle_frames %u", (unsigned) sSession,
                (unsigned) sCodeDelta, (unsigned) sDataDelta, (unsigned) w.battle_frames);
        rbp_log(RBP_LOG_PROBE, "[session] %u starts at battle frame %u (%u fighters)", (unsigned) sSession,
                (unsigned) w.battle_frames, (unsigned) w.fighters);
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
        stats_add(&sWin, periodUs, cpuUs, gUs);
        stats_add(&sAll, periodUs, cpuUs, gUs);
        rbp_log(RBP_LOG_FRAMES_CSV, "%u,%u,%u,%u,%u,%u", (unsigned) sSession, (unsigned) w.battle_frames,
                (unsigned) periodUs, (unsigned) cpuUs, (unsigned) gUs, (unsigned) w.fighters);
    }
    if (sWin.n >= 600) {
        char what[48];
        snprintf(what, sizeof(what), "battle frame %u: the last 600", (unsigned) w.battle_frames);
        stats_line(what, &sWin);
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
                if (sCfg.bench) {
                    rbp_bench_cfg b = {sImgHi ? DATA_START + sDataDelta : 0, 4u * 1024u * 1024u, sCfg.dmae, 0,
                                       sCfg.bench_delay_s};
                    rbp_bench_start(&b);
                }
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
    sLastTime = 0;
    sLastCpu = 0;
    sPrevTN = 0;
    mkdir("fs:/vol/external01/wiiu", 0777);
    mkdir(DIR, 0777);
    read_cfg();
    if (!rbp_log_open(DIR)) {
        OSReport("[rb_probe] can't write to %s: nothing measured\n", DIR);
        sIsSmash = 0;
        return;
    }
    rbp_log(RBP_LOG_PROBE, "[rb_probe] v0.1, title %016llX; g_every %d, v_every %d, bench %d (after %d s, DMA engine %d), "
            "threads_every %d, tape %d, rng_frame %d", (unsigned long long) OSGetTitleID(), sCfg.g_every, sCfg.v_every,
            sCfg.bench, sCfg.bench_delay_s, sCfg.dmae, sCfg.threads_every, sCfg.tape, sCfg.rng_frame);
    rbp_log(RBP_LOG_FRAMES_CSV, "session,battle_frames,pass_us,main_thread_core_us,gline_us,fighters");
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
    if (sInSession) {
        stats_line("ends with the game: the whole battle", &sAll);
        tape_save();
    }
    rbp_log_close();
    free(sTape);
    sTape = NULL;
    sTapeLen = 0;
    sIsSmash = 0;
}
