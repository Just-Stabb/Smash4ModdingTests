/*
 * Sm4shCloneTool Aroma plugin: applies a Sm4shCloneTool clone patch to Super Smash Bros. for Wii U (v288) in
 * memory, so the console runs the game's own cross_f.rpx (no modified executable is installed).
 *
 * At every application start:
 *   1. the running title must be Smash 4 (USA / EUR / JPN); its update's version is read (MCP);
 *   2. the patch file the tool wrote is read from the SD card:
 *        sd:/wiiu/sm4shclonetool/<title id>.patch   (e.g. 0005000010144F00.patch), else sd:/wiiu/sm4shclonetool/sm4sh.patch
 *   3. patch_core.c checks it (magic, format, CRC-32, the title in its list), compares every word of the game the
 *      patch changes with the original the file records (one mismatch: nothing is written), copies the code cave into
 *      this plugin's memory (sCave, in its .bss) at an address = the file's link base modulo 0x10000, relocates it,
 *      puts a stub per bl hook after it, adds the hooks and writes the game's other words;
 *   4. (2.3) the hooks (the game's branches into the cave) go through Aroma's FunctionPatcher module: the plugin's
 *      memory is the memory mapping module's (0x80000000 and up), out of the reach of the game's 24-bit branches, so
 *      each hook word becomes FunctionPatcher's `ba` to its jump stub (in the module's own data, below 0x02000000:
 *      lis r11 / ori r11 / mtctr r11 / bctr, the tool proves r11 / ctr dead at every hook); they are removed when the
 *      game ends (ON_APPLICATION_ENDS), so no other title is patched, and added again at its next start;
 *   5. the game's other words go through the kernel (KernelCopyData on physical addresses: the game's code is
 *      read-only to applications); the caches are flushed / invalidated.
 * The file format: ../README.md; the tool's writer and the same algorithm in Python: sm4shclonetool/patchset.py
 * (apply_far).
 *
 * MIT License, the Sm4shCloneTool authors.
 */
#include <wups.h>

#include <coreinit/cache.h>
#include <coreinit/debug.h>
#include <coreinit/mcp.h>
#include <coreinit/memorymap.h>
#include <coreinit/thread.h>
#include <coreinit/time.h>
#include <coreinit/title.h>
#include <function_patcher/function_patching.h>
#include <kernel/kernel.h>
#include <notifications/notifications.h>

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "patch_core.h"

WUPS_PLUGIN_NAME("Sm4shCloneTool");
WUPS_PLUGIN_DESCRIPTION("New fighter / stage slots for Smash 4 v288 (Sm4shCloneTool), without a modified cross_f.rpx");
#ifndef S4CT_VERSION
#error "S4CT_VERSION (the tool's version, from sm4shclonetool/__init__.py) is set by the Makefile"
#endif
WUPS_PLUGIN_VERSION("v" S4CT_VERSION);
WUPS_PLUGIN_AUTHOR("the Sm4shCloneTool authors");
WUPS_PLUGIN_LICENSE("MIT");

WUPS_USE_WUT_DEVOPTAB();

#define PATCH_DIR "fs:/vol/external01/wiiu/sm4shclonetool"
#define MAX_FILE  (8u * 1024 * 1024)

/* The code cave's home: CAVE_KB KB + 64 KB (the 64 KB to place the cave at the link base modulo 0x10000, and room
 * for the bl hooks' stubs) in this plugin's .bss. The plugin loader (WiiUPluginLoaderBackend) allocates the plugin's
 * .data / .bss, like its .text, with make_unique_nothrow, from the memory mapping module's memory: effective addresses
 * from 0x80000000, executable (the plugin's own code runs from the same kind of memory) and writable, but out of the
 * reach of the game's 24-bit branches (2.1.1 - 2.2.1 assumed Aroma's module heap, below 0x02000000, and refused this
 * memory). So the hooks into the cave go through FunctionPatcher (above); the cave's own jumps back into the game are
 * veneers (lis / ori / mtctr / bctr) in the file, its addresses full 32-bit words. The loader keeps .bss for as long
 * as the plugin is loaded; the cave is copied in again at every start of the game. Nothing in a plugin may ask for more
 * than 0x40 alignment: the loader places .text and .data at 0x40. */
