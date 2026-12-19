/* Log lines kept in memory by the game's thread and written to the SD card by a thread of their own, so the game's frame
 * never waits for the card. A line that doesn't fit is dropped and counted (the count is written at the end). */
#ifndef RBP_LOGBUF_H
#define RBP_LOGBUF_H

#include <stdint.h>

#define RBP_LOG_PROBE 0      /* rb_probe.log: what happened, the timings */
#define RBP_LOG_SUMS 1       /* rb_checksums.log: G / V lines in the Cemu probe's format */
#define RBP_LOG_FRAMES_CSV 2 /* rb_frames.csv: one line a main-loop pass in a battle */
#define RBP_LOG_FILES 3

int rbp_log_open(const char *dir);   /* 1: the files are open and the writer runs */
void rbp_log(int file, const char *fmt, ...) __attribute__((format(printf, 2, 3)));
void rbp_log_close(void);            /* writes what is left and stops the writer */
uint32_t rbp_log_dropped(void);

#endif
