/* Lets one Java program see another time of day. Loaded with LD_PRELOAD into the test program only.
 * The offset in seconds is the first 8 bytes of the file named in TEST_CLOCK_FILE. The test writes it, this library adds it.
 * Only the calendar clock is changed. The clocks for waiting run on as usual, and so does every other program on the computer.
 *     gcc -shared -fPIC -O2 -o set-clock.so set-clock.c -ldl                                                                     */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <fcntl.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/time.h>
#include <time.h>
#include <unistd.h>

static const volatile long long none = 0, *offset = &none;
static int (*real_clock_gettime)(clockid_t, struct timespec *);

__attribute__((constructor)) static void start(void) {
    real_clock_gettime = (int (*)(clockid_t, struct timespec *)) dlsym(RTLD_NEXT, "clock_gettime");
    const char *file = getenv("TEST_CLOCK_FILE"), *only = getenv("TEST_CLOCK_ONLY");
    char line[65536]; int c = open("/proc/self/cmdline", O_RDONLY); ssize_t n = c < 0 ? 0 : read(c, line, sizeof line - 1); if (c >= 0) close(c);
    for (ssize_t i = 0; i < n; i++) if (!line[i]) line[i] = ' ';
    line[n > 0 ? n : 0] = 0;
    if (!file || (only && !strstr(line, only))) return;                     /* every other program keeps the real time */
    int f = open(file, O_RDONLY); if (f < 0) return;
    void *m = mmap(NULL, 8, PROT_READ, MAP_SHARED, f, 0); close(f);
    if (m != MAP_FAILED) offset = m;
}
int clock_gettime(clockid_t id, struct timespec *t) {
    if (!real_clock_gettime) real_clock_gettime = (int (*)(clockid_t, struct timespec *)) dlsym(RTLD_NEXT, "clock_gettime");
    int r = real_clock_gettime(id, t);
    if (r == 0 && (id == CLOCK_REALTIME || id == CLOCK_REALTIME_COARSE)) t->tv_sec += *offset;
    return r;
}
int gettimeofday(struct timeval *restrict t, void *restrict z) { struct timespec s; int r = clock_gettime(CLOCK_REALTIME, &s); (void) z; t->tv_sec = s.tv_sec; t->tv_usec = s.tv_nsec / 1000; return r; }
time_t time(time_t *t) { struct timespec s; clock_gettime(CLOCK_REALTIME, &s); if (t) *t = s.tv_sec; return s.tv_sec; }
