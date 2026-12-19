/* The copy and memory measurements (docs/rollback-console.md, "P0"): what a snapshot's save and restore would cost on
 * this console. Runs once, on a thread of its own, on each core in turn, while the game sits in its menus. The same thread
 * first calibrates the core-time counters (coretime.h), with or without the copy tests. */
#ifndef RBP_BENCH_H
#define RBP_BENCH_H

#include <stdint.h>

typedef struct {
    uint32_t game_src;      /* a range of the game's own MEM2 to read from (its .data / .bss), 0: none */
    uint32_t game_src_size;
    int bench;              /* 1: the copy tests (else only the core-time calibration) */
    int dma_only;           /* 1 (rb_probe.ini bench=dma, v0.3): the DMA engine's tests only, no CPU copy, no locked cache */
    int dmae;               /* 1: the DMA engine's tests too (rb_probe.ini dmae=1, the default since v0.2; v0.3: dmae_suite) */
    int lc;                 /* 1: the locked cache's DMA (rb_probe.ini lc=1, the default) */
    int delay_s;            /* seconds to wait first (the game in its menus) */
    int (*calm)(void);      /* 1 while the game sits in a menu with no load (main.c): the tests run only then */
} rbp_bench_cfg;

void rbp_bench_start(const rbp_bench_cfg *cfg);
void rbp_bench_stop(void);
void rbp_memory_report(const char *when);

#endif