#ifndef CAVE_KB
#define CAVE_KB 512
#endif
#define CAVE_ROOM ((uint32_t) CAVE_KB * 1024u + 0x10000u)
static uint8_t sCave[CAVE_ROOM] __attribute__((aligned(0x40)));
static uint32_t sWord __attribute__((aligned(0x40)));
static int sNotify = 0;
/* (2.3.5) the start, when the game's code isn't there yet: a thread waits for it (2 ms steps, up to 10 s) */
#define PROBE_ADDR 0x02100000u
static OSThread sWaitThread __attribute__((aligned(16)));
static uint8_t sWaitStack[0x8000] __attribute__((aligned(16)));
static volatile int sWaitRunning = 0, sWaitStop = 0;
static uint64_t sWaitTid = 0;
static uint32_t sWaitedMs = 0;
static char sMemMap[160];
static char sDataMap[80];
/* (2.3.6) where the game's code really is: the patch's own original words found in the mapped code area */
static uint32_t sFoundBase = 0, sFoundHits = 0, sFoundTried = 0;
static void stop_waiting(void);
static uint32_t *sRestore = NULL;      /* (2.3.3) s4ct_result.restore of the last apply */
static uint32_t sRestoreCount = 0;
static int sPatcher = 0;

/* (2.3) the hooks added through FunctionPatcher (its handle, and the word it writes its jump to the original into) */
#define MAX_HOOKS 1024
typedef struct {
    PatchedFunctionHandle handle;
    uint32_t real;
} hook_t;
static hook_t sHooks[MAX_HOOKS];
static uint32_t sHookCount = 0;

static void say(int error, const char *msg) {
    OSReport("[Sm4shCloneTool] %s\n", msg);
    if (sNotify) {
        char buf[300];
        snprintf(buf, sizeof(buf), "Sm4shCloneTool: %s", msg);
        /* 2.3.1: on screen long enough to read (an error 20 s, the "applied" line 8 s); shown even if the overlay
         * isn't ready yet at the game's start (keepUntilShown) */
        if (error)
            NotificationModule_AddErrorNotificationEx(buf, 20.0f, 0.5f, (NMColor) {255, 255, 255, 255},
                                                      (NMColor) {237, 28, 36, 255}, NULL, NULL, true);
        else
            NotificationModule_AddInfoNotificationEx(buf, 8.0f, (NMColor) {255, 255, 255, 255},
                                                     (NMColor) {100, 100, 100, 255}, NULL, NULL, true);
    }
}

static int is_smash(uint64_t tid) {
    return tid == 0x0005000010144F00ULL || tid == 0x0005000010145000ULL || tid == 0x0005000010110E00ULL;
}

/* the update's title version (0005000E-<low>), -1 when MCP can't tell */
static int update_version(uint64_t tid) {
    int h = MCP_Open();
    if (h < 0)
        return -1;
    MCPTitleListType info;
    memset(&info, 0, sizeof(info));
    int v = -1;
    if (MCP_GetTitleInfo(h, 0x0005000E00000000ULL | (tid & 0xFFFFFFFFULL), &info) == 0)
        v = info.titleVersion;
    MCP_Close(h);
    return v;
}

static uint32_t game_read(void *ctx, uint32_t addr) {
    (void) ctx;
    return *(volatile uint32_t *) addr;
}

static int game_mapped(void *ctx, uint32_t addr) {
    (void) ctx;
    return OSEffectiveToPhysical(addr) != 0;
}

/* one word of the game, through the kernel (its code is read-only to applications) */
static void game_write(void *ctx, uint32_t addr, uint32_t value) {
    (void) ctx;
    sWord = value;
    DCFlushRange(&sWord, 4);
    KernelCopyData(OSEffectiveToPhysical(addr), OSEffectiveToPhysical((uint32_t) &sWord), 4);
    DCFlushRange((void *) addr, 4);
    ICInvalidateRange((void *) addr, 4);
}

/* (2.3) one hook: the game's word at addr jumps to replacement (in this plugin's memory), through FunctionPatcher
 * (REPLACE_FUNCTION_VIA_ADDRESS for every process: with a replacement past 0x01FFFFFC its jump stub is lis r11 /
 * ori r11 / mtctr r11 / bctr, nothing else touched) */
