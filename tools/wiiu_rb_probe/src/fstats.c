#include "fstats.h"

void rbp_dist_add(rbp_dist *d, uint32_t us) {
    d->n++;
    d->sum += us;
    if (us > d->max)
        d->max = us;
    uint32_t b = us / RBP_BUCKET_US;
    d->h[b < RBP_BUCKETS ? b : RBP_BUCKETS]++;
}

uint32_t rbp_dist_pct(const rbp_dist *d, double p) {
    if (!d->n)
        return 0;
    if (p < 0)
        p = 0;
    if (p > 1)
        p = 1;
    /* nearest rank: the smallest value with at least ceil(p * n) values at or below it (rank 1 for p = 0) */
    double r = p * (double) d->n;
    uint32_t rank = (uint32_t) r;
    if ((double) rank < r)
        rank++;
    if (rank < 1)
        rank = 1;
    uint32_t c = 0;
    for (uint32_t i = 0; i <= RBP_BUCKETS; i++) {
        c += d->h[i];
        if (c >= rank) {
            uint32_t edge = i < RBP_BUCKETS ? (i + 1) * RBP_BUCKET_US - 1 : d->max;
            return edge < d->max ? edge : d->max;
        }
    }
    return d->max;
}

double rbp_dist_avg(const rbp_dist *d) {
    return d->n ? (double) d->sum / (double) d->n : 0.0;
}

uint32_t rbp_dist_over(const rbp_dist *d, uint32_t us) {
    /* the values in buckets that start above us: to 50 us (a value less than 50 us above the limit can be missed) */
    uint32_t c = 0;
    for (uint32_t i = 0; i <= RBP_BUCKETS; i++) {
        uint32_t lo = i * RBP_BUCKET_US;
        if (lo > us)
            c += d->h[i];
    }
    return c;
}

uint32_t rbp_busy_us(uint32_t pass_us, uint32_t wait_us) {
    return wait_us >= pass_us ? 0 : pass_us - wait_us;
}

int rbp_ct_unit(uint64_t delta, uint64_t wall_ticks, uint32_t timer_hz) {
    if (!delta || !wall_ticks || !timer_hz)
        return RBP_CT_NONE;
    /* in ticks: between 0.3 and 1.2 of the spin (preempted for most of it at worst; a little over for the reads' own time) */
    double r = (double) delta / (double) wall_ticks;
    if (r >= 0.3 && r <= 1.2)
        return RBP_CT_TICKS;
    double ns_per_tick = 1e9 / (double) timer_hz;   /* 16.09 at 62.15 MHz: the two bands don't meet */
    if (r >= 0.3 * ns_per_tick && r <= 1.2 * ns_per_tick)
        return RBP_CT_NS;
    return RBP_CT_NONE;
}

uint64_t rbp_ct_us_of(uint64_t delta, int unit, uint32_t timer_hz) {
    if (unit == RBP_CT_TICKS && timer_hz)
        return delta * 1000000ull / timer_hz;
    if (unit == RBP_CT_NS)
        return delta / 1000u;
    return 0;
}

const char *rbp_ct_name(int unit) {
    return unit == RBP_CT_TICKS ? "timebase ticks" : unit == RBP_CT_NS ? "nanoseconds" : "nothing usable";
}

uint64_t rbp_median_u64(uint64_t *v, uint32_t n) {
    if (!n)
        return 0;
    for (uint32_t i = 1; i < n; i++) {   /* n is small (the bench's 7 runs) */
        uint64_t x = v[i];
        uint32_t j = i;
        for (; j > 0 && v[j - 1] > x; j--)
            v[j] = v[j - 1];
        v[j] = x;
    }
    return v[n / 2];
}

uint32_t rbp_mbps(uint64_t bytes, uint64_t us) {
    return us ? (uint32_t) (bytes / us) : 0;
}
