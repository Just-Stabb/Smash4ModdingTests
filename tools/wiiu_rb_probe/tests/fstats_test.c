/* src/fstats.c on a PC: the distributions, the busy time, the core-time unit and the bench's figures. Built and run by
 * run_tests.sh. */
#include "../src/fstats.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int fails = 0;
static void check(int ok, const char *what) {
    printf("%s: %s\n", ok ? "ok  " : "FAIL", what);
    if (!ok)
        fails++;
}

static int cmp_u32(const void *a, const void *b) {
    uint32_t x = *(const uint32_t *) a, y = *(const uint32_t *) b;
    return x < y ? -1 : x > y;
}

/* nearest rank on the exact values */
static uint32_t exact_pct(uint32_t *v, uint32_t n, double p) {
    qsort(v, n, sizeof(v[0]), cmp_u32);
    double r = p * n;
    uint32_t rank = (uint32_t) r;
    if ((double) rank < r) rank++;
    if (rank < 1) rank = 1;
    return v[rank - 1];
}

int main(void) {
    static rbp_dist d;
    static uint32_t v[20000];
    char msg[200];
    /* a frame-time like distribution: 16.6 - 16.8 ms, a few to 18.7, one load of 424 ms */
    srand(7);
    uint32_t n = 0;
    memset(&d, 0, sizeof(d));
    for (int i = 0; i < 12000; i++) {
        uint32_t us = 16600 + (uint32_t) (rand() % 200);
        if (i % 97 == 0) us = 17000 + (uint32_t) (rand() % 1700);
        v[n++] = us;
        rbp_dist_add(&d, us);
    }
    v[n++] = 424410;
    rbp_dist_add(&d, 424410);
    double sum = 0;
    for (uint32_t i = 0; i < n; i++) sum += v[i];
    check(d.n == n && fabs(rbp_dist_avg(&d) - sum / n) < 1e-6, "the average is exact");
    check(d.max == 424410, "the maximum is exact (a value past the last bucket)");
    const double ps[] = {0.0, 0.5, 0.95, 0.99, 0.999, 1.0};
    int okp = 1;
    for (int k = 0; k < 6; k++) {
        uint32_t want = exact_pct(v, n, ps[k]), got = rbp_dist_pct(&d, ps[k]);
        /* the bucket's upper edge: at most 49 us above the exact value, never below it, never above the maximum */
        if (got < want || got - want >= RBP_BUCKET_US || got > d.max) {
            okp = 0;
            printf("  p %.3f: exact %u, bucketed %u\n", ps[k], want, got);
        }
    }
    check(okp, "the percentiles (p0, p50, p95, p99, p99.9, max): the exact value's bucket, to 49 us above it");
    uint32_t over = 0;
    for (uint32_t i = 0; i < n; i++) over += v[i] > 25000;
    check(rbp_dist_over(&d, 25000) == over && over == 1, "over 25 ms: the load only");
    rbp_dist e;
    memset(&e, 0, sizeof(e));
    check(rbp_dist_pct(&e, 0.5) == 0 && rbp_dist_avg(&e) == 0.0, "an empty distribution gives 0");
    rbp_dist_add(&e, 3);
    check(rbp_dist_pct(&e, 0.99) == 3, "one value: every percentile is it (capped at the maximum)");

    check(rbp_busy_us(16683, 14000) == 2683 && rbp_busy_us(16683, 17000) == 0 && rbp_busy_us(0, 0) == 0,
          "busy = the pass less its waits, never below 0");

    const uint32_t hz = 62156250u;   /* the Wii U's timer: the bus (248.625 MHz) / 4 */
    const uint64_t spin = hz * 30ull / 1000ull;
    check(rbp_ct_unit(spin, spin, hz) == RBP_CT_TICKS, "a counter moving with the spin in ticks");
    check(rbp_ct_unit(spin / 2, spin, hz) == RBP_CT_TICKS, "the same, preempted half the time");
    check(rbp_ct_unit(30000000ull, spin, hz) == RBP_CT_NS, "a counter moving 30 ms in nanoseconds");
    check(rbp_ct_unit(0, spin, hz) == RBP_CT_NONE, "a counter that stays (v0.1's coreTimeConsumedNs on the console)");
    check(rbp_ct_unit(spin * 3, spin, hz) == RBP_CT_NONE && rbp_ct_unit(spin * 100, spin, hz) == RBP_CT_NONE,
          "a counter moving more than any thread's time can (3x, 100x the spin)");
    check(rbp_ct_us_of(hz, RBP_CT_TICKS, hz) == 1000000ull && rbp_ct_us_of(2500000ull, RBP_CT_NS, hz) == 2500ull &&
          rbp_ct_us_of(5, RBP_CT_NONE, hz) == 0, "counter differences in us by unit");

    uint64_t t[7] = {57400, 56, 57, 56, 58, 56, 60};
    check(rbp_median_u64(t, 7) == 57 && t[0] == 56 && t[6] == 57400, "the median of 7 runs (sorted in place)");
    check(rbp_mbps(4u * 1024u * 1024u, 57089) == 73 && rbp_mbps(64u * 1024u, 56) == 1170 && rbp_mbps(1, 0) == 0,
          "MB/s as run 1 printed them (bytes / us)");
    snprintf(msg, sizeof(msg), "%s", fails ? "FAILED" : "all passed");
    printf("%s\n", msg);
    return fails ? 1 : 0;
}
