/* Link against the portable pk_api. Use an empty working directory per run. */
#include <mgba/core/core.h>
#include "pk_api.h"
#include "pk_wide.h"
#include "pk_miniature.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

extern struct mCore *pkMainCore(void);
uint64_t route_millis = 1000;
static uint32_t output[384 * 216];

// Exercise the same tile handoff used by the Android renderer.
static uint32_t actors[4 * (2 + 160 * 180)];

static unsigned keys(int i, int johto, int extended, int gba) {
    // Exit the starting house and settle in Pallet Town on the stock routes.
    if (i >= 12000 && !johto && !extended) {
        if (gba) return i < 12036 ? 16 : i < 12300 ? 128 : 0;
        if (i < 12035) return 32;
        if (i < 12160) return 128;
        if (i < 12181) return 16;
        if (i < 12400) return 128;
        if (i < 12455) return 32;
        return i < 12750 ? 128 : 0;
    }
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

// This tests the emulator's in-memory state, independently of Android save files.
// Compare all native pixels, including the first frame after loading.
static int check_state(int first, int pixels) {
    struct mCore *core = pkMainCore();
    size_t size = core->stateSize(core);
    const size_t bytes = (size_t)pixels * sizeof(uint32_t);
    enum { frames = 120 };
    void *saved = size ? malloc(size) : NULL;
    unsigned char *reference = calloc(frames, bytes);
    int ok = 0;
    if (!saved || !reference || !core->saveState(core, saved)) goto done;
    for (int pass = 0; pass < 2; ++pass) {
        if (pass && !core->loadState(core, saved)) goto done;
        for (int j = 0; j < frames; ++j) {
            route_millis = 1000 + (uint64_t)(first+j) * 1000 / 60;
            pk_api_set_keys(j < 40 ? 16 : j < 80 ? 32 : j < 90 ? 1 : 0);
            pk_api_run_frame();
            unsigned char *at = reference + j * bytes;
            if (!pass) memcpy(at, pk_api_video(), bytes);
            else if (memcmp(at, pk_api_video(), bytes)) {
                fprintf(stderr, "State mismatch at frame %d\n", j);
                goto done;
            }
        }
    }
    printf("RESTORED %d\n", frames);
    ok = 1;
done:
    free(reference);
    free(saved);
    return ok;
}

int main(int argc, char **argv) {
    int restore = argc > 1 && !strcmp(argv[argc-1], "--check-state");
    if (restore) --argc;
    int everyFrame = argc > 1 && !strcmp(argv[argc-1], "--every-frame");
    if (everyFrame) --argc;
    if (argc < 5 || argc > 6) return 2;
    unsigned crc = strtoul(argv[2], NULL, 16);
    int mode = atoi(argv[3]);
    int johto = !strcmp(argv[4], "johto"), extended = !strcmp(argv[4], "extended");
    int pallet = !strcmp(argv[4], "pallet");
    if (!johto && !extended && !pallet && strcmp(argv[4], "short")) return 2;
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
    // Match the Android field lookup. Map checks read this table separately
    // from the one used to reconstruct the expanded scene.
    int gba = pk_api_platform() == PK_API_PLATFORM_GBA;
    pk_field_configure(gba ? crc : 0);
    pk_wide_configure(crc);
    pk_wide_voxel(mode != 0);
    int w = pk_api_video_width(), h = pk_api_video_height();
    int vw = gba ? 384 : 320, vh = gba ? 216 : 180;
    struct PkWideView view = {(w-vw)/2, (h-vh)/2, vw, vh};
    int length = johto ? 19800 : extended ? 33000 : pallet ? 13200 : 12000;
    int actorFrames = 0, actorCount = 0;
    for (int i = 0; i < length; ++i) {
        route_millis = 1000 + (uint64_t)i * 1000 / 60;
        pk_api_set_keys(keys(i, johto, extended, gba));
        pk_api_run_frame();
        if (!everyFrame && i % 15) continue;
        const uint32_t *frame = pk_api_video();
        uint32_t native = fingerprint(frame, w*h);
        int scene = pk_wide_view(pkMainCore(), frame, output, view, NULL);
        int n = pk_mini_export(actors, sizeof actors, output, view.w, view.h);
        if (n < 0 || n > 4 || (mode == 0 && n)) return 6;
        actorFrames += n > 0;
        actorCount += n;
        if (fprintf(log, "%d,%u,%d,%u\n", i, native, scene, fingerprint(output, vw*vh)) < 0) return 5;
    }
    printf("TILES %d %d\n", actorFrames, actorCount);
    int restored = !restore || check_state(length, w*h);
    pk_api_deinit();
    if (!restored) {
        fclose(log);
        return 7;
    }
    return fclose(log) != 0;
}
