#define _POSIX_C_SOURCE 200809L
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "pk_wide_voxel.h"
#include "pk_wide_solid.h"
#include "pk_wide_props.h"
#include "pk_wide_buildings.h"
#include "pk_scenery_candidates.h"
#include "pk_scenery_object_profiles.h"
#include "pk_scenery_tree_profiles.h"
#include "pk_scenery_tall_tree_profiles.h"
#include "pk_scenery_ui.h"
#include "pk_scenery_sun.h"
#define MAP_OFFSET 7
#include "pk_adventure_visitor.h"

static void testSmallFixtures(void) {
    int metal=scenerySmallFixture(scenerySmallFixtureGroup(0xdd88761c,0x082d4a94,0x082d4aac),0x284);
    int wood=scenerySmallFixture(scenerySmallFixtureGroup(0xdd88761c,0x082d4a94,0x082d4dc4),0xea);
    assert(metal>=0 && wood>=0);
    assert(scenerySmallFixture(scenerySmallFixtureGroup(0x25c3d89f,0x082d4a94,0x082d4aac),0xe6)>=0);
    const struct SceneryGroundProp* grass=sceneryGroundProp(0xdd88761c,0x082d4a94,0,13);
    assert(grass && grass->kind==1 && grass->ground==17);
    const uint16_t* gate=scenerySecondaryLandMask(0xdd88761c,0x082d4a94,0x082d4dc4,0x199);
    assert(gate);
    for (int row=0; row<16; ++row) assert(gate[row]==(row<8 ? 0 : 0xffff));
    const uint16_t* route7=scenerySecondaryLandMask(0xcec21496,0x087c0e10,0x087c1368,0x138);
    assert(route7 && route7[0]==0x01ff);
    assert(!scenerySecondaryLandMask(0xcec21496,0x087c0e10,0x087c1368,0x183));
    const int saffronGateCells[]={0x138,0x13c,0x140,0x144,0x148,0x14c};
    for (unsigned i=0; i<sizeof(saffronGateCells)/sizeof(*saffronGateCells); ++i) {
        const int id=saffronGateCells[i];
        const uint16_t* routeMask=scenerySecondaryLandMask(0xcec21496,0x087c0e10,0x087c1368,id);
        const uint16_t* saffronMask=scenerySecondaryLandMask(0xcec21496,0x087c0e10,0x087c11e8,id);
        assert(routeMask && saffronMask && !memcmp(routeMask,saffronMask,16*sizeof(*routeMask)));
        assert(!scenerySecondaryLandMask(0xcec21496,0x087c0e10,0x087c10b0,id));
    }
    assert(!scenerySecondaryLandMask(0xcec21496,0x087c0e10,0x087c11e8,0x183));
    assert(scenerySmallFixture(scenerySmallFixtureGroup(0xdd88761c,0x082d4a94,0x082d4aac),0xea)<0);
    assert(scenerySmallFixture(scenerySmallFixtureGroup(0x4b3d4957,0x082d4a94,0x082d4aac),0x284)<0);
    uint32_t pixels[48*48]={0}, depth[48*48]={0};
    struct VoxelView view={.out=pixels,.depth=depth,.width=48,.height=48,.top=-16,.rows=4};
    struct SolidProp prop={.kind=SOLID_SMALL_FIXTURE,.fixtureProfile=metal};
    prop.surface.art[0]=0xff829ebcu; prop.surface.art[1]=0xffdef3fbu;
    solidPropDraw(&view,&prop);
    assert(pixels[27*48+34]==voxelShade(prop.surface.art[0],208)); // midpoint rail
    assert(pixels[26*48+31]!=0); // exposed rectangular post
    memset(pixels,0,sizeof(pixels)); memset(depth,0,sizeof(depth));
    prop.fixtureProfile=wood;
    solidPropDraw(&view,&prop);
    assert(pixels[27*48+29]==0); // no invented second post
    assert(pixels[26*48+37]!=0); // tiered timber at its source x-position
}

struct FlowerFrameStats { int pixels, palePixels, capPixels, petalShades, minX, maxX, minY, maxY; };

