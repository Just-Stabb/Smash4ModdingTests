/*
 * Sm4shCloneTool patch files: parse, check and apply. See patch_core.h and ../README.md (the file format).
 * MIT License, the Sm4shCloneTool authors.
 */
#include "patch_core.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint32_t be32(const uint8_t *p) {
    return ((uint32_t) p[0] << 24) | ((uint32_t) p[1] << 16) | ((uint32_t) p[2] << 8) | p[3];
}

static void put32(uint8_t *p, uint32_t v) {
    p[0] = (uint8_t) (v >> 24);
    p[1] = (uint8_t) (v >> 16);
    p[2] = (uint8_t) (v >> 8);
    p[3] = (uint8_t) v;
}

static uint64_t be64(const uint8_t *p) {
    return ((uint64_t) be32(p) << 32) | be32(p + 4);
}

uint32_t s4ct_crc32(const uint8_t *p, uint32_t n) {
    uint32_t c = 0xFFFFFFFFu;
    for (uint32_t i = 0; i < n; i++) {
        c ^= p[i];
        for (int k = 0; k < 8; k++)
            c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1u)));
    }
    return ~c;
}

static int32_t branch_offset(uint32_t w) {
    int32_t off = (int32_t) (w & 0x03FFFFFCu);
    if (off & 0x02000000)
        off -= 0x04000000;
    return off;
}

int s4ct_site_word(uint32_t w, uint32_t kind, uint32_t delta, uint32_t addr, uint32_t *out) {
    switch (kind) {
        case S4CT_K_ABS:
            *out = w;
            return 1;
        case S4CT_K_HA16: /* the high half of a cave address: += delta >> 16 (delta is a multiple of 0x10000) */
            *out = (w & 0xFFFF0000u) | ((w + (delta >> 16)) & 0xFFFFu);
            return 1;
        case S4CT_K_ADDR32:
            *out = w + delta;
            return 1;
        case S4CT_K_REL24: { /* a branch re-aimed by delta, relative (2.3: the hooks go through FunctionPatcher) */
            uint32_t target = ((w & 2u) ? 0u : addr) + (uint32_t) branch_offset(w) + delta;
            int64_t rel = (int64_t) (int32_t) (target - addr);
            if (rel < -0x02000000 || rel >= 0x02000000)
                return 0;
            *out = (w & 0xFC000001u) | ((uint32_t) rel & 0x03FFFFFCu);
            return 1;
        }
    }
    return 0;
}

/* (2.4) the move of a relocation's group */
static uint32_t group_delta(uint32_t rel, uint32_t dc, uint32_t dd) {
    uint32_t g = rel >> 8;
    return g == S4CT_G_CODE ? dc : g == S4CT_G_DATA ? dd : 0u;
}

uint32_t s4ct_game_word(uint32_t w, uint32_t rel, uint32_t target, uint32_t dc, uint32_t dd) {
    uint32_t d = group_delta(rel, dc, dd);
    if (!rel || !d)
        return w;              /* the file's word is the relocation's value at the link address (the tool checks) */
    uint32_t t = target + d;
    switch (rel & 0xFFu) {
        case S4CT_R_ADDR32:
            return t;
        case S4CT_R_LO16:
            return (w & 0xFFFF0000u) | (t & 0xFFFFu);
        case S4CT_R_HI16:
            return (w & 0xFFFF0000u) | (t >> 16);
        case S4CT_R_HA16:
            return (w & 0xFFFF0000u) | (((t + 0x8000u) >> 16) & 0xFFFFu);
    }
    return w;
}

/* (2.4) a relocation's place in s4ct_result.nrel (-1: none / unknown) */
static int rel_index(uint32_t rel) {
    uint32_t t = rel & 0xFFu, g = rel >> 8;
    int k = t == S4CT_R_ADDR32 ? 0 : t == S4CT_R_LO16 ? 1 : t == S4CT_R_HI16 ? 2 : t == S4CT_R_HA16 ? 3 : -1;
    if (k < 0 || (g != S4CT_G_CODE && g != S4CT_G_DATA))
        return -1;
    return k + (g == S4CT_G_DATA ? 4 : 0);
}

