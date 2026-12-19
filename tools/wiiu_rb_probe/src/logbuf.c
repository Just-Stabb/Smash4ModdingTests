#include "logbuf.h"

#include <coreinit/mutex.h>
#include <coreinit/thread.h>
#include <coreinit/time.h>

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define RING (1024u * 1024u)
static const char *NAMES[RBP_LOG_FILES] = {"rb_probe.log", "rb_checksums.log", "rb_frames.csv"};

typedef struct {
    char *buf;
    uint32_t head, tail;   /* written by rbp_log at head, read by the writer at tail */
    FILE *f;
} ring_t;

static ring_t sRing[RBP_LOG_FILES];
static OSMutex sMutex;
static OSThread sThread __attribute__((aligned(16)));
static uint8_t sStack[0x4000] __attribute__((aligned(16)));
static volatile int sRun = 0, sOpen = 0;
static volatile uint32_t sDropped = 0;
static char sChunk[64 * 1024];

static uint32_t used(const ring_t *r) {
    return r->head - r->tail;
}

/* everything pending in one file, written without holding the lock */
static void drain(ring_t *r) {
    for (;;) {
        OSLockMutex(&sMutex);
        uint32_t n = used(r);
        if (n > sizeof(sChunk))
            n = sizeof(sChunk);
        for (uint32_t i = 0; i < n; i++)
            sChunk[i] = r->buf[(r->tail + i) % RING];
        r->tail += n;
        OSUnlockMutex(&sMutex);
        if (!n)
            return;
        if (r->f)
            fwrite(sChunk, 1, n, r->f);
    }
}

static int writer(int argc, const char **argv) {
    (void) argc;
    (void) argv;
    uint32_t ticks = 0;
    while (sRun) {
        OSSleepTicks(OSMillisecondsToTicks(100));
        for (int i = 0; i < RBP_LOG_FILES; i++)
            drain(&sRing[i]);
        if (++ticks % 10 == 0)
            for (int i = 0; i < RBP_LOG_FILES; i++)
                if (sRing[i].f)
                    fflush(sRing[i].f);
    }
    for (int i = 0; i < RBP_LOG_FILES; i++)
        drain(&sRing[i]);
    return 0;
}

int rbp_log_open(const char *dir) {
    if (sOpen)
        return 1;
    OSInitMutex(&sMutex);
    char path[160];
    for (int i = 0; i < RBP_LOG_FILES; i++) {
        snprintf(path, sizeof(path), "%s/%s", dir, NAMES[i]);
        sRing[i].f = fopen(path, "w");
        sRing[i].buf = (char *) malloc(RING);
        sRing[i].head = sRing[i].tail = 0;
        if (!sRing[i].f || !sRing[i].buf) {
            for (int k = 0; k <= i; k++) {
                if (sRing[k].f)
                    fclose(sRing[k].f);
                free(sRing[k].buf);
                sRing[k].f = NULL;
                sRing[k].buf = NULL;
            }
            return 0;
        }
    }
    sRun = 1;
    /* core 2, a low priority: away from the game's main thread (core 1) */
    if (!OSCreateThread(&sThread, writer, 0, NULL, sStack + sizeof(sStack), sizeof(sStack), 28,
                        OS_THREAD_ATTRIB_AFFINITY_CPU2)) {
        sRun = 0;
        return 0;
    }
    OSSetThreadName(&sThread, "rb_probe log writer");
    OSResumeThread(&sThread);
    sOpen = 1;
    return 1;
}

void rbp_log(int file, const char *fmt, ...) {
    if (!sOpen || file < 0 || file >= RBP_LOG_FILES)
        return;
    char line[2560];
    va_list ap;
    va_start(ap, fmt);
    int n = vsnprintf(line, sizeof(line) - 1, fmt, ap);
    va_end(ap);
    if (n <= 0)
        return;
    if ((uint32_t) n > sizeof(line) - 2)
        n = (int) sizeof(line) - 2;
    line[n++] = '\n';
    ring_t *r = &sRing[file];
    OSLockMutex(&sMutex);
    if (used(r) + (uint32_t) n <= RING) {
        for (int i = 0; i < n; i++)
            r->buf[(r->head + (uint32_t) i) % RING] = line[i];
        r->head += (uint32_t) n;
    } else {
        sDropped++;
    }
    OSUnlockMutex(&sMutex);
}

uint32_t rbp_log_dropped(void) {
    return sDropped;
}

void rbp_log_close(void) {
    if (!sOpen)
        return;
    if (sDropped)
        rbp_log(RBP_LOG_PROBE, "[log] %u lines didn't fit in memory and were dropped", (unsigned) sDropped);
    sRun = 0;
    int r;
    OSJoinThread(&sThread, &r);
    for (int i = 0; i < RBP_LOG_FILES; i++) {
        if (sRing[i].f)
            fclose(sRing[i].f);
        free(sRing[i].buf);
        sRing[i].f = NULL;
        sRing[i].buf = NULL;
    }
    sOpen = 0;
}