static struct FlowerFrameStats renderFlowerFrame(int season,unsigned seasonBlend,uint32_t capProbe) {
    enum { W=96,H=96,N=W*H };
    uint32_t pixels[N]={0},depth[N]={0};
    struct VoxelView view={.out=pixels,.depth=depth,.width=W,.height=H,
                           .centreX=48,.centreY=48,.top=-64};
    struct SolidTree tree={.x=40,.y=40,.rise=0};
    const uint32_t stem=0xff27833du,petal=0xff2651d8u,center=0xff30c9e8u;
    static const unsigned light[5]={240,226,201,188,218};
    /* A fully lit facet may use valid shade value 256. */
    uint8_t visibleShades[257]={0};
    memset(&voxelClimate,0,sizeof voxelClimate);
    voxelClimate.outdoor=1;
    voxelClimate.season=season;
    voxelClimate.seasonBlend=seasonBlend;
    tree.art[0]=stem;
    tree.art[1]=climateBloomColor(petal);
    tree.art[2]=climateBloomColor(center);
    tree.art[3]=capProbe ? capProbe : climateFlowerFrostMaterial(petal,climateFlowerFrostBlend());
    /* Match the GBA ground-prop scale; sentinel art[3] isolates the snow cap. */
    flowerBloomScaled(&view,&tree,48,48,0,0,1.0f);
    struct FlowerFrameStats stats={.minX=W,.minY=H,.maxX=-1,.maxY=-1};
    for(int y=0;y<H;y++)for(int x=0;x<W;x++) {
        uint32_t c=pixels[y*W+x];
        if(!c)continue;
        stats.pixels++;
        if(x<stats.minX)stats.minX=x;
        if(x>stats.maxX)stats.maxX=x;
        if(y<stats.minY)stats.minY=y;
        if(y>stats.maxY)stats.maxY=y;
        if((c&255u)>190u && ((c>>8)&255u)>190u && ((c>>16)&255u)>190u)
            stats.palePixels++;
        if((c&255u)>110u && ((c>>8)&255u)<80u && ((c>>16)&255u)>110u)
            stats.capPixels++;
        for(unsigned i=0;i<5;i++) {
            const unsigned shades[]={light[i]-18,light[i]+6,light[i]+16,light[i]-30,light[i]-72};
            for(unsigned j=0;j<sizeof(shades)/sizeof(shades[0]);j++)
                if(c==voxelShade(tree.art[1],shades[j]))visibleShades[shades[j]]=1;
        }
    }
    for(unsigned i=0;i<257;i++)stats.petalShades+=visibleShades[i]!=0;
    return stats;
}

static void testFlowerDepthAndWinter(void) {
    struct FlowerFrameStats summer=renderFlowerFrame(1,256,0xffd020e0u);
    struct FlowerFrameStats winter=renderFlowerFrame(3,256,0);
    struct FlowerFrameStats winterCaps=renderFlowerFrame(3,256,0xffd020e0u);
    /* The projection compresses the hand-authored 16px bloom to 8x11 pixels;
     * require a visible footprint with margin, then test its faceted volume. */
    assert(summer.pixels>=40 && summer.maxX-summer.minX+1>=7);
    assert(summer.maxY-summer.minY+1>=9);
    assert(summer.petalShades>=12); /* Raised facets add several lit planes. */
    assert(winter.pixels>=summer.pixels);
    assert(winter.palePixels>summer.palePixels);
    assert(summer.capPixels==0);
    assert(winterCaps.capPixels>0); /* Frost geometry samples the dedicated cap ink. */
    memset(&voxelClimate,0,sizeof voxelClimate);
}

static void testRoofMaterial(void) {
    const uint8_t* atlas=voxelRoofTexture();
    assert(VOXEL_ROOF_TEXTURE_SIZE==256);
    assert(voxelRoofTexture()==atlas);
    assert(voxelRoofSample(atlas,0,0)==193);
    assert(voxelRoofSample(atlas,56,56)==255);
    assert(voxelRoofSample(atlas,4,4)!=voxelRoofSample(atlas,6,6));
    assert(voxelRoofSample(atlas,56,56)==voxelRoofSample(atlas,56+256,56-256));
}