static int fail(s4ct_result *res, int code, const char *msg) {
    snprintf(res->msg, sizeof(res->msg), "%s", msg);
    return code;
}

static uint32_t rel_b(uint32_t from, uint32_t to) {
    return 0x48000000u | ((to - from) & 0x03FFFFFCu);
}

/* the file's sections (format 3), every size checked against its length */
typedef struct {
    uint32_t format, version, link, align, cave_size, nsites, nrel, ntitles, nmeta;
    uint32_t ngrel, clo, chi, dlo, dhi, nsig, nprobe, ndsig;
    uint64_t titles, sites, rels, grels, sig, probes, dsig, blob;
} layout_t;

static int parse(const uint8_t *d, uint32_t n, layout_t *L, char *msg, size_t msgn, int *code) {
    if (n < S4CT_HEADER_SIZE + 4 || memcmp(d, "S4CTPTCH", 8) != 0) {
        snprintf(msg, msgn, "not a Sm4shCloneTool patch file");
        *code = S4CT_ERR_FILE;
        return 0;
    }
    if (s4ct_crc32(d, n - 4) != be32(d + n - 4)) {
        snprintf(msg, msgn, "the patch file is damaged (CRC)");
        *code = S4CT_ERR_FILE;
        return 0;
    }
    L->format = be32(d + 8);
    L->version = be32(d + 12);
    L->link = be32(d + 16);
    L->align = be32(d + 20);
    L->cave_size = be32(d + 24);
    L->nsites = be32(d + 28);
    L->nrel = be32(d + 32);
    L->ntitles = be32(d + 36);
    L->nmeta = be32(d + 40);
    if (L->format == 1 || L->format == 2) {   /* (2.4) link addresses only: it can't move with the game */
        snprintf(msg, msgn, "the patch file is from Sm4shCloneTool %s: rebuild it with Sm4shCloneTool 2.4 (or later)",
                 L->format == 2 ? "2.3" : "2.2 or older");
        *code = S4CT_ERR_FORMAT;
        return 0;
    }
    if (L->format != S4CT_FORMAT || L->align != S4CT_ALIGN) {
        snprintf(msg, msgn, "the patch file's format is not this plugin's: update the plugin");
        *code = S4CT_ERR_FORMAT;
        return 0;
    }
    L->ngrel = be32(d + 44);
    L->clo = be32(d + 48);
    L->chi = be32(d + 52);
    L->dlo = be32(d + 56);
    L->dhi = be32(d + 60);
    L->nsig = be32(d + 64);
    L->nprobe = be32(d + 68);
    L->ndsig = be32(d + 72);
    uint64_t o = S4CT_HEADER_SIZE;
    L->titles = o;
    o += 8ull * L->ntitles;
    o += (uint64_t) L->nmeta + ((4 - L->nmeta % 4) % 4);
    L->sites = o;
    L->rels = L->sites + 32ull * L->nsites;
    L->grels = L->rels + 4ull * L->nrel;
    L->sig = L->grels + 12ull * L->ngrel;
    L->probes = L->sig + 8ull * L->nsig;
    L->dsig = L->probes + 16ull * L->nprobe;
    L->blob = L->dsig + 8ull * L->ndsig;
    if (L->blob + L->cave_size + 4 != n || (L->cave_size & 3u) || !L->nsig || L->clo >= L->chi || L->dlo >= L->dhi) {
        snprintf(msg, msgn, "the patch file is truncated");
        *code = S4CT_ERR_FILE;
        return 0;
    }
    return 1;
}

static uint32_t delta_of(const layout_t *L, uint32_t a, uint32_t dc, uint32_t dd) {
    if (a >= L->clo && a < L->chi)
        return dc;
    if (a >= L->dlo && a < L->dhi)
        return dd;
    return 0;
}

