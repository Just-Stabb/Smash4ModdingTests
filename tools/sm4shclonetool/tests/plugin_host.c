/*
 * The Aroma plugin's patch code (aroma/src/patch_core.c) on a PC, for patchset_test.py: the game's memory is the
 * word list MEMDUMP gives (big-endian address / word pairs; any other address is unmapped), the cave buffer is at
 * CAVE_ADDR (512 KB + 64 KB, the plugin's default CAVE_KB: its .bss reserve).
 * (2.3) Aroma's FunctionPatcher is a mock that does what the module does for the plugin's patches
 * (FunctionPatcherModule PatchedFunctionData.cpp generateReplacementJump, FP_TARGET_PROCESS_ALL): it reads the hook's
 * original word, puts its jump data in the next 0x40 bytes of a jump heap at 0x00B00000 (lis r11 / ori r11 /
 * mtctr r11 / bctr for a replacement past 0x01FFFFFC) and writes `ba` to it at the hook (patchset.FunctionPatcherMock
 * is the same in Python); removing a patch writes the original back. REFUSE_AT (optional): the index of the hook the
 * mock refuses (-1: none).
 *
 *   [S4CT_HOST_AGAIN=keep|restore] plugin_host PATCH MEMDUMP CAVE_ADDR TITLE_ID UPDATE_VERSION OUT_CAVE [REFUSE_AT] > report
 *
 * report: "rc N", "msg ...", "base 0x...", "size N", "total N", then "w ADDR WORD" per game word the plugin writes (in
 * order), "p ADDR REPLACEMENT JUMP WORD" per hook added, "j ADDR WORD" per jump data word of the hooks still in place,
 * "changed N" (the game's words not as MEMDUMP gave them at the end); OUT_CAVE gets the cave's bytes and its stubs
 * (total bytes from base).
 * (2.4) A page (4 KB) is mapped when MEMDUMP has a word in it, or S4CT_HOST_BLOCKS (a file of {u32 address, u32
 * length, bytes} blocks: a whole memory image, as the console's loader leaves the game) covers it; MEMDUMP's words
 * win over the blocks'. The report adds "found", "dc", "dd", "code_at", "data_at", "keys", "matches", "lmsg" (the
 * search: s4ct_locate) and "nrel" (s4ct_result.nrel, 24 numbers), "moved".
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../aroma/src/patch_core.h"

#define FP_HEAP 0x00B00000u
#define FP_SLOT 0x40u
#define MAX_PATCHES 4096

typedef struct {
    uint32_t addr, repl, jump, orig, word;
} patch_t;

typedef struct {
    uint32_t addr, len;
    uint8_t *data;
} block_t;

typedef struct {
    uint32_t *addr, *word, *orig;
    size_t n;
    block_t blocks[64];
    uint32_t nblocks;
    uint32_t cave_lo, cave_hi;
    patch_t patches[MAX_PATCHES];
    uint32_t npatches, slots;
    uint32_t jump[MAX_PATCHES][4];
    int refuse_at;
} mem_t;

static uint8_t *slurp(const char *path, uint32_t *n) {
    FILE *f = fopen(path, "rb");
    if (!f)
        return NULL;
    fseek(f, 0, SEEK_END);
    long len = ftell(f);
    fseek(f, 0, SEEK_SET);
    uint8_t *b = malloc(len > 0 ? (size_t) len : 1);
    if (fread(b, 1, (size_t) len, f) != (size_t) len)
        len = 0;
    fclose(f);
    *n = (uint32_t) len;
    return b;
}

static uint32_t be(const uint8_t *p) {
    return ((uint32_t) p[0] << 24) | ((uint32_t) p[1] << 16) | ((uint32_t) p[2] << 8) | p[3];
}

static long find(mem_t *m, uint32_t a) {
    size_t lo = 0, hi = m->n;
    while (lo < hi) {
        size_t mid = (lo + hi) / 2;
        if (m->addr[mid] < a)
            lo = mid + 1;
        else
            hi = mid;
    }
    return lo < m->n && m->addr[lo] == a ? (long) lo : -1;
}

static block_t *in_block(mem_t *m, uint32_t a) {
    for (uint32_t i = 0; i < m->nblocks; i++)
        if (a >= m->blocks[i].addr && a - m->blocks[i].addr < m->blocks[i].len)
            return &m->blocks[i];
    return NULL;
}

static uint32_t rd(void *ctx, uint32_t a) {
    mem_t *m = ctx;
    long i = find(m, a);
    if (i >= 0)
        return m->word[i];
    block_t *b = in_block(m, a);
    if (b && a - b->addr + 4 <= b->len)
        return be(b->data + (a - b->addr));
    return 0xDEADBEEF;
}

/* a 4 KB page with a word of MEMDUMP or of a block in it */
static int mapped(void *ctx, uint32_t a) {
    mem_t *m = ctx;
    if (a >= m->cave_lo && a < m->cave_hi)
        return 1;
    uint32_t pg = a & ~0xFFFu;
    size_t lo = 0, hi = m->n;
    while (lo < hi) {
        size_t mid = (lo + hi) / 2;
        if (m->addr[mid] < pg)
            lo = mid + 1;
        else
            hi = mid;
    }
    if (lo < m->n && m->addr[lo] - pg < 0x1000u)
        return 1;
    for (uint32_t i = 0; i < m->nblocks; i++)
        if (pg + 0x1000u > m->blocks[i].addr && pg < m->blocks[i].addr + m->blocks[i].len)
            return 1;
    return 0;
}

