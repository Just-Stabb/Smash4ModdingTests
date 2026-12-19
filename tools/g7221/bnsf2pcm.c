/* bnsf2pcm: a Namco BNSF file (codec IS14, G.722.1 Annex C / Siren14, unencrypted) to raw 16-bit PCM.
 *
 *   bnsf2pcm IN.bnsf OUT.s16    prints "rate channels samples" on stdout
 *
 * The header as vgmstream's meta/bnsf.c reads it (big-endian): "BNSF", u32 size - 8, "IS14", then chunks
 * (fourcc, u32 size): sfmt (u16 flags, u16 channels, s32 rate, s32 samples, s32 loop adjust, u16 block size,
 * u16 block samples), loop, sdat (the frames: block size bytes per frame, channels interleaved by block / channels).
 * Frames decode with vgmstream's g7221_lib.c (see LICENSE, THIRD_PARTY_NOTICES.txt). Output: little-endian s16,
 * channels interleaved, cut to the header's sample count. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "g7221_lib.h"

static unsigned be32(const unsigned char* p) { return (unsigned)p[0] << 24 | p[1] << 16 | p[2] << 8 | p[3]; }
static unsigned be16(const unsigned char* p) { return p[0] << 8 | p[1]; }

int main(int argc, char** argv) {
    if (argc != 3) { fprintf(stderr, "usage: bnsf2pcm IN.bnsf OUT.s16\n"); return 2; }
    FILE* f = fopen(argv[1], "rb");
    if (!f) { perror(argv[1]); return 1; }
    fseek(f, 0, SEEK_END); long n = ftell(f); fseek(f, 0, SEEK_SET);
    unsigned char* d = malloc(n);
    if (!d || fread(d, 1, n, f) != (size_t)n) { fprintf(stderr, "read error\n"); return 1; }
    fclose(f);
    if (n < 12 || memcmp(d, "BNSF", 4) || memcmp(d + 8, "IS14", 4)) { fprintf(stderr, "not a BNSF IS14 file\n"); return 1; }
    unsigned flags = 0, ch = 0, block = 0, bsamp = 0; int rate = 0, samples = 0; long sdat = 0, sdat_size = 0;
    for (long o = 12; o + 8 <= n;) {
        unsigned sz = be32(d + o + 4);
        if (!memcmp(d + o, "sfmt", 4) && o + 8 + 0x14 <= n) {
            flags = be16(d + o + 8); ch = be16(d + o + 10); rate = (int)be32(d + o + 12); samples = (int)be32(d + o + 16);
            block = be16(d + o + 24); bsamp = be16(d + o + 26);
        } else if (!memcmp(d + o, "sdat", 4)) {
            sdat = o + 8; sdat_size = sz;
        }
        o += 8 + sz;
    }
    if (flags) { fprintf(stderr, "encrypted BNSF (flags %u): not supported\n", flags); return 1; }
    if (!sdat || !ch || ch > 8 || !block || block % ch || bsamp != 640 || sdat + sdat_size > n) {
        fprintf(stderr, "bad header (ch %u block %u block samples %u)\n", ch, block, bsamp); return 1;
    }
    unsigned fsize = block / ch;
    g7221_handle* h[8];
    for (unsigned c = 0; c < ch; c++) if (!(h[c] = g7221_init(fsize))) { fprintf(stderr, "frame size %u\n", fsize); return 1; }
    long frames = sdat_size / block;
    short* out = calloc((size_t)frames * 640 * ch, sizeof(short));
    int16_t buf[640];
    unsigned char fr[0x78];
    for (long k = 0; k < frames; k++)
        for (unsigned c = 0; c < ch; c++) {
            memcpy(fr, d + sdat + k * block + c * fsize, fsize);
            if (g7221_decode_frame(h[c], fr, buf) < 0) memset(buf, 0, sizeof(buf));
            for (int i = 0; i < 640; i++) out[(k * 640 + i) * ch + c] = buf[i];
        }
    long total = frames * 640;
    if (samples > 0 && samples < total) total = samples;
    FILE* o = fopen(argv[2], "wb");
    if (!o) { perror(argv[2]); return 1; }
    for (long i = 0; i < total * (long)ch; i++) { unsigned short v = (unsigned short)out[i]; fputc(v & 0xFF, o); fputc(v >> 8, o); }
    fclose(o);
    printf("%d %u %ld\n", rate, ch, total);
    return 0;
}
