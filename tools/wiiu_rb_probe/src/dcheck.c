/* dcheck.h */
#include "dcheck.h"

#include <stdio.h>
#include <string.h>

uint32_t rbp_swap16x2(uint32_t w) {
    return ((w & 0x00FF00FFu) << 8) | ((w >> 8) & 0x00FF00FFu);
}

uint32_t rbp_swap32(uint32_t w) {
    return (w >> 24) | ((w >> 8) & 0x0000FF00u) | ((w << 8) & 0x00FF0000u) | (w << 24);
}

void rbp_dcheck_copy(const uint32_t *dst, const uint32_t *src, uint32_t words, rbp_dcheck *c) {
    memset(c, 0, sizeof(*c));
    c->words = words;
    for (uint32_t i = 0; i < words; i++) {
        const uint32_t d = dst[i], s = src[i];
        c->eq += d == s;
        c->poison += d == RBP_POISON;
        c->zero += d == 0;
        c->sw16 += d == rbp_swap16x2(s);
        c->sw32 += d == rbp_swap32(s);
        c->sw64 += (i ^ 1u) < words && d == rbp_swap32(src[i ^ 1u]);
    }
}

void rbp_dcheck_fill(const uint32_t *dst, uint32_t value, uint32_t words, rbp_dcheck *c) {
    memset(c, 0, sizeof(*c));
    c->words = words;
    const uint32_t v16 = rbp_swap16x2(value), v32 = rbp_swap32(value);
    for (uint32_t i = 0; i < words; i++) {
        const uint32_t d = dst[i];
        c->eq += d == value;
        c->poison += d == RBP_POISON;
        c->zero += d == 0;
        c->sw16 += d == v16;
        c->sw32 += d == v32;
    }
}

int rbp_dcheck_verdict(const rbp_dcheck *c, int exact, int fill, char *out, size_t outsz) {
    const uint32_t n = c->words, tol = exact ? 0 : n / 100;
    const char *what = fill ? "the value" : "the source";
    if (n && c->eq + tol >= n) {
        if (c->eq == n)
            snprintf(out, outsz, "OK");
        else
            snprintf(out, outsz, "OK (%u of %u words differ: the game's writes meanwhile)", (unsigned) (n - c->eq), (unsigned) n);
        return 1;
    }
    if (!n)
        snprintf(out, outsz, "WRONG: nothing checked");
    else if (c->poison == n)
        snprintf(out, outsz, "WRONG: not written (the poison in every word)");
    else if (c->zero == n)
        snprintf(out, outsz, "WRONG: zeros in every word");
    else if (c->sw32 + tol >= n)
        snprintf(out, outsz, "WRONG: %s byte-swapped (32-bit)", what);
    else if (c->sw16 + tol >= n)
        snprintf(out, outsz, "WRONG: %s byte-swapped in 16-bit halves", what);
    else if (!fill && c->sw64 + tol >= n)
        snprintf(out, outsz, "WRONG: %s byte-swapped (64-bit)", what);
    else if (c->poison && c->eq + c->poison + tol >= n)
        snprintf(out, outsz, "WRONG: partly written (%u of %u words right, %u still the poison)", (unsigned) c->eq, (unsigned) n,
                 (unsigned) c->poison);
    else
        snprintf(out, outsz, "WRONG: other data (%u of %u words right, %u the poison, %u zero)", (unsigned) c->eq, (unsigned) n,
                 (unsigned) c->poison, (unsigned) c->zero);
    return 0;
}

int rbp_dfind(const uint32_t *dst, const uint32_t *src, uint32_t words, uint32_t *dstAt, uint32_t *srcAt, int *swapped) {
    uint32_t d0 = 0;
    while (d0 + 4 <= words && (dst[d0] == RBP_POISON || dst[d0] == 0))
        d0++;
    if (d0 + 4 > words)
        return 0;
    for (int sw = 0; sw < 2; sw++) {
        uint32_t nd[4];
        for (int k = 0; k < 4; k++)
            nd[k] = sw ? rbp_swap32(dst[d0 + k]) : dst[d0 + k];
        for (uint32_t i = 0; i + 4 <= words; i++) {
            if (src[i] == nd[0] && src[i + 1] == nd[1] && src[i + 2] == nd[2] && src[i + 3] == nd[3]) {
                *dstAt = d0;
                *srcAt = i;
                *swapped = sw;
                return 1;
            }
        }
    }
    return 0;
}
