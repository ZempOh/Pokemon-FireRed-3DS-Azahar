/* Standalone host checks for the same CPU sampler linked into the app. */
#include <assert.h>
#include "pk_motion_rig.h"
int main(void) {
    assert(PD_RIG_FPS==30);
    assert(pdAngleDelta(32765,-32765)==6);
    assert(pdAngleDelta(-32765,32765)==-6);
    const int16_t keys[][3]={{0,0,0},{300,100,50},{32767,200,0}};
    struct PdJoint mid=pdPoseSample(keys,3,50,3,0,1,16);
    assert(mid.turn==150 && mid.lift==50 && mid.reach==25);
    struct PdJoint jump=pdPoseSample(keys,3,150,3,0,1,16);
    assert(jump.turn==300 && jump.lift==100 && jump.reach==50);
    assert(pdPoseSample(keys,3,300,3,1,1,16).turn==300);
    assert(pdPoseSample(keys,3,555,3,0,0,16).turn==32767);
    const int16_t teleport[][3]={{20,0,0},{90,4100,1000}};
    assert(pdPoseSample(teleport,2,50,3,0,0,16).turn==20);
    assert(!pdMotionKind(0,0,0,0));
    for(unsigned i=0;i<sizeof(pdMotionOwners)/sizeof(*pdMotionOwners);i++){
        const struct PdMotionOwner row=pdMotionOwners[i];
        assert(pdMotionKind(i+1,row.crc,row.images,row.local)==row.kind);
        assert(!pdMotionKind(i+1,row.crc^1u,row.images,row.local));
        assert(!pdMotionKind(i+1,row.crc,row.images^1u,row.local));
        assert(!pdMotionKind(i+1,row.crc,row.images,row.local+1u));
    }
    return 0;
}