static void testFieldGuestAndSun(void) {
    enum { W=160,H=120,N=W*H };
    static uint32_t pixels[N], depth[N], copy[N];
    static uint8_t rise[100];
    struct VoxelView v = { .width=W,.height=H,.out=pixels,.depth=depth,
        .left=-16,.top=-16,.cols=10,.rows=10,.rises=rise,.centreX=60,.centreY=50 };
    visitorPosition(3,0,2,2,0);
    drawVisitor(&v,3,1,24,20,0,2,112,112,0,0xff000000u);
    drawVisitor(&v,3,0,24,20,2,2,112,112,0,0xff000000u);
    drawVisitor(&v,3,0,2,2,0,2,112,112,0,0xff000000u);
    assert(!memcmp(copy,pixels,sizeof(copy)));
    drawVisitor(&v,3,0,24,20,0,2,112,112,0,0xff000000u);
    assert(memcmp(copy,pixels,sizeof(copy)));
    memcpy(copy,pixels,sizeof(copy));
    memset(pixels,0,sizeof(pixels)); memset(depth,0,sizeof(depth));
    visitorPosition(3,0,3,2,50);
    drawVisitor(&v,3,0,24,20,0,2,112,112,120,0xff000000u);
    assert(memcmp(copy,pixels,sizeof(copy))); /* midway through a step */
    memset(pixels,0,sizeof(pixels)); memset(depth,0xff,sizeof(depth));
    drawVisitor(&v,3,0,24,20,0,2,112,112,250,0xff000000u);
    for (int i=0;i<N;i++) assert(!pixels[i]); /* foreground occludes */
    memset(depth,0,sizeof(depth));
    visitorPosition(-1,0,0,0,252);
    drawVisitor(&v,3,0,24,20,0,2,112,112,252,0xff000000u);
    for (int i=0;i<N;i++) assert(!pixels[i]);

    /* A raised opaque edge should cast on terrain only, never reserved pixels. */
    for(int y=32;y<80;y++) for(int x=30;x<110;x++)
        voxelPixel(&v,x,y,voxelWorldY(&v,y,y==32?18:0),0xffdededeu);
    depth[38*W+70] |= 1;
    memcpy(copy,pixels,sizeof(copy));
    scenerySunSweep(&v,0);
    assert(!memcmp(copy,pixels,sizeof(copy)));
    scenerySunSweep(&v,92);
    assert(pixels[38*W+64]<copy[38*W+64]);
    assert(pixels[38*W+70]==copy[38*W+70]);
    assert(pixels[32*W+60]==copy[32*W+60]);
    assert(pixels[78*W+64]==copy[78*W+64]);
    assert(!pixels[40*W+15]);
    puts("Field visitor, interpolation, occlusion, disconnect and sun receivers passed");
}

