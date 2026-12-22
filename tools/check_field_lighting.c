/* Compile against app/src/main/cpp after applying the Android patch series. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
struct VoxelView { int width,height,centreY,top; uint32_t *depth,*out; };
static struct { int outdoor,nativeWeather; } voxelClimate;
#define VOXEL_SOURCE_MAX 1024
static uint32_t voxelShade(uint32_t c,unsigned strength) { return c*strength/256; }
static uint32_t climateMix(uint32_t c,uint32_t sky,unsigned f) { (void)sky; return c+f; }
#include "pk_field_lighting.h"
int main(void) {
    uint32_t depth[]={0,UINT32_MAX,512,9*512,512,512+511,512,512,512};
    uint32_t out[9];
    struct VoxelView v={3,3,40,0,depth,out};
    for(int i=0;i<9;i++) out[i]=256;
    voxelClimate.nativeWeather=1;
    voxelFieldLighting(&v);
    for(int i=0;i<9;i++) assert(out[i]==256);
    voxelClimate.nativeWeather=0;
    voxelFieldLighting(&v);
    assert(out[4]==(pk_sculpt_enabled()?247:238));
    assert(out[0]==256 && out[1]==256 && out[5]==256);
    voxelClimate.outdoor=1;
    voxelFieldLighting(&v);
    assert(out[2]==256+(pk_sculpt_enabled()?24:34));
    assert(out[0]==256 && out[1]==256);
    // An isolated high pixel must not project through a protected diagonal.
    voxelClimate.outdoor=0;
    depth[0]=9*512;
    depth[4]=UINT32_MAX;
    out[8]=256;
    voxelFieldLighting(&v);
    assert(out[8]==256);
    depth[4]=9*512;
    voxelFieldLighting(&v);
    assert(out[8]==(pk_sculpt_enabled()?250:244));
    puts("field lighting checks passed");
}
