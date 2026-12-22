/* Link against the portable pk_api. Use an empty working directory per run. */
#include <mgba/core/core.h>
#include "pk_api.h"
#include "pk_wide.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

extern struct mCore *pkMainCore(void);
uint64_t route_millis = 1000;
static uint32_t output[384 * 216];

static unsigned keys(int i, int johto, int extended) {
    if (i < 500) return 0;
    int stop = johto ? 9500 : extended ? 26400 : 5700;
    if (i < stop) return i % 29 < 10 ? (i < 650 ? 8 : 1) : 0;
    if (i < stop + (johto ? 300 : 400)) return i % 20 < 5 ? 2 : 0;
    if (!johto) {
        static const unsigned walk[] = {128, 16, 64, 32};
        return walk[i % 600 / 150];
    }
    if (i < 15000) {
        static const unsigned room[] = {32, 128, 16, 128};
        return room[i % 720 / 180];
    }
    if (i < 15084) return 64;
    if (i < 15220) return 128;
    if (i < 17900) return i % 29 < 10 ? 1 : 0;
    if (i < 18100) return i % 20 < 5 ? 2 : 0;
    if (i < 18136) return 32;
    if (i < 18270) return 128;
    if (i < 18336) return 32;
    if (i < 18500) return 128;
    if (i < 18536) return 16;
    return i < 18800 ? 128 : 0;
}

static uint32_t fingerprint(const uint32_t *pixels, int count) {
    uint32_t h = 0;
    for (int i = 0; i < count; ++i) h = h * 31 + pixels[i];
    return h;
}

int main(int argc, char **argv) {
    if (argc < 5 || argc > 6) return 2;
    unsigned crc = strtoul(argv[2], NULL, 16);
    int mode = atoi(argv[3]);
    int johto = !strcmp(argv[4], "johto"), extended = !strcmp(argv[4], "extended");
    if (!johto && !extended && strcmp(argv[4], "short")) return 2;
    if (mode != 0 && mode != 3 && mode != 4) return 2;
    FILE *log = fopen("frames.csv", "wx");
    if (!log || !pk_api_init(argv[1], NULL)) return 3;
    pkMainCore()->rtc.override = RTC_FIXED;
    pkMainCore()->rtc.value = 1797876000000LL;
    if (crc == 0x5e704d77) {
        /* The private, ROM-derived row is supplied at runtime. */
        FILE *file = argc == 6 ? fopen(argv[5], "r") : NULL;
        unsigned base;
        int32_t row[1024];
        int count = 0;
        if (!file || fscanf(file, "%x [", &base) != 1 || base != 0xdd88761c) return 4;
        while (count < 1024 && fscanf(file, " %d,", &row[count]) == 1) ++count;
        fclose(file);
        if (!pk_wide_add_derived(crc, base, row, count)) return 4;
    }
    pk_wide_configure(crc);
    pk_wide_voxel(mode != 0);
    int w = pk_api_video_width(), h = pk_api_video_height();
    struct PkWideView view = {(w-384)/2, (h-216)/2, 384, 216};
    int length = johto ? 19800 : extended ? 33000 : 12000;
    for (int i = 0; i < length; ++i) {
        route_millis = 1000 + (uint64_t)i * 1000 / 60;
        pk_api_set_keys(keys(i, johto, extended));
        pk_api_run_frame();
        if (i % 15) continue;
        const uint32_t *frame = pk_api_video();
        uint32_t native = fingerprint(frame, w*h);
        int scene = pk_wide_view(pkMainCore(), frame, output, view, NULL);
        if (fprintf(log, "%d,%u,%d,%u\n", i, native, scene, fingerprint(output, 384*216)) < 0) return 5;
    }
    pk_api_deinit();
    return fclose(log) != 0;
}
