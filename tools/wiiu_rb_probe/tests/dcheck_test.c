/* src/dcheck.c on a PC: the verdicts of the DMA engine's tests (v0.3) on made-up destinations. */
#include "../src/dcheck.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define W 4096u
static uint32_t src[W], dst[W];
static int fails = 0;

static void pattern(uint32_t *w, uint32_t n) {
    uint32_t x = 0x12345678u;   /* bench.c's fill_pattern */
    for (uint32_t i = 0; i < n; i++) {
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        w[i] = x;
    }
}

static void expect(const char *name, int got_ok, const char *got, int ok, const char *want) {
    if (got_ok != ok || strncmp(got, want, strlen(want)) != 0) {
        printf("FAIL %s: %d \"%s\", wanted %d \"%s...\"\n", name, got_ok, got, ok, want);
        fails++;
    }
}

static void copy_case(const char *name, int exact, int ok, const char *want) {
    rbp_dcheck c;
    char v[200];
    rbp_dcheck_copy(dst, src, W, &c);
    expect(name, rbp_dcheck_verdict(&c, exact, 0, v, sizeof(v)), v, ok, want);
}

int main(void) {
    pattern(src, W);
    if (rbp_swap32(0x11223344u) != 0x44332211u || rbp_swap16x2(0x11223344u) != 0x22114433u) {
        printf("FAIL swaps\n");
        fails++;
    }
    memcpy(dst, src, sizeof(dst));
    copy_case("exact", 1, 1, "OK");
    for (uint32_t i = 0; i < W; i++)
        dst[i] = RBP_POISON;
    copy_case("poison", 1, 0, "WRONG: not written (the poison in every word)");
    memset(dst, 0, sizeof(dst));
    copy_case("zeros", 1, 0, "WRONG: zeros in every word");
    for (uint32_t i = 0; i < W; i++)
        dst[i] = rbp_swap32(src[i]);
    copy_case("swap32", 1, 0, "WRONG: the source byte-swapped (32-bit)");
    for (uint32_t i = 0; i < W; i++)
        dst[i] = rbp_swap16x2(src[i]);
    copy_case("swap16", 1, 0, "WRONG: the source byte-swapped in 16-bit halves");
    for (uint32_t i = 0; i < W; i++)
        dst[i] = rbp_swap32(src[i ^ 1u]);
    copy_case("swap64", 1, 0, "WRONG: the source byte-swapped (64-bit)");
    for (uint32_t i = 0; i < W; i++)
        dst[i] = i < W / 2 ? src[i] : RBP_POISON;
    copy_case("half", 1, 0, "WRONG: partly written (2048 of 4096 words right, 2048 still the poison)");
    /* the game's data as a source: a few words it wrote meanwhile are fine, not more than 1 % */
    memcpy(dst, src, sizeof(dst));
    for (uint32_t i = 0; i < 20; i++)
        dst[i * 100] ^= 1;
    copy_case("game, 20 words", 0, 1, "OK (20 of 4096 words differ: the game's writes meanwhile)");
    copy_case("exact, 20 words", 1, 0, "WRONG: other data (4076 of 4096 words right");
    for (uint32_t i = 0; i < W; i += 2)
        dst[i] ^= 1;
    copy_case("game, half", 0, 0, "WRONG: other data");
    /* run 2's game copies: 1 word of a 4 MiB copy matched (the poison is never the source) */
    for (uint32_t i = 0; i < W; i++)
        dst[i] = RBP_POISON;
    dst[7] = src[7];
    copy_case("game, all but 1 the poison", 0, 0, "WRONG: partly written (1 of 4096 words right, 4095 still the poison)");
    /* fills */
    {
        rbp_dcheck c;
        char v[200];
        for (uint32_t i = 0; i < W; i++)
            dst[i] = 0xA1B2C3D4u;
        rbp_dcheck_fill(dst, 0xA1B2C3D4u, W, &c);
        expect("fill", rbp_dcheck_verdict(&c, 1, 1, v, sizeof(v)), v, 1, "OK");
        for (uint32_t i = 0; i < W; i++)
            dst[i] = 0xD4C3B2A1u;
        rbp_dcheck_fill(dst, 0xA1B2C3D4u, W, &c);
        expect("fill swapped", rbp_dcheck_verdict(&c, 1, 1, v, sizeof(v)), v, 0, "WRONG: the value byte-swapped (32-bit)");
        for (uint32_t i = 0; i < W; i++)
            dst[i] = RBP_POISON;
        rbp_dcheck_fill(dst, 0xA1B2C3D4u, W, &c);
        expect("fill poison", rbp_dcheck_verdict(&c, 1, 1, v, sizeof(v)), v, 0, "WRONG: not written");
    }
    /* where a shifted copy came from */
    {
        for (uint32_t i = 0; i < W; i++)
            dst[i] = i < 8 ? RBP_POISON : src[(i + 40) % W];
        uint32_t da = 0, sa = 0;
        int sw = -1;
        if (!rbp_dfind(dst, src, W, &da, &sa, &sw) || da != 8 || sa != 48 || sw != 0) {
            printf("FAIL dfind shifted: %u %u %d\n", (unsigned) da, (unsigned) sa, sw);
            fails++;
        }
        for (uint32_t i = 0; i < W; i++)
            dst[i] = rbp_swap32(src[(i + 3) % W]);
        if (!rbp_dfind(dst, src, W, &da, &sa, &sw) || da != 0 || sa != 3 || sw != 1) {
            printf("FAIL dfind swapped: %u %u %d\n", (unsigned) da, (unsigned) sa, sw);
            fails++;
        }
        for (uint32_t i = 0; i < W; i++)
            dst[i] = RBP_POISON;
        if (rbp_dfind(dst, src, W, &da, &sa, &sw)) {
            printf("FAIL dfind on the poison\n");
            fails++;
        }
    }
    if (fails)
        return 1;
    printf("dcheck_test: all passed\n");
    return 0;
}
