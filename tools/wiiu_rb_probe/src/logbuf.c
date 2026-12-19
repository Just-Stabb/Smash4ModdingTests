#include "logbuf.h"

#include <coreinit/mutex.h>
#include <coreinit/thread.h>
#include <coreinit/time.h>

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* v0.2: the card is written only while the game neither loads nor starts (the gate, main.c), in 64 KiB writes, and flushed
 * every 10 s (rb_probe.log every second, and on rbp_log_sync); a ring more than half full is written anyway, so nothing is
 * dropped for the gate. v0.1 wrote every 100 ms and flushed every second whatever the game did. */
static const char *NAMES[RBP_LOG_FILES] = {"rb_probe.log", "rb_checksums.log", "rb_frames.csv"};
static const uint32_t RING[RBP_LOG_FILES] = {512u * 1024u, 2u * 1024u * 1024u, 1024u * 1024u};
#define CHUNK (64u * 1024u)

typedef struct {
    char *buf;
    uint32_t size, head, tail;   /* written by rbp_log at head, read by the writer at tail */
    FILE *f;
    char *vbuf;
} ring_t;

static ring_t sRing[RBP_LOG_FILES];
static OSMutex sMutex;
static OSThread sThread __attribute__((aligned(16)));
static uint8_t sStack[0x4000] __attribute__((aligned(16)));
static volatile int sRun = 0, sOpen = 0;
static volatile uint32_t sDropped = 0;
static char sChunk[CHUNK];
static int (*sGate)(void) = NULL;
static volatile int sSyncAsk = 0;   /* rbp_log_sync: write and flush rb_probe.log now, whatever the gate */
static OSTime sStart = 0;
/* the writer's own cost: how many writes, their bytes, the longest one; writes the gate held back */
static uint32_t sWrites = 0, sHeld = 0, sForced = 0;
static uint64_t sBytes = 0, sWriteUs = 0;
static uint32_t sLongestUs = 0;

static uint32_t used(const ring_t *r) {
    return r->head - r->tail;
}

/* everything pending in one file, written without holding the lock */
static void drain(ring_t *r) {
    for (;;) {
        OSLockMutex(&sMutex);
        uint32_t n = used(r);
        if (n > CHUNK)
            n = CHUNK;
        for (uint32_t i = 0; i < n; i++)
            sChunk[i] = r->buf[(r->tail + i) % r->size];
        r->tail += n;
        OSUnlockMutex(&sMutex);
        if (!n)
            return;
        if (r->f) {
            OSTime t0 = OSGetSystemTime();
            fwrite(sChunk, 1, n, r->f);
            uint32_t us = (uint32_t) OSTicksToMicroseconds(OSGetSystemTime() - t0);
            sWrites++;
            sBytes += n;
            sWriteUs += us;
            if (us > sLongestUs)
                sLongestUs = us;
        }
    }
}

static int writer(int argc, const char **argv) {
    (void) argc;
    (void) argv;
    uint32_t ticks = 0, sinceFlush = 0;
    int dirty = 0;
    while (sRun) {
        OSSleepTicks(OSMillisecondsToTicks(sSyncAsk ? 10 : 100));
        ticks++;
        sinceFlush++;
        if (sSyncAsk) {
            drain(&sRing[RBP_LOG_PROBE]);
            if (sRing[RBP_LOG_PROBE].f)
                fflush(sRing[RBP_LOG_PROBE].f);
            sSyncAsk = 0;
        }
        const int open = !sGate || sGate();
        for (int i = 0; i < RBP_LOG_FILES; i++) {
            ring_t *r = &sRing[i];
            uint32_t u = used(r);
            if (!u)
                continue;
            /* while the gate is shut, a ring waits until half full */
            if (!open && u < r->size / 2) {
                if (ticks % 10 == 0)
                    sHeld++;
                continue;
            }
            if (!open)
                sForced++;
            drain(r);
            dirty = 1;
        }
        /* rb_probe.log (a few lines a second at most) every second, the others every 10 s */
        if (dirty && open && sinceFlush % 10 == 0 && sRing[RBP_LOG_PROBE].f)
            fflush(sRing[RBP_LOG_PROBE].f);
        if (dirty && open && sinceFlush >= 100) {
            for (int i = 0; i < RBP_LOG_FILES; i++)
                if (sRing[i].f)
                    fflush(sRing[i].f);
            sinceFlush = 0;
            dirty = 0;
        }
    }
    for (int i = 0; i < RBP_LOG_FILES; i++)
        drain(&sRing[i]);
    return 0;
}

int rbp_log_open(const char *dir) {
    if (sOpen)
        return 1;
    OSInitMutex(&sMutex);
    sStart = OSGetSystemTime();
    sWrites = sHeld = sForced = 0;
    sBytes = sWriteUs = 0;
    sLongestUs = 0;
    char path[160];
    for (int i = 0; i < RBP_LOG_FILES; i++) {
        snprintf(path, sizeof(path), "%s/%s", dir, NAMES[i]);
        sRing[i].f = fopen(path, "w");
        sRing[i].size = RING[i];
        sRing[i].buf = (char *) malloc(RING[i]);
        sRing[i].vbuf = (char *) malloc(CHUNK);
        sRing[i].head = sRing[i].tail = 0;
        if (!sRing[i].f || !sRing[i].buf || !sRing[i].vbuf) {
            for (int k = 0; k <= i; k++) {
                if (sRing[k].f)
                    fclose(sRing[k].f);
                free(sRing[k].buf);
                free(sRing[k].vbuf);
                sRing[k].f = NULL;
                sRing[k].buf = sRing[k].vbuf = NULL;
            }
            return 0;
        }
        setvbuf(sRing[i].f, sRing[i].vbuf, _IOFBF, CHUNK);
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

void rbp_log_sync(uint32_t timeout_ms) {
    if (!sOpen)
        return;
    sSyncAsk = 1;
    for (uint32_t t = 0; sSyncAsk && t < timeout_ms; t += 10)
        OSSleepTicks(OSMillisecondsToTicks(10));
}

void rbp_log_set_gate(int (*gate)(void)) {
    sGate = gate;
}

double rbp_log_uptime_s(void) {
    return sStart ? (double) OSTicksToMicroseconds(OSGetSystemTime() - sStart) / 1e6 : 0.0;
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
    if (used(r) + (uint32_t) n <= r->size) {
        for (int i = 0; i < n; i++)
            r->buf[(r->head + (uint32_t) i) % r->size] = line[i];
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
    rbp_log(RBP_LOG_PROBE, "[log] the SD card: %u writes, %llu KiB, %.1f ms in all, the longest %.1f ms; held back while the game "
            "loaded or stalled: %u ring-seconds, written anyway (a ring half full) %u times; %u lines dropped (no room)",
            (unsigned) sWrites, (unsigned long long) (sBytes / 1024), (double) sWriteUs / 1000.0, (double) sLongestUs / 1000.0,
            (unsigned) sHeld, (unsigned) sForced, (unsigned) sDropped);
    sRun = 0;
    int r;
    OSJoinThread(&sThread, &r);
    for (int i = 0; i < RBP_LOG_FILES; i++) {
        if (sRing[i].f)
            fclose(sRing[i].f);
        free(sRing[i].buf);
        free(sRing[i].vbuf);
        sRing[i].f = NULL;
        sRing[i].buf = sRing[i].vbuf = NULL;
    }
    sOpen = 0;
}