/* a word of the game, if its page is mapped (the last page's answer kept) */
typedef struct {
    const s4ct_env *env;
    uint32_t page;
    int ok;
} pager_t;

static int page_read(pager_t *p, uint32_t a, uint32_t *w) {
    uint32_t pg = a & ~0xFFFu;
    if (pg != p->page) {
        p->page = pg;
        p->ok = p->env->mapped(p->env->ctx, pg);
    }
    if (!p->ok)
        return 0;
    *w = p->env->read(p->env->ctx, a);
    return 1;
}

static int locate_parsed(const uint8_t *d, const layout_t *L, const s4ct_env *env, s4ct_layout *lay) {
    memset(lay, 0, sizeof(*lay));
    lay->sig = L->nsig;
    lay->dsig_n = L->ndsig;
    const uint8_t *sig = d + L->sig;
    uint32_t a0 = be32(sig), w0 = be32(sig + 4);
    /* every dc (a multiple of 32: the text section's alignment) with the code group inside the code area */
    int64_t lo = (int64_t) S4CT_CODE_LO - L->clo, hi = (int64_t) S4CT_CODE_HI - L->chi;
    int64_t start = lo >= 0 ? (lo + 31) & ~31ll : -((-lo) & ~31ll);
    pager_t pg = {env, 1u, 0};
    uint32_t found = 0;
    for (int64_t dc = start; dc <= hi; dc += 32) {
        uint32_t w;
        uint32_t a = a0 + (uint32_t) dc;
        if (!page_read(&pg, a, &w) || w != w0)
            continue;
        lay->keys++;
        uint32_t i;
        for (i = 1; i < L->nsig; i++) {
            uint32_t ai = be32(sig + 8 * i) + (uint32_t) dc;
            if (!env->mapped(env->ctx, ai & ~0xFFFu) || env->read(env->ctx, ai) != be32(sig + 8 * i + 4))
                break;
        }
        if (i == L->nsig) {
            if (!lay->matches++)
                found = (uint32_t) dc;
        }
    }
    if (lay->matches != 1) {
        snprintf(lay->msg, sizeof(lay->msg), lay->matches ? "the game's code was found at %u places (0x%08X first): "
                 "can't tell which is the game's" : "the game's code was not found in 0x%08X-0x%08X (%u of its "
                 "signature's first word)", lay->matches ? lay->matches : S4CT_CODE_LO,
                 lay->matches ? L->clo + found : S4CT_CODE_HI, lay->keys);
        return 0;
    }
    lay->dc = found;
    lay->code_at = L->clo + found;
    /* the probes: the loader's own relocated lis / addi pairs, code then data */
    int have_dd = 0;
    for (uint32_t i = 0; i < L->nprobe; i++) {
        const uint8_t *p = d + L->probes + 16ull * i;
        uint32_t ha = be32(p) + found, lo16 = be32(p + 4) + found, g = be32(p + 8), t = be32(p + 12);
        if (!env->mapped(env->ctx, ha & ~0xFFFu) || !env->mapped(env->ctx, lo16 & ~0xFFFu)) {
            snprintf(lay->msg, sizeof(lay->msg), "the game's code at 0x%08X: its probe 0x%08X is not mapped",
                     lay->code_at, ha);
            return 0;
        }
        uint32_t wh = env->read(env->ctx, ha), wl = env->read(env->ctx, lo16);
        uint32_t v = ((wh & 0xFFFFu) << 16) + (uint32_t) (int32_t) (int16_t) (wl & 0xFFFFu);
        uint32_t move = v - t;
        if (g == S4CT_G_CODE) {
            lay->probes_code++;
            if (move != found) {
                lay->bad_probe = move;
                snprintf(lay->msg, sizeof(lay->msg), "the game's code is at 0x%08X but its relocated words say "
                         "0x%08X: nothing patched", lay->code_at, L->clo + move);
                return 0;
            }
        } else {
            lay->probes_data++;
            if (have_dd && move != lay->dd) {
                lay->bad_probe = move;
                snprintf(lay->msg, sizeof(lay->msg), "the game's relocated words don't agree on where its data is "
                         "(0x%08X, 0x%08X)", L->dlo + lay->dd, L->dlo + move);
                return 0;
            }
            lay->dd = move;
            have_dd = 1;
        }
    }
    if (!have_dd || !lay->probes_code) {
        snprintf(lay->msg, sizeof(lay->msg), "the patch file has no probes of the game's code and data");
        return 0;
    }
    lay->data_at = L->dlo + lay->dd;
    for (uint32_t i = 0; i < L->ndsig; i++) {
        const uint8_t *p = d + L->dsig + 8ull * i;
        uint32_t a = be32(p) + lay->dd;
        if (env->mapped(env->ctx, a & ~0xFFFu) && env->read(env->ctx, a) == be32(p + 4))
            lay->dsig++;
    }
    if (lay->dsig != L->ndsig) {
        snprintf(lay->msg, sizeof(lay->msg), "the game's data is not at 0x%08X (%u of %u of its words there)",
                 lay->data_at, lay->dsig, L->ndsig);
        return 0;
    }
    lay->found = 1;
    snprintf(lay->msg, sizeof(lay->msg), "the game's code at 0x%08X, its data at 0x%08X", lay->code_at, lay->data_at);
    return 1;
}

