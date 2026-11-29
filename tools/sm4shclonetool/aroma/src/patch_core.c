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

static int fail(s4ct_result *res, int code, const char *msg) {
    snprintf(res->msg, sizeof(res->msg), "%s", msg);
    return code;
}

static uint32_t rel_b(uint32_t from, uint32_t to) {
    return 0x48000000u | ((to - from) & 0x03FFFFFCu);
}

int s4ct_apply(const uint8_t *d, uint32_t n, uint64_t tid, int update_version, uint8_t *cave, uint32_t cave_room,
               uint32_t cave_addr, const s4ct_env *env, s4ct_result *res) {
    memset(res, 0, sizeof(*res));
    if (n < S4CT_HEADER_SIZE + 4 || memcmp(d, "S4CTPTCH", 8) != 0)
        return fail(res, S4CT_ERR_FILE, "not a Sm4shCloneTool patch file");
    if (s4ct_crc32(d, n - 4) != be32(d + n - 4))
        return fail(res, S4CT_ERR_FILE, "the patch file is damaged (CRC)");
    uint32_t format = be32(d + 8), version = be32(d + 12), link = be32(d + 16), align = be32(d + 20);
    uint32_t cave_size = be32(d + 24), nsites = be32(d + 28), nrel = be32(d + 32), ntitles = be32(d + 36);
    uint32_t nmeta = be32(d + 40);
    res->version = version;
    if (format == S4CT_FORMAT_OLD)      /* (2.3) its hooks were not checked for FunctionPatcher's r11 / ctr */
        return fail(res, S4CT_ERR_FORMAT, "the patch file is from Sm4shCloneTool 2.2 or older: rebuild it with "
                    "Sm4shCloneTool 2.3 (or later)");
    if (format != S4CT_FORMAT || align != S4CT_ALIGN)
        return fail(res, S4CT_ERR_FORMAT, "the patch file's format is not this plugin's: update the plugin");
    if (!env->hook || !env->unhook_all)
        return fail(res, S4CT_ERR_HOOK, "Aroma's FunctionPatcher module is not there (update Aroma)");
    /* the sections, with every size checked against the file's length */
    uint64_t o = S4CT_HEADER_SIZE;
    int listed = 0;
    if (o + 8ull * ntitles > n)
        return fail(res, S4CT_ERR_FILE, "the patch file is truncated");
    for (uint32_t i = 0; i < ntitles; i++, o += 8)
        listed |= be64(d + o) == tid;
    o += nmeta + ((4 - nmeta % 4) % 4);
    uint64_t sites = o, rels = sites + 16ull * nsites, blob = rels + 4ull * nrel;
    if (blob + cave_size + 4 != n || (cave_size & 3u))
        return fail(res, S4CT_ERR_FILE, "the patch file is truncated");
    if (!listed)
        return fail(res, S4CT_ERR_TITLE, "the patch file is not for this game");
    /* (2.2.1) the update's title version is not checked: the same code ships under different numbers (a console's
     * update v304 runs Cemu's v288 cross_f.rpx). Every word the patch changes is compared with the original below, so
     * a different build is still refused, with the update's number in the message. */
    res->update_version = update_version;
    /* (2.3) the hooks: a bl hook gets a stub past the cave (16-byte aligned), a b hook jumps to the cave itself */
    uint32_t nhooks = 0, nstubs = 0;
    for (uint32_t i = 0; i < nsites; i++) {
        const uint8_t *s = d + sites + 16ull * i;
        if (be32(s + 12) == S4CT_K_REL24) {
            nhooks++;
            nstubs += be32(s + 8) & 1u;
        }
    }
    uint32_t stub_off = (cave_size + 0xFu) & ~0xFu;
    uint64_t total = (uint64_t) stub_off + (uint64_t) S4CT_STUB * nstubs;
    /* the cave's place: = link (mod 0x10000) in the buffer; any address (2.3: the hooks reach it through
     * FunctionPatcher, the cave's own branches into the game are veneers, its addresses full 32-bit words) */
    uint32_t base = (cave_addr & ~0xFFFFu) | (link & 0xFFFFu);
    if (base < cave_addr)
        base += 0x10000u;
    res->cave_size = cave_size;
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
    uint32_t delta = base - link;
    /* the game's new words and the hooks' replacements, all computed before anything is written */
    uint32_t *words = (uint32_t *) malloc(4u * (nsites ? nsites : 1u));
    if (!words)
        return fail(res, S4CT_ERR_MEMORY, "out of memory");
    for (uint32_t i = 0, j = 0; i < nsites; i++) {
        const uint8_t *s = d + sites + 16ull * i;
        uint32_t addr = be32(s), w = be32(s + 8), kind = be32(s + 12);
        if (kind != S4CT_K_REL24) {
            if (!s4ct_site_word(w, kind, delta, addr, &words[i])) {
                snprintf(res->msg, sizeof(res->msg), "the word at 0x%08X has an unknown kind", addr);
                free(words);
                return S4CT_ERR_FILE;
            }
            continue;
        }
        uint32_t target = addr + (uint32_t) branch_offset(w) + delta;
        if ((w >> 26) != 18u || (w & 2u) || target - base >= cave_size) {
            snprintf(res->msg, sizeof(res->msg), "the hook at 0x%08X is not a branch into the cave", addr);
            free(words);
            return S4CT_ERR_BRANCH;
        }
        if (w & 1u)
            words[i] = base + stub_off + S4CT_STUB * j++;   /* the bl hook's stub */
        else
            words[i] = target;
    }
    /* every original first */
    for (uint32_t i = 0; i < nsites; i++) {
        const uint8_t *s = d + sites + 16ull * i;
        uint32_t addr = be32(s), orig = be32(s + 4);
        if (!env->mapped(env->ctx, addr)) {
            if (!res->bad++)
                res->first_bad = addr;
            continue;
        }
        uint32_t cur = env->read(env->ctx, addr);
        if (cur == orig)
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
            t[1] = env->mapped(env->ctx, addr) ? env->read(env->ctx, addr) : 0xFFFFFFFFu;
            t[2] = orig;
            t[3] = be32(s + 12) == S4CT_K_REL24 ? 0u : words[i];
        }
    }
    if (res->bad) {
        /* 2.3.2: the patch's own words already there (its absolute words: they don't depend on where the cave goes) =
         * the tool's patched cross_f.rpx of this project is the executable in use: both routes at once */
        uint32_t abs_sites = 0, already = 0;
        for (uint32_t i = 0; i < nsites; i++) {
            const uint8_t *s = d + sites + 16ull * i;
            if (be32(s + 12) != S4CT_K_ABS)
                continue;
            abs_sites++;
            if (env->mapped(env->ctx, be32(s)) && env->read(env->ctx, be32(s)) == be32(s + 8))
                already++;
        }
        if (abs_sites && already * 2 > abs_sites) {
            snprintf(res->msg, sizeof(res->msg), "the clones are already in the game's executable (the tool's patched "
                     "cross_f.rpx is in use): use the plugin OR the patched cross_f.rpx, not both");
            free(words);
            return S4CT_ERR_ORIGINAL;
        }
        /* 2.3.1: most of the words different = the whole executable is modified (a mod's cross_f.rpx in use,
         * e.g. through SDCafiine / a code folder), not a different update */
        if (res->bad * 2 > nsites)
            snprintf(res->msg, sizeof(res->msg), "%u of %u words not v288's (first 0x%08X): a modified "
                     "cross_f.rpx is in use (a mod's, e.g. by SDCafiine); use the game's own", res->bad, nsites, res->first_bad);
        else if (update_version >= 0 && (uint32_t) update_version != version)
            snprintf(res->msg, sizeof(res->msg), "%u word(s) of the game are not v%u's (first 0x%08X): update v%d is a "
                     "different build, or another mod is installed", res->bad, version, res->first_bad, update_version);
        else
            snprintf(res->msg, sizeof(res->msg), "%u word(s) of the game are not v288's (first 0x%08X: another mod, or "
                     "the tool's patched cross_f.rpx installed too?)", res->bad, res->first_bad);
        free(words);
        return S4CT_ERR_ORIGINAL;
    }
    /* the cave: copied (zeros around it), relocated; the stubs after it */
    uint8_t *c = cave + (base - cave_addr);
    memset(cave, 0, cave_room);
    memcpy(c, d + blob, cave_size);
    for (uint32_t i = 0; i < nrel; i++) {
        uint32_t v = be32(d + rels + 4ull * i), off = v & 0x0FFFFFFFu, kind = v >> 28;
        uint32_t w;
        if (off + 4u <= cave_size && s4ct_site_word(be32(c + off), kind, delta, base + off, &w))
            put32(c + off, w);
    }
    for (uint32_t i = 0; i < nsites; i++) {
        const uint8_t *s = d + sites + 16ull * i;
        uint32_t addr = be32(s), w = be32(s + 8);
        if (be32(s + 12) != S4CT_K_REL24 || !(w & 1u))
            continue;
        uint32_t stub = words[i], ret = addr + 4u, target = addr + (uint32_t) branch_offset(w) + delta;
        uint8_t *p = c + (stub - base);
        put32(p, 0x3D600000u | (ret >> 16));           /* lis r11, (hook + 4)@h */
        put32(p + 4, 0x616B0000u | (ret & 0xFFFFu));   /* ori r11, r11, (hook + 4)@l */
        put32(p + 8, 0x7D6803A6u);                     /* mtlr r11: lr as the bl sets it */
        put32(p + 12, rel_b(stub + 12u, target));      /* b target */
    }
    if (env->flush)
        env->flush(env->ctx, cave, cave_room);
    /* the hooks (the cave is in place before any points at it): through FunctionPatcher, all or none */
    for (uint32_t i = 0, k = 0; i < nsites; i++) {
        const uint8_t *s = d + sites + 16ull * i;
        if (be32(s + 12) != S4CT_K_REL24)
            continue;
        if (!env->hook(env->ctx, be32(s), words[i])) {
            env->unhook_all(env->ctx);
            snprintf(res->msg, sizeof(res->msg), "Aroma's FunctionPatcher refused the hook at 0x%08X (%u of %u added, "
                     "all removed)", be32(s), k, nhooks);
            free(words);
            return S4CT_ERR_HOOK;
        }
        k++;
    }
    /* the game's other words */
    for (uint32_t i = 0; i < nsites; i++) {
        const uint8_t *s = d + sites + 16ull * i;
        if (be32(s + 12) != S4CT_K_REL24) {
            env->write(env->ctx, be32(s), words[i]);
            res->words++;
        }
    }
    res->hooks = nhooks;
    res->stubs = nstubs;
    /* (2.3.3) what to put back at the game's end */
    res->restore = (uint32_t *) malloc(12u * (res->words ? res->words : 1u));
    if (res->restore) {
        for (uint32_t i = 0; i < nsites; i++) {
            const uint8_t *s = d + sites + 16ull * i;
            if (be32(s + 12) == S4CT_K_REL24)
                continue;
            uint32_t *t = res->restore + 3u * res->nrestore++;
            t[0] = be32(s);
            t[1] = be32(s + 4);
            t[2] = words[i];
        }
    }
    free(words);
    snprintf(res->msg, sizeof(res->msg), "clone patch applied%s: %u words, %u hooks, a %u KB cave at 0x%08X",
             res->again ? " again" : "", res->words, nhooks, cave_size >> 10, base);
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
