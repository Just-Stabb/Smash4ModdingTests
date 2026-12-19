/*
 * The gameplay checksum (the G line) of the Cemu probe (cemu/README.md "Gameplay checksum (0004)", 0005's fields), in plain
 * C that gives the same hashes on any host: on a Wii U (big-endian) and on a PC (the tests). Ported from
 * cemu/patches/0105-smash4-probe-rollback.patch (Mix64, HashBytes, GReadObj, GHashObj, GFrame), which runs on a
 * little-endian x86 host: it loads guest bytes as little-endian 64-bit words and hashes host (little-endian) uint32
 * arrays. Here every load and store is byte-wise little-endian, so the result does not depend on the host.
 *
 * Left out (the console line is a subset; tools/rollback/compare_checksums.py compares the fields both logs have):
 *   - "ground" (the ground manager's pools: 0105's GPool);
 * Every other field of 0105 + 0005 is here: rng, speed, timer, f<i>, fighters, wp, c2, c3, it, fm, e<i>.
 */
#ifndef RBP_GHASH_H
#define RBP_GHASH_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* guest memory, as the game sees it (big-endian words) */
typedef struct {
    /* 1 when [a, a + n) is readable game memory (MEM2) and a is 4-aligned (0105's GOk) */
    int (*ok)(void *ctx, uint32_t a, uint32_t n);
    /* the bytes at a (only called after ok(a, n)) */
    const uint8_t *(*bytes)(void *ctx, uint32_t a);
    void *ctx;
    /* the game's globals, already moved to where this run's loader put the data (the link address + the data's move) */
    uint32_t rng_base;      /* 0x105759C0: 4 x xorshift128 */
    uint32_t obj_holder;    /* 0x1035184C */
    uint32_t fighter_mgr;   /* 0x102F7024 */
    uint32_t battle;        /* 0x10470D00 */
    uint32_t match_clock;   /* 0x104881F0 */
} rbp_mem;

uint64_t rbp_mix64(uint64_t h);
uint64_t rbp_hash_bytes(const uint8_t *p, size_t n, uint64_t seed);

typedef struct {
    uint32_t battle_frames;  /* the battle singleton +0x14 */
    uint32_t speed_bits;     /* +0x1C (float bits) */
    uint32_t timer;          /* the match clock */
    uint32_t fighters;       /* live fighters */
    uint32_t objects;        /* live objects of the other categories */
} rbp_gworld;

/* Writes " name=hash ..." (0105's field order) into fields (at most cap bytes, NUL-terminated) and returns the total. */
uint64_t rbp_gline(const rbp_mem *m, char *fields, size_t cap, rbp_gworld *world);

/* The live fighters only (rbp_gline's world.fighters), for a pass outside a battle: a few reads, no hashing. */
uint32_t rbp_live_fighters(const rbp_mem *m);

/* Value lines (0105's V line for the fighters): "f<i> kind=.. st=.. ..." for each live fighter, into out. */
size_t rbp_vfighters(const rbp_mem *m, char *out, size_t cap);

/* the guest word at a, or 0 when it isn't readable (0105's GU32) */
uint32_t rbp_gu32(const rbp_mem *m, uint32_t a);

#ifdef __cplusplus
}
#endif

#endif
