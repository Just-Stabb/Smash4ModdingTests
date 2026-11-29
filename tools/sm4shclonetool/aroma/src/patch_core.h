/*
 * Sm4shCloneTool patch files: parse, check and apply (the plugin's core, free of Wii U calls so the same code is
 * tested on a PC against the tool's Python implementation, sm4shclonetool/patchset.py apply_far / find_layout).
 * MIT License, the Sm4shCloneTool authors.
 */
#ifndef S4CT_PATCH_CORE_H
#define S4CT_PATCH_CORE_H

#include <stddef.h>
#include <stdint.h>

/* (2.4) format 3: format 2's words and cave at the game's link addresses (code 0x02000000, data 0x10000000, where
 * Cemu loads cross_f.rpx), with what it takes to move them to where a console's loader put the game (a Wii U loads
 * its code at 0x0C000000): each game word's relocations (its original's, as the loader relocates it, and its new
 * word's), the cave's words that hold a game address, a signature of the game's code, probes of its relocated words
 * and a signature of its data. Format 2 (2.3.x) and 1 (2.2.x) files are refused: rebuild them. */
#define S4CT_FORMAT 3
#define S4CT_HEADER_SIZE 0x50
#define S4CT_ALIGN 0x10000
#define S4CT_STUB 16    /* the plugin's stub for a bl hook: lis r11 / ori r11 / mtlr r11 / b target */
/* where the game's code is searched for: the application's code area */
#define S4CT_CODE_LO 0x01000000u
#define S4CT_CODE_HI 0x10000000u

enum { S4CT_K_ABS = 0, S4CT_K_HA16 = 1, S4CT_K_ADDR32 = 2, S4CT_K_REL24 = 3 };
/* (2.4) a game relocation: type | group << 8 (the RPX's types; group 1 the game's code, 2 its data) */
enum { S4CT_R_ADDR32 = 1, S4CT_R_LO16 = 4, S4CT_R_HI16 = 5, S4CT_R_HA16 = 6 };
enum { S4CT_G_CODE = 1, S4CT_G_DATA = 2 };

enum {
    S4CT_OK = 0,
    S4CT_ERR_FILE,      /* not a patch file / damaged / truncated */
    S4CT_ERR_FORMAT,    /* a format this code does not read */
    S4CT_ERR_TITLE,     /* not for the running title */
    S4CT_ERR_VERSION,   /* not returned since 2.2.1 (the update's number is not checked; kept for the numbering) */
    S4CT_ERR_ROOM,      /* the cave (and its stubs) does not fit the buffer, or the buffer is not mapped */
    S4CT_ERR_ORIGINAL,  /* a word of the game is not the original the file records */
    S4CT_ERR_BRANCH,    /* a hook is not a relative branch into the cave */
    S4CT_ERR_MEMORY,
    S4CT_ERR_HOOK,      /* (2.3) Aroma's FunctionPatcher refused a hook (every hook added was removed) */
    S4CT_ERR_LOCATE,    /* (2.4) the game's code (or data) was not found, or found at several places */
};

typedef struct s4ct_env {
    /* a word of the game's memory (the running code) */
    uint32_t (*read)(void *ctx, uint32_t addr);
    /* 1 if addr is mapped (the search asks once per 4 KB page, with the page's address) */
    int (*mapped)(void *ctx, uint32_t addr);
    /* write one word of the game (through the kernel on the console) */
    void (*write)(void *ctx, uint32_t addr, uint32_t value);
    /* make the copied cave visible to instruction fetch (data cache flush, instruction cache invalidate); may be NULL */
    void (*flush)(void *ctx, void *p, uint32_t n);
    /* (2.3) make the game's word at addr (a hook) a jump to replacement, any address (Aroma's FunctionPatcher on the
     * console: `ba` to its jump stub, lis r11 / ori r11 / mtctr r11 / bctr); 1: done, 0: refused */
    int (*hook)(void *ctx, uint32_t addr, uint32_t replacement);
    /* (2.3) remove every hook added (the game's words back as they were) */
    void (*unhook_all)(void *ctx);
    void *ctx;
} s4ct_env;

/* (2.4) where the console put the game, as s4ct_locate found it */
typedef struct s4ct_layout {
    int found;           /* 1: one place, the probes agree, the data checks */
    uint32_t dc, dd;     /* the code's and the data's moves from their link addresses (0, 0 on Cemu) */
    uint32_t code_at;    /* the code group's start there (link 0x02000000 + dc), the data's (0x10000000 + dd) */
    uint32_t data_at;
    uint32_t keys;       /* the search key's value found (32-byte steps of the code area) */
    uint32_t matches;    /* the whole signature found */
    uint32_t sig;        /* the signature's words */
    uint32_t probes_code, probes_data;  /* probes (relocated lis / addi pairs) of the code and the data */
    uint32_t dsig;       /* the data signature's words that matched (of the file's) */
    uint32_t dsig_n;
    uint32_t bad_probe;  /* the first probe that disagreed (its move), when one did */
    char msg[200];
} s4ct_layout;