static int game_hook(void *ctx, uint32_t addr, uint32_t replacement) {
    (void) ctx;
    if (!sPatcher || sHookCount >= MAX_HOOKS)
        return 0;
    uint32_t phys = (uint32_t) OSEffectiveToPhysical(addr);
    if (!phys)
        return 0;
    hook_t *h = &sHooks[sHookCount];
    h->handle = 0;
    h->real = 0;
    function_replacement_data_t fd;
    memset(&fd, 0, sizeof(fd));
    fd.version = FUNCTION_REPLACEMENT_DATA_STRUCT_VERSION;
    fd.type = FUNCTION_PATCHER_REPLACE_BY_LIB_OR_ADDRESS;
    fd.physicalAddr = phys;
    fd.virtualAddr = addr;
    fd.replaceAddr = replacement;
    fd.replaceCall = &h->real;
    fd.targetProcess = FP_TARGET_PROCESS_ALL;
    fd.ReplaceInRPL.function_name = "sm4shclonetool_hook";
    fd.ReplaceInRPL.library = LIBRARY_OTHER;
    bool patched = false;
    if (FunctionPatcher_AddFunctionPatch(&fd, &h->handle, &patched) != FUNCTION_PATCHER_RESULT_SUCCESS)
        return 0;
    sHookCount++;
    return patched ? 1 : 0;   /* added but not patched: counted, so unhook_all removes it */
}

/* (2.3) every hook removed (FunctionPatcher writes the game's original words back), newest first */
static void game_unhook_all(void *ctx) {
    (void) ctx;
    while (sHookCount > 0) {
        sHookCount--;
        if (sHooks[sHookCount].handle)
            FunctionPatcher_RemoveFunctionPatch(sHooks[sHookCount].handle);
        sHooks[sHookCount].handle = 0;
    }
}

static void cave_flush(void *ctx, void *p, uint32_t n) {
    (void) ctx;
    DCFlushRange(p, n);
    ICInvalidateRange(p, n);
}

static uint32_t be32r(const uint8_t *p) {
    return ((uint32_t) p[0] << 24) | ((uint32_t) p[1] << 16) | ((uint32_t) p[2] << 8) | p[3];
}

static uint8_t *read_file(const char *path, uint32_t *size) {
    FILE *f = fopen(path, "rb");
    if (!f)
        return NULL;
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    uint8_t *buf = NULL;
    if (n > 0 && n <= (long) MAX_FILE) {
        buf = (uint8_t *) malloc((size_t) n);
        if (buf && fread(buf, 1, (size_t) n, f) != (size_t) n) {
            free(buf);
            buf = NULL;
        }
    }
    fclose(f);
    *size = (uint32_t) n;
    return buf;
}

/* (2.3.4) what happened at this start, for the user to send: sd:/wiiu/sm4shclonetool/report.txt (rewritten at every
 * start of Smash 4) */
static void write_report(uint64_t tid, int update, const char *patch, int rc, const s4ct_result *res) {
    FILE *f = fopen(PATCH_DIR "/report.txt", "w");
    if (!f)
        return;
    fprintf(f, "Sm4shCloneTool plugin v%s\ntitle %016llX, update v%d\npatch file %s\nresult %d: %s\n", S4CT_VERSION,
            (unsigned long long) tid, update, patch, rc, res->msg);
    fprintf(f, "game code at the start (0x01000000-0x0FFFFFFF in 2 MB steps, X = mapped, v = valid but no physical address):\n  %s\nwaited for the game's code: %u ms\n",
            sMemMap, sWaitedMs);
    fprintf(f, "data area at the start (0x10000000-0x4FFFFFFF in 16 MB steps):\n  %s\n", sDataMap);
    if (sFoundTried)
        fprintf(f, "the game's code searched for in 0x0C000000-0x0FFFFFFF: %s 0x%08X (where Cemu has 0x02000000; %u of %u "
                "original words there)\n", sFoundBase ? "found at" : "not found", sFoundBase, sFoundHits, sFoundTried);
    fprintf(f, "cave 0x%08X (%u bytes with its stubs), plugin memory 0x%08X\n", res->base, res->total, (unsigned) (uintptr_t) sCave);
    fprintf(f, "words written %u, hooks %u, already this plugin's %u\n", res->words, res->hooks, res->again);
    fprintf(f, "not the originals: %u (abs %u, ha16 %u, addr32 %u, rel24 %u), first 0x%08X\n", res->bad,
            res->bad_kind[0], res->bad_kind[1], res->bad_kind[2], res->bad_kind[3], res->first_bad);
    for (uint32_t i = 0; i < res->nsample; i++)
        fprintf(f, "  0x%08X: game 0x%08X, original 0x%08X, this plugin's 0x%08X\n", res->sample[i][0],
                res->sample[i][1], res->sample[i][2], res->sample[i][3]);
    fclose(f);
}

