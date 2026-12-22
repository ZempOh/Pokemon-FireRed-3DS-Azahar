/* Test-only clock for field effects. Do not use this target for timing measurements. */
#pragma once
#ifdef _WIN32
#include <winsock2.h>
#include <windows.h>
#undef near
#undef far
#endif
#include <time.h>
#include <stdint.h>
extern uint64_t route_millis;
static inline int route_clock(int id, struct timespec *ts) {
    (void)id;
    ts->tv_sec = (time_t)(route_millis / 1000);
    ts->tv_nsec = (long)(route_millis % 1000) * 1000000L;
    return 0;
}
#define clock_gettime(id, ts) route_clock((id), (ts))
#define time(dest) ((time_t)1797876000)
