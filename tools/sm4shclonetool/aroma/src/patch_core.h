/*
 * Sm4shCloneTool patch files: parse, check and apply (the plugin's core, free of Wii U calls so the same code is
 * tested on a PC against the tool's Python implementation, sm4shclonetool/patchset.py apply()).
 * MIT License, the Sm4shCloneTool authors.
 */
#ifndef S4CT_PATCH_CORE_H
#define S4CT_PATCH_CORE_H

#include <stddef.h>
#include <stdint.h>

/* (2.3) format 2: format 1's layout, its hooks (REL24 sites) proven safe through Aroma's FunctionPatcher (r11 / ctr
 * dead) when the tool made it; a format 1 file (Sm4shCloneTool 2.2.x and older) is refused: rebuild it */
#define S4CT_FORMAT 2
#define S4CT_FORMAT_OLD 1
#define S4CT_HEADER_SIZE 44
#define S4CT_ALIGN 0x10000
#define S4CT_STUB 16    /* the plugin's stub for a bl hook: lis r11 / ori r11 / mtlr r11 / b target */

enum { S4CT_K_ABS = 0, S4CT_K_HA16 = 1, S4CT_K_ADDR32 = 2, S4CT_K_REL24 = 3 };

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
};

typedef struct s4ct_env {
    /* a word of the game's memory (the running code) */
    uint32_t (*read)(void *ctx, uint32_t addr);
    /* 1 if addr is mapped */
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
    char msg[200];
} s4ct_result;

/* file: the .patch bytes; tid: the running title; update_version: the update's title version (-1: unknown);
 * cave / cave_room: the buffer for the cave (our pointer), cave_addr: its address as the game sees it (the same on the
 * console; any address: 2.3's plugin memory is at 0x80000000 and up). Nothing of the game is written unless every
 * check passes: the original words first, then the cave and the stubs (the plugin's memory), then every hook
 * (env->hook; one refused: env->unhook_all, nothing of the game changed), then the other words. Returns S4CT_OK or an
 * S4CT_ERR_*. The same algorithm in Python: sm4shclonetool/patchset.py apply_far. */
int s4ct_apply(const uint8_t *file, uint32_t n, uint64_t tid, int update_version, uint8_t *cave, uint32_t cave_room,
               uint32_t cave_addr, const s4ct_env *env, s4ct_result *res);

/* (2.3.3) put the game's original words back where this plugin's words still are (the hooks are FunctionPatcher's to
 * remove); list = s4ct_result.restore. Returns the number of words written back. */
uint32_t s4ct_restore(const uint32_t *list, uint32_t nrestore, const s4ct_env *env);

/* the relocation of one word (kinds S4CT_K_ABS / HA16 / ADDR32; REL24: the branch re-aimed, relative), delta = cave
 * base - link base; 0 if a branch can't reach */
int s4ct_site_word(uint32_t w, uint32_t kind, uint32_t delta, uint32_t addr, uint32_t *out);

uint32_t s4ct_crc32(const uint8_t *p, uint32_t n);

#endif