static void apply_patch(uint64_t tid) {
    char path[128];
    uint32_t n = 0;
    snprintf(path, sizeof(path), PATCH_DIR "/%016llX.patch", (unsigned long long) tid);
    uint8_t *d = read_file(path, &n);
    if (!d) {
        snprintf(path, sizeof(path), PATCH_DIR "/sm4sh.patch");
        d = read_file(path, &n);
    }
    if (!d) {
        OSReport("[Sm4shCloneTool] no patch file for %016llX: the game runs unpatched\n", (unsigned long long) tid);
        return;
    }
    if (!sPatcher) {
        say(1, "Aroma's FunctionPatcher module was not found (update Aroma): nothing patched");
        free(d);
        return;
    }
    s4ct_env env = {game_read, game_mapped, game_write, cave_flush, game_hook, game_unhook_all, NULL};
    s4ct_result res;
    int upd = update_version(tid);
    int r = s4ct_apply(d, n, tid, upd, sCave, CAVE_ROOM, (uint32_t) sCave, &env, &res);
    write_report(tid, upd, path, r, &res);
    if (r == S4CT_OK) {
        free(sRestore);
        sRestore = res.restore;
        sRestoreCount = res.nrestore;
        say(0, res.msg);
    } else {
        char msg[280];
        snprintf(msg, sizeof(msg), "%s: nothing patched", res.msg);
        say(1, msg);
    }
    free(d);
}

INITIALIZE_PLUGIN() {
    sNotify = NotificationModule_InitLibrary() == NOTIFICATION_MODULE_RESULT_SUCCESS;
    sPatcher = FunctionPatcher_InitLibrary() == FUNCTION_PATCHER_RESULT_SUCCESS;
}

DEINITIALIZE_PLUGIN() {
    stop_waiting();
    game_unhook_all(NULL);          /* no hook may outlive the plugin's memory */
    if (sPatcher)
        FunctionPatcher_DeInitLibrary();
    sPatcher = 0;
    if (sNotify)
        NotificationModule_DeInitLibrary();
    sNotify = 0;
}

static int code_ready(void) {
    return OSEffectiveToPhysical(PROBE_ADDR) != 0;
}

/* (2.3.6) the patch's sites: their original words at (site - 0x02000000) from a base in 0x0C000000-0x0FFFFFFF;
 * the base where the most of the first 64 match (32-byte steps) */
static void find_code(uint64_t tid) {
    char path[128];
    uint32_t n = 0;
    snprintf(path, sizeof(path), PATCH_DIR "/%016llX.patch", (unsigned long long) tid);
    uint8_t *d = read_file(path, &n);
    if (!d)
        return;
    if (n < S4CT_HEADER_SIZE + 4) {
        free(d);
        return;
    }
    uint32_t nsites = be32r(d + 28), ntitles = be32r(d + 36), nmeta = be32r(d + 40);
    uint64_t o = S4CT_HEADER_SIZE + 8ull * ntitles;
    o += nmeta + ((4 - nmeta % 4) % 4);
    if (o + 16ull * nsites > n) {
        free(d);
        return;
    }
    uint32_t addr[64], orig[64], k = 0;
    for (uint32_t i = 0; i < nsites && k < 64; i++) {
        uint32_t a = be32r(d + o + 16ull * i);
        if (a >= 0x02000000u && a < 0x0C000000u) {
            addr[k] = a - 0x02000000u;
            orig[k++] = be32r(d + o + 16ull * i + 4);
        }
    }
    free(d);
    if (!k)
        return;
    sFoundTried = k;
    uint32_t page = 1, page_ok = 0;       /* one translation per 4 KB page, not per candidate */
    for (uint32_t base = 0x0C000000u; base < 0x10000000u; base += 0x20u) {
        uint32_t a0 = base + addr[0];
        if (a0 >= 0x10000000u)
            break;
        if ((a0 & ~0xFFFu) != page) {
            page = a0 & ~0xFFFu;
            page_ok = OSEffectiveToPhysical(page) != 0;
        }
        if (!page_ok || *(volatile uint32_t *) a0 != orig[0])
            continue;
        uint32_t hits = 0;
        for (uint32_t i = 0; i < k; i++) {
            uint32_t a = base + addr[i];
            if (a < 0x10000000u && OSEffectiveToPhysical(a & ~0xFFFu) && *(volatile uint32_t *) a == orig[i])
                hits++;
        }
        if (hits > sFoundHits) {
            sFoundHits = hits;
            sFoundBase = base;
            if (hits == k)
                break;
        }
    }
}

