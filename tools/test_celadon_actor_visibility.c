#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include "pk_scenery_native_roof_actor_profiles.h"
#include "pk_wide_voxel.h"

static void testCeladonRoofActorFace(void) {
    const uint32_t actorCore=0xffd477bfu;
    const uint32_t actorRim=voxelCeladonRoofActorFace(actorCore,true);
    const uint32_t actorFace=voxelCeladonRoofActorFace(actorCore,false);
    /* The core retains its native face color; only the outline gets dark ink. */
    assert(actorFace==actorCore);
    assert(actorRim==0xff28241du);
    assert((actorRim&0xff000000u)==(actorCore&0xff000000u));
}

static void testForegroundRoofLip(void) {
    enum { SIDE=64, FIRST_ROW=12, COVERAGE_X=16, COVERAGE_Y=12 };
    uint32_t out[SIDE*SIDE], depth[SIDE*SIDE], texture[SIDE*SIDE];
    uint8_t rises[16]={0};
    const uint32_t roof=0xff667744u, actor=0xffddbb99u, ground=0xffd8ae6cu;
    struct VoxelActorCoverage coverage={
        .x=COVERAGE_X,.y=COVERAGE_Y,.foregroundOcclusionRows=4
    };
    struct VoxelView view={
        .out=out,.depth=depth,.texture=texture,.width=SIDE,.height=SIDE,
        .centreX=16,.centreY=16,.left=0,.top=0,.cols=4,.rows=4,.stride=SIDE,
        .rises=rises,.actorCoverage=&coverage
    };
    for (int i=0;i<SIDE*SIDE;++i) {
        out[i]=roof;
        depth[i]=0x123400u;
        texture[i]=ground;
    }

    /* Simulate a continuous roof over the complete sprite. The top 28 source
     * rows remain readable; the roof keeps its last four rows in front. */
    for (int row=0;row<VOXEL_NATIVE_ACTOR_SPRITE_HEIGHT;++row) {
        const int screenY=FIRST_ROW+row;
        for (int col=0;col<VOXEL_NATIVE_ACTOR_SPRITE_WIDTH;++col) {
            const int screenX=COVERAGE_X+col;
            const unsigned maskX=(unsigned)(screenX-coverage.x);
            const unsigned maskY=(unsigned)(screenY-coverage.y);
            coverage.pixels[maskY][maskX]=1;
            const bool rim=col==0 || col==VOXEL_NATIVE_ACTOR_SPRITE_WIDTH-1 ||
                           row==0 || row==VOXEL_NATIVE_ACTOR_SPRITE_HEIGHT-1;
            const uint32_t face=voxelCeladonRoofActorFace(actor,rim);
            if (voxelRoofActorPixelRestorable(&view,screenX,screenY,row))
                voxelRestoreNativeActorPixel(&view,screenX,screenY,face);
            const int at=screenY*SIDE+screenX;
            const uint32_t expected=row<VOXEL_NATIVE_ACTOR_SPRITE_HEIGHT-4
                ? (rim ? 0xff28241du : actor) : roof;
            assert(out[at]==expected);
            assert(depth[at]==0x123400u);
        }
    }

    /* A roof-mask miss never restores over ordinary scene pixels. */
    const int uncoveredX=COVERAGE_X+VOXEL_NATIVE_ACTOR_SPRITE_WIDTH+1;
    const int uncoveredY=FIRST_ROW+VOXEL_NATIVE_ACTOR_SPRITE_HEIGHT-1;
    assert(!voxelRoofActorPixelRestorable(&view,uncoveredX,uncoveredY,
                                         VOXEL_NATIVE_ACTOR_SPRITE_HEIGHT-1));
    out[uncoveredY*SIDE+uncoveredX]=0;
    depth[uncoveredY*SIDE+uncoveredX]=0;
    voxelSpritePixel(&view,uncoveredX,uncoveredY,20,0,actor);
    assert(out[uncoveredY*SIDE+uncoveredX]==actor);
    assert(depth[uncoveredY*SIDE+uncoveredX] != 0);

    /* Ground texture remains untouched; no pavement ellipse is copied over
     * the roof, including in a winter palette. */
    for (int i=0;i<SIDE*SIDE;++i) assert(texture[i]==ground);

    /* A non-Celadon roof profile has no lip cutoff and retains prior behavior. */
    coverage.foregroundOcclusionRows=0;
    for (int row=0;row<VOXEL_NATIVE_ACTOR_SPRITE_HEIGHT;++row) {
        const int screenX=COVERAGE_X, screenY=FIRST_ROW+row, at=screenY*SIDE+screenX;
        out[at]=roof;
        assert(voxelRoofActorPixelRestorable(&view,screenX,screenY,row));
        voxelRestoreNativeActorPixel(&view,screenX,screenY,actor);
        assert(out[at]==actor);
        assert(depth[at]==0x123400u);
    }

    /* Pixels outside the registered roof mask are never restored by this path. */
    coverage.pixels[0][0]=0;
    assert(!voxelRoofActorPixelRestorable(&view,COVERAGE_X,COVERAGE_Y,0));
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
    assert(profile->foregroundOcclusionRows==4);
    profile = nativeRoofActorRevealProfile(petalburg, 13, 13);
    assert(profile->foregroundOcclusionRows==0);
    assert(!nativeRoofActorRevealProfile(0,51,13));
    testCeladonRoofActorFace();
    testForegroundRoofLip();
    return 0;
}
