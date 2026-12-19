/* A thread's core time (the time it ran on a core), from the counters the system keeps in its OSThread.
 *
 * v0.1 read OSThread::coreTimeConsumedNs (wut's +0x600): it stayed 0 on the console for every thread, all run long, so no
 * core time was measured and no [threads] line was written (a line needed a non-zero earlier value). The system's own
 * counters are in the thread's saved context instead: OSContext::coretime[3] (one per core, added to when the thread is
 * switched out) and OSContext::starttime (when it was last switched in); wut's +0x2E0 / +0x2F8. Their unit isn't documented,
 * so a calibration finds which counter moves while a thread spins, and in what unit, before any of them is used. */
#ifndef RBP_CORETIME_H
#define RBP_CORETIME_H

#include <coreinit/thread.h>
#include <stdint.h>

/* Spins this thread for 30 ms twice and logs what each counter did ([coretime] lines). Run on a thread of its own (the
 * bench's), never on the game's. Until it has run, the core times are 0. */
void rbp_ct_calibrate(void);
/* 1 when a counter was found; then rbp_ct_us gives the thread's core time so far in us. self: t is the calling thread (its
 * time since its last switch-in is added, when the context's start time was found to count) */
int rbp_ct_ok(void);
uint64_t rbp_ct_us(OSThread *t, int self);
/* the core a thread last ran on (its context's UPIR), or -1 */
int rbp_ct_core(OSThread *t);
/* the timebase, read directly */
uint64_t rbp_tb(void);

#endif
