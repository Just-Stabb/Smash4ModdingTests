/* What a DMA left in its destination (v0.3): the words that are right, still the poison, zero, or the source byte-swapped
 * (16-bit halves, 32-bit words, 64-bit doublewords), and a verdict. Host-independent (tests/dcheck_test.c runs it on a PC):
 * it works on word values, so the byte order of the machine doesn't matter. */
#ifndef RBP_DCHECK_H
#define RBP_DCHECK_H

#include <stddef.h>
#include <stdint.h>

#define RBP_POISON 0xC3C3C3C3u   /* what a destination holds before a DMA (memset 0xC3) */

typedef struct {
    uint32_t words;   /* checked */
    uint32_t eq;      /* the same as the source's word (a fill: the value) */
    uint32_t poison;  /* still RBP_POISON */
    uint32_t zero;
    uint32_t sw16;    /* the source's word with each 16-bit half byte-swapped */
    uint32_t sw32;    /* the source's word byte-swapped */
    uint32_t sw64;    /* the other word of the source's doubleword, byte-swapped (a 64-bit swap); a fill: 0 */
} rbp_dcheck;

uint32_t rbp_swap16x2(uint32_t w);
uint32_t rbp_swap32(uint32_t w);

/* a copy: dst against src, words words */
void rbp_dcheck_copy(const uint32_t *dst, const uint32_t *src, uint32_t words, rbp_dcheck *c);
/* a fill: dst against the value */
void rbp_dcheck_fill(const uint32_t *dst, uint32_t value, uint32_t words, rbp_dcheck *c);

/* 1: right (exact: every word; else, a source the game writes meanwhile, all but 1 % of the words), 0: wrong. out gets the
 * verdict's text: "OK", "OK (N of M words differ: the game's writes meanwhile)", or "WRONG: ..." (not written, zeros, a
 * byte-swapped copy, partly written, other data). */
int rbp_dcheck_verdict(const rbp_dcheck *c, int exact, int fill, char *out, size_t outsz);

/* where 4 words of dst (from its first word that is neither the poison nor zero) are found in src, as they are or
 * byte-swapped: 1 and *dstAt / *srcAt (word indices) / *swapped set, 0: nowhere (or dst has no such word) */
int rbp_dfind(const uint32_t *dst, const uint32_t *src, uint32_t words, uint32_t *dstAt, uint32_t *srcAt, int *swapped);

#endif
