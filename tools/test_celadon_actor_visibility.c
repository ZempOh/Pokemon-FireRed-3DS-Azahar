#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include "pk_scenery_native_roof_actor_profiles.h"
#include "pk_wide_voxel.h"

static void testCeladonGroundContactPatch(void) {
    enum { SIDE=64 };
    uint32_t out[SIDE*SIDE], depth[SIDE*SIDE], texture[SIDE*SIDE];
    uint8_t rises[16]={0};
    const uint32_t roof=0xff885522u, ground=0xffaabbddu;
    for (int i=0;i<SIDE*SIDE;++i) { out[i]=roof; depth[i]=0x123400u; texture[i]=ground; }
    struct VoxelActorCoverage coverage={
        .x=16,.y=20,.groundPatch=true,.groundPatchRadiusX=2,
        .groundPatchRadiusY=2,.groundPatchForward=0
    };
    struct VoxelView view={
        .out=out,.depth=depth,.texture=texture,.width=SIDE,.height=SIDE,
        .centreX=16,.centreY=16,.left=0,.top=0,.cols=4,.rows=4,.stride=SIDE,
        .rises=rises,.actorCoverage=&coverage
    };
    const int sx=voxelX(&view,16,20), sy=voxelY(&view,20,voxelRiseAt(&view,16,20));
    const int at=sy*SIDE+sx;
    const unsigned col=(unsigned)(sx-coverage.x), row=(unsigned)(sy-coverage.y);
    assert(col<VOXEL_OCCLUDED_ACTOR_WIDTH && row<VOXEL_OCCLUDED_ACTOR_HEIGHT);
    coverage.pixels[row][col]=1; /* a roof actually covers this path sample */
    assert(voxelRestoreActorGroundPatch(&view,16,20)>0);
    assert(out[at]==ground);
    assert(depth[at]==0x123400u); /* preserve normal scene depth ordering */

    coverage.pixels[row][col]=0;
    out[at]=roof;
    assert(voxelRestoreActorGroundPatch(&view,16,20)==0);
    assert(out[at]==roof); /* never cut an opening where no roof occludes */
}

int main(void) {
    /* A 32x40 mask is only storage; the live OAM player remains 16x32. */
    assert(voxelNativeActorSpriteSizeMatches(16, 32));
    assert(!voxelNativeActorSpriteSizeMatches(32, 40));
    assert(VOXEL_OCCLUDED_ACTOR_WIDTH == 32 && VOXEL_OCCLUDED_ACTOR_HEIGHT == 40);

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
    profile = nativeRoofActorRevealProfile(celadon, 51, 13);
    assert(profile->groundPatch && profile->groundPatchRadiusX==11 &&
           profile->groundPatchRadiusY==5 && profile->groundPatchForward==1);
    profile = nativeRoofActorRevealProfile(petalburg, 13, 13);
    assert(!profile->groundPatch);
    testCeladonGroundContactPatch();
    return 0;
}
