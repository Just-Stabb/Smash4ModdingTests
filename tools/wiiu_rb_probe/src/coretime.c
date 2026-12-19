#include "coretime.h"

#include "fstats.h"
#include "logbuf.h"

#include <coreinit/core.h>
#include <coreinit/memorymap.h>
#include <coreinit/time.h>

#include <string.h>

/* the candidates, in the order they are preferred */
enum { C_LIVE, C_CTX, C_FIELD, C_U610, C_U618, C_U620, C_U628, C_N };
static const char *CNAME[C_N] = {
    "the context's coretime[] + (now - starttime)", "the context's coretime[] (to the last switch-out)",
    "OSThread::coreTimeConsumedNs (+0x600)", "OSThread +0x610", "OSThread +0x618", "OSThread +0x620", "OSThread +0x628"};

static volatile int sSelf = -1, sOther = -1, sSelfUnit = RBP_CT_NONE, sOtherUnit = RBP_CT_NONE;

uint64_t rbp_tb(void) {
    uint32_t hi, lo, hi2;
    do {
        __asm__ volatile("mftbu %0" : "=r"(hi));
        __asm__ volatile("mftb %0" : "=r"(lo));
        __asm__ volatile("mftbu %0" : "=r"(hi2));
    } while (hi != hi2);
    return ((uint64_t) hi << 32) | lo;
}

static uint64_t ctx_sum(const OSThread *t) {
    return t->context.coretime[0] + t->context.coretime[1] + t->context.coretime[2];
}

static uint64_t read_c(OSThread *t, int c, uint64_t now) {
    switch (c) {
        case C_LIVE: {
            uint64_t s = ctx_sum(t), st = t->context.starttime;
            return st && st <= now ? s + (now - st) : 0;
        }
        case C_CTX: return ctx_sum(t);
        case C_FIELD: return t->coreTimeConsumedNs;
        case C_U610: return (uint64_t) t->unk0x610;
        case C_U618: return (uint64_t) t->unk0x618;
        case C_U620: return (uint64_t) t->unk0x620;
        case C_U628: return (uint64_t) t->unk0x628;
    }
    return 0;
}

static void spin_once(int round, int unit[C_N]) {
    OSThread *me = OSGetCurrentThread();
    const uint32_t hz = OSTimerClockSpeed;
    uint64_t v0[C_N], v1[C_N], v2[C_N];
    uint64_t t0 = rbp_tb();
    for (int c = 0; c < C_N; c++)
        v0[c] = read_c(me, c, t0);
    const uint64_t spin = (uint64_t) hz * 30u / 1000u;
    uint64_t t1;
    volatile uint32_t sink = 0;
    do {
        for (int i = 0; i < 256; i++)
            sink += (uint32_t) i;
        t1 = rbp_tb();
    } while (t1 - t0 < spin);
    for (int c = 0; c < C_N; c++)
        v1[c] = read_c(me, c, t1);
    OSSleepTicks(OSMillisecondsToTicks(2));   /* a switch-out: the counters kept to the last switch-out catch up */
    uint64_t t2 = rbp_tb();
    for (int c = 0; c < C_N; c++)
        v2[c] = read_c(me, c, t2);
    for (int c = 0; c < C_N; c++) {
        /* the live sum is read at the spin's end; the others after the switch-out that follows it */
        const uint64_t end = c == C_LIVE ? v1[c] : v2[c];
        const uint64_t d = end > v0[c] ? end - v0[c] : 0;
        unit[c] = rbp_ct_unit(d, t1 - t0, hz);
        rbp_log(RBP_LOG_PROBE, "[coretime] calibration %d on core %d, a %.1f ms spin: %-48s 0x%016llx -> 0x%016llx -> 0x%016llx "
                "(+%llu: %s)", round, (int) OSGetCoreId(), (double) (t1 - t0) * 1000.0 / hz, CNAME[c],
                (unsigned long long) v0[c], (unsigned long long) v1[c], (unsigned long long) v2[c], (unsigned long long) d,
                rbp_ct_name(unit[c]));
    }
    rbp_log(RBP_LOG_PROBE, "[coretime] calibration %d: the context's starttime 0x%016llx, the timebase 0x%016llx at the end "
            "(wakeCount %llu, sink %u)", round, (unsigned long long) me->context.starttime, (unsigned long long) t2,
            (unsigned long long) me->wakeCount, (unsigned) sink);
}

void rbp_ct_calibrate(void) {
    int u1[C_N], u2[C_N];
    spin_once(1, u1);
    spin_once(2, u2);
    int self = -1, other = -1;
    for (int c = 0; c < C_N; c++) {
        if (u1[c] == RBP_CT_NONE || u1[c] != u2[c])
            continue;
        if (self < 0)
            self = c;
        if (other < 0 && c != C_LIVE)
            other = c;
    }
    if (self < 0 && other >= 0)
        self = other;
    sSelfUnit = self >= 0 ? u1[self] : RBP_CT_NONE;
    sOtherUnit = other >= 0 ? u1[other] : RBP_CT_NONE;
    sOther = other;
    sSelf = self;
    if (self < 0)
        rbp_log(RBP_LOG_PROBE, "[coretime] no counter moved with the spin in both rounds: no core times (the main thread's busy "
                "time comes from its waits only)");
    else
        rbp_log(RBP_LOG_PROBE, "[coretime] the main thread's core time: %s (%s); other threads': %s (%s)", CNAME[self],
                rbp_ct_name(sSelfUnit), other >= 0 ? CNAME[other] : "none", rbp_ct_name(sOtherUnit));
}

int rbp_ct_ok(void) {
    return sSelf >= 0;
}

uint64_t rbp_ct_us(OSThread *t, int self) {
    const int c = self ? sSelf : sOther, unit = self ? sSelfUnit : sOtherUnit;
    if (c < 0 || !t)
        return 0;
    return rbp_ct_us_of(read_c(t, c, rbp_tb()), unit, OSTimerClockSpeed);
}

int rbp_ct_core(OSThread *t) {
    if (!t)
        return -1;
    uint32_t u = t->context.upir;
    return u < 3 ? (int) u : -1;
}