int s4ct_locate(const uint8_t *d, uint32_t n, const s4ct_env *env, s4ct_layout *lay) {
    layout_t L;
    int code;
    memset(lay, 0, sizeof(*lay));
    if (!parse(d, n, &L, lay->msg, sizeof(lay->msg), &code))
        return 0;
    return locate_parsed(d, &L, env, lay);
}

int s4ct_apply(const uint8_t *d, uint32_t n, uint64_t tid, int update_version, uint8_t *cave, uint32_t cave_room,
               uint32_t cave_addr, const s4ct_env *env, const s4ct_layout *lay_in, s4ct_result *res) {
    memset(res, 0, sizeof(*res));
    layout_t L;
    int code;
    if (!parse(d, n, &L, res->msg, sizeof(res->msg), &code))
        return code;
    res->version = L.version;
    if (!env->hook || !env->unhook_all)
        return fail(res, S4CT_ERR_HOOK, "Aroma's FunctionPatcher module is not there (update Aroma)");
    int listed = 0;
    for (uint32_t i = 0; i < L.ntitles; i++)
        listed |= be64(d + L.titles + 8ull * i) == tid;
    if (!listed)
        return fail(res, S4CT_ERR_TITLE, "the patch file is not for this game");
    /* (2.2.1) the update's title version is not checked: the same code ships under different numbers (a console's
     * update v304 runs Cemu's v288 cross_f.rpx). Every word the patch changes is compared with the original below, so
     * a different build is still refused, with the update's number in the message. */
    res->update_version = update_version;
    /* (2.4) where the game is */
    if (lay_in)
        res->layout = *lay_in;
    else
        locate_parsed(d, &L, env, &res->layout);
    if (!res->layout.found)
        return fail(res, S4CT_ERR_LOCATE, res->layout.msg);
    uint32_t dc = res->layout.dc, dd = res->layout.dd;
    /* (2.3) the hooks: a bl hook gets a stub past the cave (16-byte aligned), a b hook jumps to the cave itself */
    uint32_t nhooks = 0, nstubs = 0;
    for (uint32_t i = 0; i < L.nsites; i++) {
        const uint8_t *s = d + L.sites + 32ull * i;
        if (be32(s + 12) == S4CT_K_REL24) {
            nhooks++;
            nstubs += be32(s + 8) & 1u;
        }
    }
    uint32_t stub_off = (L.cave_size + 0xFu) & ~0xFu;
    uint64_t total = (uint64_t) stub_off + (uint64_t) S4CT_STUB * nstubs;
    /* the cave's place: = link (mod 0x10000) in the buffer; any address (2.3: the hooks reach it through
     * FunctionPatcher, the cave's own branches into the game are veneers, its addresses full 32-bit words) */
    uint32_t base = (cave_addr & ~0xFFFFu) | (L.link & 0xFFFFu);
    if (base < cave_addr)
        base += 0x10000u;
    res->cave_size = L.cave_size;
    res->base = base;
    res->total = (uint32_t) total;
    if ((uint64_t) base + total > (uint64_t) cave_addr + cave_room) {
        snprintf(res->msg, sizeof(res->msg), "the cave needs %u KB, the plugin has %u KB (rebuild it with a larger "
                 "CAVE_KB)", (uint32_t) ((total + 1023) >> 10), cave_room > 0x10000 ? (cave_room - 0x10000) >> 10 : 0);
        return S4CT_ERR_ROOM;
    }
    if (!env->mapped(env->ctx, base) || !env->mapped(env->ctx, (uint32_t) (base + (total >= 4 ? total - 4 : 0)))) {
        snprintf(res->msg, sizeof(res->msg), "the plugin's memory (0x%08X) is not mapped", base);
        return S4CT_ERR_ROOM;
    }
    uint32_t delta = base - L.link;
    /* every site where the game is: its address, its original (as the loader relocated it), its new word (the hooks:
     * their replacement), all computed before anything is written */
    uint32_t cnt = L.nsites ? L.nsites : 1u;
    uint32_t *words = (uint32_t *) malloc(4u * cnt), *at = (uint32_t *) malloc(4u * cnt);
    uint32_t *orig = (uint32_t *) malloc(4u * cnt);
    if (!words || !at || !orig) {
        free(words);
        free(at);
        free(orig);
        return fail(res, S4CT_ERR_MEMORY, "out of memory");
    }
#define S4CT_FREE() do { free(words); free(at); free(orig); } while (0)
    for (uint32_t i = 0, j = 0; i < L.nsites; i++) {
        const uint8_t *s = d + L.sites + 32ull * i;
        uint32_t addr = be32(s), w = be32(s + 8), kind = be32(s + 12);
        uint32_t orel = be32(s + 16), otgt = be32(s + 20), nrel = be32(s + 24), ntgt = be32(s + 28);
        at[i] = addr + delta_of(&L, addr, dc, dd);
        orig[i] = s4ct_game_word(be32(s + 4), orel, otgt, dc, dd);
        int k = rel_index(orel);
        if (orel && k >= 0) {
            res->nrel[0][k]++;
            res->moved += orig[i] != be32(s + 4);
        }
        if (kind != S4CT_K_REL24) {
            if (!s4ct_site_word(w, kind, delta, addr, &words[i])) {
                snprintf(res->msg, sizeof(res->msg), "the word at 0x%08X has an unknown kind", addr);
                S4CT_FREE();
                return S4CT_ERR_FILE;
            }
            uint32_t v = s4ct_game_word(words[i], nrel, ntgt, dc, dd);
            k = rel_index(nrel);
            if (nrel && k >= 0) {
                res->nrel[1][k]++;
                res->moved += v != words[i];
            }
            words[i] = v;
            continue;
        }
        uint32_t target = addr + (uint32_t) branch_offset(w) + delta;   /* the cave target (the link site's branch) */
        if ((w >> 26) != 18u || (w & 2u) || target - base >= L.cave_size) {
            snprintf(res->msg, sizeof(res->msg), "the hook at 0x%08X is not a branch into the cave", addr);
            S4CT_FREE();
            return S4CT_ERR_BRANCH;
        }
        if (w & 1u)
            words[i] = base + stub_off + S4CT_STUB * j++;   /* the bl hook's stub */
        else
            words[i] = target;
    }
    /* every original first */
    for (uint32_t i = 0; i < L.nsites; i++) {
        const uint8_t *s = d + L.sites + 32ull * i;
        uint32_t addr = at[i];
        if (!env->mapped(env->ctx, addr)) {
            if (!res->bad++)
                res->first_bad = addr;
            continue;
        }
        uint32_t cur = env->read(env->ctx, addr);
        if (cur == orig[i])
            continue;
        /* (2.3.3) this plugin's own word from an earlier start of the game: the system can keep the game's code
         * loaded when it starts again (Smash 4 restarts itself), and only the hooks are taken off at its end */
        if (be32(s + 12) != S4CT_K_REL24 && cur == words[i]) {
            res->again++;
            continue;
        }
        if (!res->bad++)
            res->first_bad = addr;
        res->bad_kind[be32(s + 12) & 3u]++;
        if (res->nsample < 16u) {
            uint32_t *t = res->sample[res->nsample++];
            t[0] = addr;
            t[1] = cur;
            t[2] = orig[i];
            t[3] = be32(s + 12) == S4CT_K_REL24 ? 0u : words[i];
        }
    }
    if (res->bad) {
        /* 2.3.2: the patch's own words already there (its absolute words: they don't depend on where the cave goes) =
         * the tool's patched cross_f.rpx of this project is the executable in use: both routes at once */
        uint32_t abs_sites = 0, already = 0;
        for (uint32_t i = 0; i < L.nsites; i++) {
            const uint8_t *s = d + L.sites + 32ull * i;
            if (be32(s + 12) != S4CT_K_ABS)
                continue;
            abs_sites++;
            if (env->mapped(env->ctx, at[i]) && env->read(env->ctx, at[i]) == words[i])
                already++;
        }
        if (abs_sites && already * 2 > abs_sites) {
            snprintf(res->msg, sizeof(res->msg), "the clones are already in the game's executable (the tool's patched "
                     "cross_f.rpx is in use): use the plugin OR the patched cross_f.rpx, not both");
            S4CT_FREE();
            return S4CT_ERR_ORIGINAL;
        }
        /* 2.3.1: most of the words different = the whole executable is modified (a mod's cross_f.rpx in use,
         * e.g. through SDCafiine / a code folder), not a different update */
        if (res->bad * 2 > L.nsites)
            snprintf(res->msg, sizeof(res->msg), "%u of %u words not v288's (first 0x%08X): a modified "
                     "cross_f.rpx is in use (a mod's, e.g. by SDCafiine); use the game's own", res->bad, L.nsites,
                     res->first_bad);
        else if (update_version >= 0 && (uint32_t) update_version != L.version)
            snprintf(res->msg, sizeof(res->msg), "%u word(s) of the game are not v%u's (first 0x%08X): update v%d is a "
                     "different build, or another mod is installed", res->bad, L.version, res->first_bad,
                     update_version);
        else
            snprintf(res->msg, sizeof(res->msg), "%u word(s) of the game are not v288's (first 0x%08X: another mod, or "
                     "the tool's patched cross_f.rpx installed too?)", res->bad, res->first_bad);
        S4CT_FREE();
        return S4CT_ERR_ORIGINAL;
    }
    /* the cave: copied (zeros around it), relocated (its own addresses, then the game's); the stubs after it */
    uint8_t *c = cave + (base - cave_addr);
    memset(cave, 0, cave_room);
    memcpy(c, d + L.blob, L.cave_size);
    for (uint32_t i = 0; i < L.nrel; i++) {
        uint32_t v = be32(d + L.rels + 4ull * i), off = v & 0x0FFFFFFFu, kind = v >> 28;
        uint32_t w;
        if (off + 4u <= L.cave_size && s4ct_site_word(be32(c + off), kind, delta, base + off, &w))
            put32(c + off, w);
    }
    for (uint32_t i = 0; i < L.ngrel; i++) {
        const uint8_t *g = d + L.grels + 12ull * i;
        uint32_t off = be32(g), rel = be32(g + 4);
        if (off + 4u > L.cave_size)
            continue;
        uint32_t w = be32(c + off), v = s4ct_game_word(w, rel, be32(g + 8), dc, dd);
        int k = rel_index(rel);
        if (k >= 0)
            res->nrel[2][k]++;
        res->moved += v != w;
        put32(c + off, v);
    }
    for (uint32_t i = 0; i < L.nsites; i++) {
        const uint8_t *s = d + L.sites + 32ull * i;
        uint32_t addr = be32(s), w = be32(s + 8);
        if (be32(s + 12) != S4CT_K_REL24 || !(w & 1u))
            continue;
        uint32_t stub = words[i], ret = at[i] + 4u, target = addr + (uint32_t) branch_offset(w) + delta;
        uint8_t *p = c + (stub - base);
        put32(p, 0x3D600000u | (ret >> 16));           /* lis r11, (hook + 4)@h: the hook where the game is */
        put32(p + 4, 0x616B0000u | (ret & 0xFFFFu));   /* ori r11, r11, (hook + 4)@l */
        put32(p + 8, 0x7D6803A6u);                     /* mtlr r11: lr as the bl sets it */
        put32(p + 12, rel_b(stub + 12u, target));      /* b target */
    }
    if (env->flush)
        env->flush(env->ctx, cave, cave_room);
    /* the hooks (the cave is in place before any points at it): through FunctionPatcher, all or none */
    for (uint32_t i = 0, k = 0; i < L.nsites; i++) {
        const uint8_t *s = d + L.sites + 32ull * i;
        if (be32(s + 12) != S4CT_K_REL24)
            continue;
        if (!env->hook(env->ctx, at[i], words[i])) {
            env->unhook_all(env->ctx);
            snprintf(res->msg, sizeof(res->msg), "Aroma's FunctionPatcher refused the hook at 0x%08X (%u of %u added, "
                     "all removed)", at[i], k, nhooks);
            S4CT_FREE();
            return S4CT_ERR_HOOK;
        }
        k++;
    }
    /* the game's other words */
    for (uint32_t i = 0; i < L.nsites; i++) {
        const uint8_t *s = d + L.sites + 32ull * i;
        if (be32(s + 12) != S4CT_K_REL24) {
            env->write(env->ctx, at[i], words[i]);
            res->words++;
        }
    }
    res->hooks = nhooks;
    res->stubs = nstubs;
    /* (2.3.3) what to put back at the game's end */
    res->restore = (uint32_t *) malloc(12u * (res->words ? res->words : 1u));
    if (res->restore) {
        for (uint32_t i = 0; i < L.nsites; i++) {
            const uint8_t *s = d + L.sites + 32ull * i;
            if (be32(s + 12) == S4CT_K_REL24)
                continue;
            uint32_t *t = res->restore + 3u * res->nrestore++;
            t[0] = at[i];
            t[1] = orig[i];
            t[2] = words[i];
        }
    }
    S4CT_FREE();
#undef S4CT_FREE
    snprintf(res->msg, sizeof(res->msg), "clone patch applied%s: %u words, %u hooks, a %u KB cave at 0x%08X (the game's "
             "code at 0x%08X)", res->again ? " again" : "", res->words, nhooks, L.cave_size >> 10, base,
             res->layout.code_at);
    return S4CT_OK;
}

uint32_t s4ct_restore(const uint32_t *list, uint32_t nrestore, const s4ct_env *env) {
    uint32_t back = 0;
    for (uint32_t i = 0; list && i < nrestore; i++) {
        const uint32_t *t = list + 3u * i;
        if (env->mapped(env->ctx, t[0]) && env->read(env->ctx, t[0]) == t[2] && t[1] != t[2]) {
            env->write(env->ctx, t[0], t[1]);
            back++;
        }
    }
    return back;
}