typedef struct s4ct_result {
    uint32_t base;       /* where the cave went (the game's address) */
    uint32_t cave_size;
    uint32_t words;      /* game words written (the hooks not counted) */
    uint32_t hooks;      /* (2.3) hooks added (FunctionPatcher) */
    uint32_t stubs;      /* (2.3) of them bl hooks, with a stub past the cave */
    uint32_t total;      /* (2.3) the cave and its stubs, bytes from base */
    uint32_t bad;        /* words that are not the originals (S4CT_ERR_ORIGINAL) */
    uint32_t first_bad;
    uint32_t bad_kind[4];  /* (2.3.4) the words not the originals, by kind (abs, ha16, addr32, rel24) */
    uint32_t nsample;      /* (2.3.4) the first of them: address, the game's word, the original, this plugin's word */
    uint32_t sample[16][4];
    uint32_t version;    /* the file's game version */
    int update_version;  /* the running game's update title version (-1: unknown); informational since 2.2.1 */
    uint32_t again;      /* (2.3.3) words already this plugin's from an earlier start of the game (accepted) */
    uint32_t *restore;   /* (2.3.3) on success: nrestore (address, original, written) triples, malloc'd: the caller
                          * keeps them for s4ct_restore at the game's end and frees them */
    uint32_t nrestore;
    s4ct_layout layout;  /* (2.4) where the game is (dc / dd used) */
    /* (2.4) the words moved with the game, by where (0 the originals checked, 1 the game words written, 2 the cave)
     * and kind (code addr32, lo16, hi16, ha16, then the data's): every relocation the file names, whether its group
     * moved or not */
    uint32_t nrel[3][8];
    uint32_t moved;      /* of them, words whose value changed (a group moved) */
    char msg[200];
} s4ct_result;

/* (2.4) find the game: the code's move (every signature word at its link address + dc, dc a multiple of 32, the
 * code group inside [S4CT_CODE_LO, S4CT_CODE_HI); exactly one dc), then the data's (the probes' lis / addi values at
 * + dc minus their targets: one value for the code's, = dc, one for the data's), the data signature at + dd. The
 * file must be a valid format 3 patch (s4ct_apply checks it; s4ct_locate only what it reads). Returns 1 if found. */
int s4ct_locate(const uint8_t *file, uint32_t n, const s4ct_env *env, s4ct_layout *lay);

/* file: the .patch bytes; tid: the running title; update_version: the update's title version (-1: unknown);
 * cave / cave_room: the buffer for the cave (our pointer), cave_addr: its address as the game sees it (the same on the
 * console; any address: 2.3's plugin memory is at 0x80000000 and up); lay: (2.4) where the game is (s4ct_locate's;
 * NULL: s4ct_apply locates it). Nothing of the game is written unless every check passes: the game found, the
 * original words (as the loader relocated them) first, then the cave and the stubs (the plugin's memory), then every
 * hook (env->hook; one refused: env->unhook_all, nothing of the game changed), then the other words. Returns S4CT_OK
 * or an S4CT_ERR_*. The same algorithm in Python: sm4shclonetool/patchset.py apply_far. */
int s4ct_apply(const uint8_t *file, uint32_t n, uint64_t tid, int update_version, uint8_t *cave, uint32_t cave_room,
               uint32_t cave_addr, const s4ct_env *env, const s4ct_layout *lay, s4ct_result *res);

/* (2.3.3) put the game's original words back where this plugin's words still are (the hooks are FunctionPatcher's to
 * remove); list = s4ct_result.restore. Returns the number of words written back. */
uint32_t s4ct_restore(const uint32_t *list, uint32_t nrestore, const s4ct_env *env);

/* the relocation of one word (kinds S4CT_K_ABS / HA16 / ADDR32; REL24: the branch re-aimed, relative), delta = cave
 * base - link base; 0 if a branch can't reach */
int s4ct_site_word(uint32_t w, uint32_t kind, uint32_t delta, uint32_t addr, uint32_t *out);

/* (2.4) word w with a game relocation (type | group << 8, target at the link address) for the moves dc / dd */
uint32_t s4ct_game_word(uint32_t w, uint32_t rel, uint32_t target, uint32_t dc, uint32_t dd);

uint32_t s4ct_crc32(const uint8_t *p, uint32_t n);

#endif
