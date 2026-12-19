/* The plugin's statistics, in plain C with no system call: built into the plugin and into the host tests
 * (tests/fstats_test.c). Times are microseconds. */
#ifndef RBP_FSTATS_H
#define RBP_FSTATS_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* A distribution of times: 50 us buckets to 50 ms, everything above in the last one; the exact sum and maximum. */
#define RBP_BUCKET_US 50u
#define RBP_BUCKETS 1000u
typedef struct {
    uint32_t n, max;
    uint64_t sum;
    uint32_t h[RBP_BUCKETS + 1];
} rbp_dist;

void rbp_dist_add(rbp_dist *d, uint32_t us);
/* the p-th quantile (0 <= p <= 1), nearest rank: the upper edge of the bucket that holds it, never above the maximum */
uint32_t rbp_dist_pct(const rbp_dist *d, double p);
/* the average, us (0 when empty) */
double rbp_dist_avg(const rbp_dist *d);
/* how many values are above us */
uint32_t rbp_dist_over(const rbp_dist *d, uint32_t us);

/* A pass's split: the pass's wall time and the time the main thread waited in it. The busy time is the pass less the wait
 * (never below 0: a wait counted from before the pass's start is clamped). */
uint32_t rbp_busy_us(uint32_t pass_us, uint32_t wait_us);

/* The core-time counters' unit, from a calibration: `delta` is how much a counter moved while its thread spun for
 * `wall_ticks` timebase ticks (the spin is the thread's only work, so a counter of the thread's core time moves by about the
 * spin: less if the thread was preempted, never much more). RBP_CT_TICKS: it counts timebase ticks; RBP_CT_NS: nanoseconds;
 * RBP_CT_NONE: neither (0, or a value no counter of this thread's time can have). */
enum { RBP_CT_NONE = 0, RBP_CT_TICKS = 1, RBP_CT_NS = 2 };
int rbp_ct_unit(uint64_t delta, uint64_t wall_ticks, uint32_t timer_hz);
/* a counter's difference in microseconds, by its unit */
uint64_t rbp_ct_us_of(uint64_t delta, int unit, uint32_t timer_hz);
const char *rbp_ct_name(int unit);

/* The bench's figures: the median of n values (sorts v), and MB/s (10^6 bytes a second) of bytes in us. */
uint64_t rbp_median_u64(uint64_t *v, uint32_t n);
uint32_t rbp_mbps(uint64_t bytes, uint64_t us);

#ifdef __cplusplus
}
#endif

#endif