static void wr(void *ctx, uint32_t a, uint32_t w) {
    mem_t *m = ctx;
    long i = find(m, a);
    if (i >= 0)
        m->word[i] = w;
    printf("w 0x%08X 0x%08X\n", a, w);
}

/* the mock FunctionPatcher: FPAddFunctionPatch (REPLACE_BY_LIB_OR_ADDRESS, LIBRARY_OTHER, FP_TARGET_PROCESS_ALL) */
static int fp_hook(void *ctx, uint32_t a, uint32_t repl) {
    mem_t *m = ctx;
    long i = find(m, a);
    if (i < 0 || m->npatches >= MAX_PATCHES || (int) m->npatches == m->refuse_at)
        return 0;
    patch_t *p = &m->patches[m->npatches];
    p->addr = a;
    p->repl = repl;
    p->orig = m->word[i];
    p->jump = 0;
    if (repl > 0x01FFFFFCu) {
        uint32_t *j = m->jump[m->npatches];
        p->jump = FP_HEAP + FP_SLOT * m->slots++;
        j[0] = 0x3D600000u | (repl >> 16);       /* lis r11, repl@h */
        j[1] = 0x616B0000u | (repl & 0xFFFFu);   /* ori r11, r11, repl@l */
        j[2] = 0x7D6903A6u;                      /* mtctr r11 */
        j[3] = 0x4E800420u;                      /* bctr */
        p->word = 0x48000002u | p->jump;         /* ba jump */
    } else {
        p->word = 0x48000002u | (repl & 0x01FFFFFCu);
    }
    m->word[i] = p->word;
    m->npatches++;
    return 1;
}

/* FPRemoveFunctionPatch of every patch, newest first: the originals back */
static void fp_unhook_all(void *ctx) {
    mem_t *m = ctx;
    while (m->npatches) {
        patch_t *p = &m->patches[--m->npatches];
        long i = find(m, p->addr);
        if (i >= 0 && m->word[i] == p->word)
            m->word[i] = p->orig;
    }
    m->slots = 0;
}