int main(void) {
    testFieldGuestAndSun();
    testSmallFixtures();
    testFlowerDepthAndWinter();
    testRoofMaterial();
    /* Mixed grass/sand caps must not expose yellow land in winter battles. */
    assert(sceneryLandCapRows(0x25c3d89f,0x82d4a94,0xc0)==8);
    assert(!sceneryLand(0x25c3d89f,0x82d4a94,0xc0));
    assert(sceneryLandCapRows(0xfba55dd8,0x82d4a94,0xc0)==8);
    assert(!sceneryLand(0xfba55dd8,0x82d4a94,0xc0));
    assert(sceneryLandCapRows(0x4b3d4957,0x82d4a94,0xc0)==8);
    assert(!sceneryLand(0x4b3d4957,0x82d4a94,0xc0));
    assert(sceneryLandCapRows(0x63478921,0x82d4a94,0xc0)==8);
    assert(!sceneryLand(0x63478921,0x82d4a94,0xc0));
    assert(sceneryLandCapRows(0xb9465c5a,0x82d4a94,0xc0)==8);
    assert(!sceneryLand(0xb9465c5a,0x82d4a94,0xc0));
    assert(sceneryLandCapRows(0x6c5ee1b2,0x82d4a94,0xc0)==8);
    assert(!sceneryLand(0x6c5ee1b2,0x82d4a94,0xc0));
    assert(sceneryLandCapRows(0xcec21496,0x87c0e10,0xc0)==8);
    assert(!sceneryLand(0xcec21496,0x87c0e10,0xc0));
    assert(sceneryLandCapRows(0xf2d16ebd,0x82d4a94,0xc0)==8);
    assert(!sceneryLand(0xf2d16ebd,0x82d4a94,0xc0));
    assert(sceneryLandCapRows(0x5e704d77,0x82d4a94,0xc0)==8);
    assert(!sceneryLand(0x5e704d77,0x82d4a94,0xc0));
    static const struct {
        uint32_t rom, primary;
        uint8_t ink[3];
    } stableFlowers[] = {
        {0x2be557a3,0x083df704,{35,41,43}},
        {0xcec21496,0x087c0700,{35,41,43}},
        {0xcec21496,0x087c0e10,{15,11,9}},
        {0xcec21496,0x087c14a0,{15,11,9}},
        {0xe4deb9be,0x084ad600,{15,11,9}},
        {0x964763c0,0x08316a4c,{15,11,9}},
        {0xdaffecec,0x082d4ae4,{15,11,9}},
        {0xdd88761c,0x082d4a94,{15,11,9}},
        {0x5e704d77,0x082d4a94,{15,11,9}},
        {0x63478921,0x082d4a94,{4,11,9}},
        {0xb9465c5a,0x082d4a94,{3,9,9}},
        {0x4b3d4957,0x082d4a94,{40,42,33}},
        {0x558ae42f,0x08e3e21c,{35,43,42}},
        {0x263a1187,0x08bb3ac8,{35,41,41}},
        {0x6c5ee1b2,0x082d4a94,{4,11,9}},
        {0x14465a33,0x08a2e6ac,{35,44,44}},
    };
    unsigned stableCount=0, sharedStockCount=0;
    for(unsigned i=0;i<sizeof(sceneryGroundProps)/sizeof(sceneryGroundProps[0]);i++) {
        const struct SceneryGroundProp *p=&sceneryGroundProps[i];
        assert(sceneryGroundProp(p->rom,p->primary,p->secondary,p->id)==p);
        assert(!sceneryGroundProp(p->rom^1,p->primary,p->secondary,p->id));
        assert(!sceneryGroundProp(p->rom,p->primary^4,p->secondary,p->id));
        if(p->secondary)assert(!sceneryGroundProp(p->rom,p->primary,p->secondary^4,p->id));
        const uint8_t fallback[]={0,0,0};
        const uint8_t* expected=fallback;
        const uint8_t palletPlanter[]={37,43,33};
        const uint8_t celantoFlowers[]={163,169,171};
        const uint8_t stockFlowers[]={15,11,9};
        if(p->rom==0x25c3d89f && p->primary==0x082d4a94 && p->secondary==0x082d4aac && p->id==0x296)
            expected=palletPlanter;
        if(p->rom==0xb9465c5a && p->primary==0x082d4a94 && p->secondary==0x082d4aac && p->id==0x280) {
            assert(p->kind==13 && p->ground==8);
            expected=celantoFlowers;
        }
        if(p->id==4)for(unsigned j=0;j<sizeof(stableFlowers)/sizeof(stableFlowers[0]);j++) {
            if(p->rom!=stableFlowers[j].rom || p->primary!=stableFlowers[j].primary)continue;
            assert(p->kind==13);
            expected=stableFlowers[j].ink;
            stableCount++;
            break;
        }
        if ((p->rom==0xfba55dd8u || p->rom==0xf2d16ebdu) && p->primary==0x082d4a94u && p->id==4) {
            assert(p->secondary && p->kind==13 && p->ground==17);
            expected=stockFlowers;
            ++sharedStockCount;
        }
        if (p->rom==0xdaffececu && p->primary==0x082d4ae4u && p->id==4)
            assert(p->kind==13 && p->ground==8);
        assert(!memcmp(p->paletteInk,expected,sizeof(p->paletteInk)));
    }
    assert(stableCount==sizeof(stableFlowers)/sizeof(stableFlowers[0]));
    assert(sharedStockCount==26);
    const struct SceneryGroundProp* orangeFlowers=sceneryGroundProp(0x4b3d4957,0x082d4a94,0x082d4af4,4);
    assert(orangeFlowers && orangeFlowers->ground==1);
    assert(!sceneryGroundProp(0x4b3d4957,0x08725ab4,0,4));
    // Native snow and striped ice carry different terrain under identical rocks.
    const struct SceneryGroundProp* snowRock=sceneryGroundProp(0x4b3d4957,0x08725ab4,0,0x24);
    const struct SceneryGroundProp* iceRock=sceneryGroundProp(0x4b3d4957,0x08725ab4,0,0x53);
    assert(snowRock && snowRock->kind==3 && snowRock->ground==0x0);
    assert(iceRock && iceRock->kind==3 && iceRock->ground==0x59);
    assert(!sceneryGroundProp(0xb9465c5a,0x082d4a94,0,0x12)); /* Gaia tree/cliff, not grass */
    assert(!sceneryGroundProp(0x558ae42f,0x08e3e21c,0,5)); /* Lazarus window, not shrub */
    assert(sceneryOutdoor(0xcec21496,1,6,0));
    assert(sceneryOutdoor(0xcec21496,1,7,0)); /* Reviewed outdoor city. */
    assert(!sceneryOutdoor(0xcec21496,13,83,0)); /* Actual furnished room. */
    assert(!sceneryOutdoor(0xcec21496,1,6,8));
    static uint8_t uiVram[65536];
    assert(!sceneryUiTileHasInk(uiVram,0x1f08,530));
    uiVram[0x8000+530*32+31]=0x10;
    assert(sceneryUiTileHasInk(uiVram,0x1f08,530));
    assert(!sceneryUiTileHasInk(uiVram,0x1f08,529));
    memset(uiVram,0,sizeof(uiVram));uiVram[63]=1;
    assert(sceneryUiTileHasInk(uiVram,0x80,0));
    assert(!sceneryUiTileHasInk(uiVram,0,0));
    assert(!sceneryUiTileHasInk(uiVram,0x8c,1023));
    assert(sceneryKanto(0xcec21496,0x087c0e10));
    assert(!sceneryKanto(0xcec21496,0x087c0700));
    assert(sceneryLand(0xcec21496,0x087c0700,1));
    assert(!sceneryLand(0xcec21496,0x087c0700,0x9f));
    assert(sceneryLand(0xb9465c5a,0x082d4a94,0xdc));
    assert(!sceneryLand(0xb9465c5a,0x082d4a94,0xd9)); /* Gaia water */
    assert(!sceneryLand(0xb9465c5a,0x082d4a94,0xd0)); /* Gaia railing */
    assert(!sceneryLand(0xb9465c5a,0x082d4a94,0x106)); /* Gaia posts */
    assert(sceneryLand(0x558ae42f,0x08e3e21c,0x118));
    assert(!sceneryLand(0x558ae42f,0x08e3e21c,0x123)); /* water edge */
    assert(!sceneryLand(0xfba55dd8,0x082d4a94,0xc1)); /* cliff is partial */
    assert(sceneryLandCapRows(0xfba55dd8,0x082d4a94,0xc1)==8);
    assert(!sceneryLandCapRows(0xfba55dd8,0x082d4bb4,0xc1)); /* other tileset */
    assert(!sceneryLandCapRows(0x4b3d4957,0x082d4a94,0x97)); /* inverted ledge */
    assert(!sceneryLandCapRows(0x63478921,0x082d4a94,0x97)); /* different edge */
    for(unsigned i=0;i<sizeof(sceneryTallTrees)/sizeof(sceneryTallTrees[0]);i++) {
        const struct SceneryTallTree *p=&sceneryTallTrees[i];int cells[6];
        for(int j=0;j<6;j++)cells[j]=p->cells[j];
        assert(sceneryTallTreeGround(p->rom,p->primary,cells)==p->ground);
        assert(sceneryTallTreeGround(p->rom^1,p->primary,cells)<0);
        assert(sceneryTallTreeGround(p->rom,p->primary^4,cells)<0);
        cells[2]=0xffff;assert(sceneryTallTreeGround(p->rom,p->primary,cells)<0);
    }
    for(unsigned i=0;i<sizeof(sceneryTreeQuads)/sizeof(sceneryTreeQuads[0]);i++) {
        const struct SceneryTreeQuad *p=&sceneryTreeQuads[i];
        int cells[4]={p->cells[0],p->cells[1],p->cells[2],p->cells[3]};
        assert(sceneryTreeGround(p->rom,p->primary,cells)==p->ground);
        assert(sceneryTreeGround(p->rom^1,p->primary,cells)<0);
        assert(sceneryTreeGround(p->rom,p->primary^4,cells)<0);
        cells[0]=0xffff;assert(sceneryTreeGround(p->rom,p->primary,cells)<0);
    }
    const uint32_t expanded[]={0x63478921,0xb9465c5a,0xf2d16ebd,0x6c5ee1b2};
    for(unsigned i=0;i<sizeof(expanded)/sizeof(expanded[0]);i++) {
        assert(sceneryCandidate(expanded[i]));
        assert(solidPlantTileset(expanded[i],0x082d4bb4));
        assert(!solidPlantTileset(expanded[i],0x082d4a94));
    }
    assert(sceneryRadicalProps(0xf2d16ebd,0x082d4a94));
    assert(!sceneryRadicalProps(0xb9465c5a,0x082d4a94));
    assert(!sceneryKanto(0x63478921,0x082d4a94));
    assert(sceneryCandidate(0x5e704d77)); // Existing runtime retail proof supplies the engine.
    assert(sceneryCandidate(0x2be557a3));
    assert(sceneryCandidate(0x558ae42f));
    assert(sceneryCandidate(0x14465a33));
    assert(sceneryCandidate(0x263a1187)); // Source-mapped candidate, not device qualification.
    assert(sceneryCandidate(0xcec21496));
    for(unsigned i=0;i<sizeof(sceneryObjects)/sizeof(sceneryObjects[0]);i++) {
        const struct SceneryObjectProfile *p=&sceneryObjects[i];
        assert(sceneryObjectProfile(p->rom,p->images)==p);
        assert(!sceneryObjectProfile(p->rom^1,p->images));
        assert(!sceneryObjectProfile(p->rom,p->images+1));
        assert(p->kind!=9 || (p->leaf>0 && p->leaf<16));
    }
    assert(!sceneryCandidate(0));
    assert(!solidCutLeaf(0));
    assert(!solidCutLeaf(1|(1<<5)|(1<<10)));
    assert(!solidCutLeaf(20|(12<<5)|(6<<10)));
    assert(solidCutLeaf(8|(16<<5)|(12<<10)));
    assert(solidCutLeaf(4|(10<<5)|(10<<10)));

    assert(solidDrescoConifer(0x082d4a94,0x082d4af4,0x2f0,0x2f8));
    assert(solidDrescoConifer(0x082d4a94,0x082d4af4,0x2f2,0x2fa));
    assert(!solidDrescoConifer(0x082d4a94,0x082d4af4,0x2f1,0x2f9));
    assert(!solidDrescoConifer(0x082d4a94,0x082d4af0,0x2f2,0x2fa));
    assert(!solidDrescoConifer(0x082d4a94,0x082d4af4,0x2f2,0x2fb));
    enum { W=96,H=96,N=W*H };
    uint32_t guarded[N+2],depth[N],first[N];
    guarded[0]=guarded[N+1]=0x12345678;
    memset(guarded+1,0,N*4);memset(depth,0,sizeof depth);
    struct VoxelView v={.out=guarded+1,.depth=depth,.width=W,.height=H,.centreX=48,.centreY=48,.top=-64};
    struct SolidTree t={.x=32,.y=16,.rise=8};
    for(int i=0;i<32*48;i++)t.art[i]=0xff88cc44;
    solidTreeDraw(&v,&t);
    int count=0,at=-1;
    for(int i=0;i<N;i++) if(depth[i]) {count++;at=i;}
    assert(count>300 && count<2000 && at>=0);
    memcpy(first,v.out,sizeof first);
    // The original sprite's foot controls visibility behind and in front of the crown.
    uint32_t treeColor=v.out[at];
    voxelSpritePixel(&v,at%W,at/W,-63,0,0xff112233);
    assert(v.out[at]==treeColor);
    voxelSpritePixel(&v,at%W,at/W,200,0,0xff112233);
    assert(v.out[at]==0xff112233);
    // Geometry clips safely on all viewport sides, including entirely offscreen trees.
    for(int y=-160;y<=160;y+=32)for(int x=-160;x<=160;x+=32) {
        t.x=x;t.y=y;solidTreeDraw(&v,&t);
        assert(guarded[0]==0x12345678 && guarded[N+1]==0x12345678);
    }
    // Front-to-back and back-to-front triangles have identical coverage.
    struct SolidVertex a={30,40,8,8,8},b={60,40,8,24,8},c={48,60,32,16,24};
    memset(depth,0,sizeof depth);memset(v.out,0,N*4);
    solidTriangle(&v,&t,a,b,c,256,0);memcpy(first,v.out,sizeof first);
    memset(depth,0,sizeof depth);memset(v.out,0,N*4);
    solidTriangle(&v,&t,a,c,b,256,0);
    assert(memcmp(first,v.out,sizeof first)==0);
    for(int kind=1;kind<=13;kind++) {
        if(kind==11)continue; // Plant profiles are checked separately below.
        struct SolidProp p={.surface=t,.kind=kind};
        p.surface.x=32;p.surface.y=40;
        memset(depth,0,sizeof depth);memset(v.out,0,N*4);
        solidPropDraw(&v,&p);
        int raised=0;
        for(int y=0;y<voxelY(&v,49,8);y++)for(int x=0;x<W;x++)if(v.out[y*W+x])raised++;
        assert(raised>12); // each category has geometry above its footprint
        for(int y=-160;y<=160;y+=32)for(int x=-160;x<=160;x+=32) {
            p.surface.x=x;p.surface.y=y;solidPropDraw(&v,&p);
            assert(guarded[0]==0x12345678 && guarded[N+1]==0x12345678);
        }
    }
    // A single bark texel must color the complete trunk, including faces
    // whose barycentric weights round just below an integer UV boundary.
    struct SolidProp palm={.kind=6};palm.surface.x=32;palm.surface.y=40;
    for(int i=0;i<32*48;i++)palm.surface.art[i]=0xff00ff00;
    palm.surface.art[43*32+15]=0xff0000ff;
    memset(depth,0,sizeof depth);memset(v.out,0,N*4);
    solidPropDraw(&v,&palm);
    int trunkPixels=0,wrongPixels=0;
    for(int y=voxelY(&v,49,2);y<voxelY(&v,49,0);y++)
      for(int x=voxelX(&v,40,49)-1;x<=voxelX(&v,40,49);x++) {
        uint32_t c=v.out[y*W+x];
        if(c&255)trunkPixels++;
        if(c&0xff00)wrongPixels++;
      }
    assert(trunkPixels>=3 && wrongPixels==0);
    // Snow-capped rocks must retain both the upper cap and lower stone art.
    struct SolidProp rock={.kind=3};rock.surface.x=32;rock.surface.y=40;
    for(int y=0;y<48;y++)for(int x=0;x<32;x++)
        rock.surface.art[y*32+x]=y>=27?0xff0000ff:0xff00ff00;
    memset(depth,0,sizeof depth);memset(v.out,0,N*4);
    solidPropDraw(&v,&rock);
    int stonePixels=0,capPixels=0;
    for(int i=0;i<N;i++) {
        if(v.out[i]&255)stonePixels++;
        if(v.out[i]&0xff00)capPixels++;
    }
    assert(stonePixels>10 && capPixels>10);
    assert(solidSnowRockId(0x24) && solidSnowRockId(0x53));
    assert(solidSnowRockId(0x159) && solidSnowRockId(0x15f));
    assert(!solidSnowRockId(0xe8) && !solidSnowRockId(0xf1));
    assert(!solidSnowRockId(0xfc) && !solidSnowRockId(0x158));
    for(unsigned profile=0;profile<sizeof(solidPlantProfiles)/sizeof(solidPlantProfiles[0]);profile++) {
        const struct SolidPlantProfile *model=&solidPlantProfiles[profile];
        assert(solidPlantProfile(model->rom,model->primary,model->secondary,model->top,model->bottom)==(int)profile);
        assert(solidPlantProfile(model->rom^1,model->primary,model->secondary,model->top,model->bottom)<0);
        assert(solidPlantProfile(model->rom,model->primary^4,model->secondary,model->top,model->bottom)<0);
        assert(solidPlantProfile(model->rom,model->primary,model->secondary,model->top,0xffff)<0);
        if(model->secondary)assert(solidPlantProfile(model->rom,model->primary,0,model->top,model->bottom)<0);
        struct SolidProp plant={.kind=11,.plantProfile=(int)profile};
        plant.surface.x=32;plant.surface.y=24;plant.surface.rise=8;
        for(int i=0;i<6;i++)plant.surface.art[i]=0xff40c080;
        // Red source padding represents the wall above a framed screen; no
        // visible face may sample it. Green is the actual screen artwork.
        if(model->shape==2)for(int y=0;y<32;y++)for(int x=0;x<16;x++)
            plant.surface.art[y*32+x]=y<8?0xff0000ff:0xff00ff00;
        memset(depth,0,sizeof depth);memset(v.out,0,N*4);solidPropDraw(&v,&plant);
        int pixels=0;for(int i=0;i<N;i++)if(v.out[i])pixels++;
        assert(pixels>40&&pixels<1000);
        if(model->shape==2)for(int i=0;i<N;i++)assert(!(v.out[i]&255));
        for(int y=-160;y<=160;y+=32)for(int x=-160;x<=160;x+=32) {
            plant.surface.x=x;plant.surface.y=y;solidPropDraw(&v,&plant);
            assert(guarded[0]==0x12345678 && guarded[N+1]==0x12345678);
        }
    }
    {
        enum {W=128,H=128,N=W*H};
        uint32_t guarded[N+2],depth[N],floor[N];uint8_t rises[64]={0};
        struct SceneryBuildingProfile profile={0};profile.width=5;profile.height=5;
        profile.shape=(SceneryBuildingShape){80,80,16,32,56,12,8,48,80,0,.5f,24,56,5,75,78,0,80,0};
        static struct SolidBuilding building;building.profile=&profile;building.rise=0;
        for(int i=0;i<80*80;i++)building.art[i]=i/80<48?0xff3030c0:0xffb8c8d0;
        /* Red padding stands in for grass around the source facade. */
        for(int y=48;y<80;y++)for(int x=0;x<80;x++)
            if(x<5||x>=75||y>=78)building.art[y*80+x]=0xff0000ff;
        struct VoxelView view={
            .out=guarded+1, .depth=depth, .texture=floor, .width=W, .height=H,
            .centreX=40, .centreY=40, .left=-24, .top=-64,
            .cols=8, .rows=8, .stride=W, .rises=rises,
        };
        for(int kind=0;kind<3;kind++)for(int pass=0;pass<3;pass++) {
            profile.shape.roofKind=kind;
            guarded[0]=guarded[N+1]=0x12345678;
            for(int i=0;i<N;i++){guarded[i+1]=floor[i]=0xff508050;depth[i]=pass==2?UINT32_MAX:0;}
            building.x=pass==1?-50:0;building.y=pass==1?-50:0;
            solidBuildingDraw(&view,&building);
            unsigned changed=0;for(int i=0;i<N;i++)changed+=guarded[i+1]!=0xff508050;
            assert(pass==2?changed==0:changed>20);
            for(int i=0;i<N;i++)assert(guarded[i+1]&0x0000ff00); /* no red padding */
            assert(guarded[0]==0x12345678&&guarded[N+1]==0x12345678);
        }
    }
    puts("Solid trees, props, buildings and registered plants: clipping, volume and occlusion passed");
}
