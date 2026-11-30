#include <assert.h>
#include <stddef.h>
#include "pk_scenery_native_roof_actor_profiles.h"

int main(void) {
    const uint32_t celadon = 0xcec21496u;
    const uint32_t petalburg = 0x263a1187u;
    const struct NativeRoofActorRevealProfile* profile;

    /* The recorded Celadon control starts at (51,14); one north step is (51,13). */
    profile = nativeRoofActorRevealProfile(celadon, 51, 13);
    assert(profile && profile->occlusionSilhouette);
    assert(nativeRoofActorRevealProfile(celadon, 48, 13));
    assert(nativeRoofActorRevealProfile(celadon, 52, 18));
    assert(nativeRoofActorRevealProfile(celadon, 51, 14));
    assert(!nativeRoofActorRevealProfile(celadon, 51, 12));
    assert(!nativeRoofActorRevealProfile(celadon, 51, 19));
    assert(!nativeRoofActorRevealProfile(celadon, 47, 14));
    assert(!nativeRoofActorRevealProfile(celadon, 53, 14));
    assert(!nativeRoofActorRevealProfile(0, 51, 13));

    /* Keep the existing Petalburg actor readability envelope unchanged. */
    profile = nativeRoofActorRevealProfile(petalburg, 13, 13);
    assert(profile && !profile->occlusionSilhouette);
    assert(nativeRoofActorRevealProfile(petalburg, 14, 19));
    assert(!nativeRoofActorRevealProfile(petalburg, 12, 13));
    assert(!nativeRoofActorRevealProfile(petalburg, 13, 20));
    return 0;
}