int main(int argc, char **argv) {
    if (argc != 7 && argc != 8) {
        fprintf(stderr, "usage: plugin_host PATCH MEMDUMP CAVE_ADDR TITLE_ID UPDATE_VERSION OUT_CAVE [REFUSE_AT]\n");
        return 2;
    }
    uint32_t n, dn;
    uint8_t *patch = slurp(argv[1], &n), *dump = slurp(argv[2], &dn);
    if (!patch || !dump)
        return 2;
    static mem_t m;
    m.n = dn / 8;
    m.addr = malloc(4 * (m.n + 1));
    m.word = malloc(4 * (m.n + 1));
    m.orig = malloc(4 * (m.n + 1));
    for (size_t i = 0; i < m.n; i++) {
        m.addr[i] = be(dump + 8 * i);
        m.word[i] = m.orig[i] = be(dump + 8 * i + 4);
    }
    m.refuse_at = argc == 8 ? atoi(argv[7]) : -1;
    const char *bpath = getenv("S4CT_HOST_BLOCKS");
    if (bpath) {
        uint32_t bn;
        uint8_t *bb = slurp(bpath, &bn);
        for (uint32_t o = 0; bb && o + 8 <= bn && m.nblocks < 64;) {
            block_t *b = &m.blocks[m.nblocks++];
            b->addr = be(bb + o);
            b->len = be(bb + o + 4);
            b->data = bb + o + 8;
            o += 8 + b->len;
        }
    }
    uint32_t cave_addr = (uint32_t) strtoul(argv[3], NULL, 0);
    uint64_t tid = strtoull(argv[4], NULL, 0);
    int ver = atoi(argv[5]);
    uint32_t room = 512u * 1024 + 0x10000;
    uint8_t *cave = malloc(room);
    memset(cave, 0xA5, room);
    m.cave_lo = cave_addr;
    m.cave_hi = cave_addr + room;
    s4ct_env env = {rd, mapped, wr, NULL, fp_hook, fp_unhook_all, &m};
    s4ct_result res;
    s4ct_layout lay;
    s4ct_locate(patch, n, &env, &lay);
    printf("found %d\ndc 0x%08X\ndd 0x%08X\ncode_at 0x%08X\ndata_at 0x%08X\nkeys %u\nmatches %u\nlmsg %s\n",
           lay.found, lay.dc, lay.dd, lay.code_at, lay.data_at, lay.keys, lay.matches, lay.msg);
    int rc = s4ct_apply(patch, n, tid, ver, cave, room, cave_addr, &env, lay.found ? &lay : NULL, &res);
    printf("rc %d\nmsg %s\nbase 0x%08X\nsize %u\ntotal %u\nmoved %u\nnrel", rc, res.msg, res.base, res.cave_size,
           res.total, res.moved);
    for (int i = 0; i < 3; i++)
        for (int k = 0; k < 8; k++)
            printf(" %u", res.nrel[i][k]);
    printf("\n");
    printf("badkind %u %u %u %u\nnsample %u\n", res.bad_kind[0], res.bad_kind[1], res.bad_kind[2], res.bad_kind[3],
           res.nsample);
    for (uint32_t i = 0; i < m.npatches; i++) {
        patch_t *p = &m.patches[i];
        printf("p 0x%08X 0x%08X 0x%08X 0x%08X\n", p->addr, p->repl, p->jump, p->word);
        for (int k = 0; p->jump && k < 4; k++)
            printf("j 0x%08X 0x%08X\n", p->jump + 4u * k, m.jump[i][k]);
    }
    size_t changed = 0;
    for (size_t i = 0; i < m.n; i++)
        changed += m.word[i] != m.orig[i];
    printf("changed %zu\n", changed);
    /* (2.3.3) S4CT_HOST_AGAIN=keep|restore: the game ends (the hooks taken off, and with "restore" the plugin's
     * s4ct_restore) and starts again with its code still loaded: the second apply's result */
    const char *again = getenv("S4CT_HOST_AGAIN");
    if (rc == S4CT_OK && again) {
        fp_unhook_all(&m);
        uint32_t back = 0;
        if (!strcmp(again, "restore"))
            back = s4ct_restore(res.restore, res.nrestore, &env);
        size_t left = 0;
        for (size_t i = 0; i < m.n; i++)
            left += m.word[i] != m.orig[i];
        free(res.restore);
        s4ct_result r2;
        int rc2 = s4ct_apply(patch, n, tid, ver, cave, room, cave_addr, &env, NULL, &r2);
        size_t changed2 = 0;
        for (size_t i = 0; i < m.n; i++)
            changed2 += m.word[i] != m.orig[i];
        printf("restored %u\nleft %zu\nrc2 %d\nmsg2 %s\nagain2 %u\nhooks2 %u\nchanged2 %zu\n", back, left, rc2, r2.msg,
               r2.again, m.npatches, changed2);
        free(r2.restore);
    }
    FILE *o = fopen(argv[6], "wb");
    if (o) {
        if (rc == S4CT_OK)
            fwrite(cave + (res.base - cave_addr), 1, res.total, o);
        fclose(o);
    }
    return 0;
}