static int wait_for_code(int argc, const char **argv) {
    (void) argc;
    (void) argv;
    for (uint32_t i = 0; i < 5000u && !sWaitStop && !code_ready(); i++) {
        OSSleepTicks(OSMillisecondsToTicks(2));
        sWaitedMs += 2;
    }
    if (!sWaitStop && !code_ready())
        find_code(sWaitTid);
    if (!sWaitStop)
        apply_patch(sWaitTid);
    sWaitRunning = 0;
    return 0;
}

static void stop_waiting(void) {
    if (sWaitRunning) {
        sWaitStop = 1;
        int r;
        OSJoinThread(&sWaitThread, &r);
    }
    sWaitRunning = 0;
    sWaitStop = 0;
}

ON_APPLICATION_START() {
    stop_waiting();
    game_unhook_all(NULL);          /* (nothing left from an earlier start, normally) */
    uint64_t tid = OSGetTitleID();
    if (!is_smash(tid))
        return;
    /* (2.3.5) which of the game's code area is mapped right now (for the report) */
    uint32_t k = 0;
    for (uint32_t a = 0x01000000u; a < 0x10000000u && k + 1 < sizeof(sMemMap); a += 0x00200000u)
        sMemMap[k++] = OSEffectiveToPhysical(a) ? 'X' : OSIsAddressValid(a) ? 'v' : '.';
    sMemMap[k] = 0;
    k = 0;
    for (uint32_t a = 0x10000000u; a < 0x50000000u && k + 1 < sizeof(sDataMap); a += 0x01000000u)
        sDataMap[k++] = OSEffectiveToPhysical(a) ? 'X' : OSIsAddressValid(a) ? 'v' : '.';
    sDataMap[k] = 0;
    sFoundBase = sFoundHits = sFoundTried = 0;
    sWaitedMs = 0;
    if (code_ready()) {
        apply_patch(tid);
        return;
    }
    /* the game's code isn't mapped yet at this point: wait for it on a thread */
    sWaitTid = tid;
    sWaitStop = 0;
    if (OSCreateThread(&sWaitThread, wait_for_code, 0, NULL, sWaitStack + sizeof(sWaitStack), sizeof(sWaitStack), 16,
                       OS_THREAD_ATTRIB_AFFINITY_ANY)) {
        sWaitRunning = 1;
        OSResumeThread(&sWaitThread);
    } else {
        apply_patch(tid);           /* no thread: try now (refuses cleanly, with the report) */
    }
}

/* (2.3) the game has ended: its hooks go. FunctionPatcher patches an address in every title loaded after (its
 * VIA_ADDRESS patches are re-applied at each application start and RPL load, whatever is at that address now), so
 * they must not outlive Smash 4: the next title at 0x02000000 is never patched, and Smash 4's next start adds them
 * again. (Not at ON_RELEASE_FOREGROUND: the HOME menu leaves the game running, hooked.) */
ON_APPLICATION_ENDS() {
    stop_waiting();
    game_unhook_all(NULL);
    /* (2.3.3) and the game's own words back: the system may keep the game's code loaded for its next start (Smash 4
     * restarts itself at boot), which 2.3 - 2.3.2 then refused as "not v288's" */
    if (sRestore) {
        s4ct_env env = {game_read, game_mapped, game_write, NULL, NULL, NULL, NULL};
        s4ct_restore(sRestore, sRestoreCount, &env);
        free(sRestore);
        sRestore = NULL;
        sRestoreCount = 0;
    }
}
