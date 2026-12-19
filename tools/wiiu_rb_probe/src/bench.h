/* The copy and memory measurements (docs/rollback-console.md, "P0"): what a snapshot's save and restore would cost on
 * this console. Runs once, on a thread of its own, on each core in turn, while the game sits in its menus. */
#ifndef RBP_BENCH_H
#define RBP_BENCH_H

#include <stdint.h>

typedef struct {
    uint32_t game_src;      /* a range of the game's own MEM2 to read from (its .data / .bss), 0: none */
    uint32_t game_src_size;
    int dmae;               /* 1: the DMA engine's copies too (off by default: rb_probe.ini dmae=1) */
    int game_src_dmae;      /* (set by the bench) */
    int delay_s;            /* seconds to wait first (the game in its menus) */
} rbp_bench_cfg;

void rbp_bench_start(const rbp_bench_cfg *cfg);
void rbp_bench_stop(void);
void rbp_memory_report(const char *when);

#endif
