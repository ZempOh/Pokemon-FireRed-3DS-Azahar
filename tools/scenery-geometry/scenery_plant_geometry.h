/* Renderer-neutral potted foliage. Positions use pixels, Y is height.
 * Adapters supply source-palette materials and coordinate transforms.
 * Materials: leaf, leaf highlight, stem, pot, rim, soil. */
#ifndef SCENERY_PLANT_GEOMETRY_H
#define SCENERY_PLANT_GEOMETRY_H
typedef struct {float x,y,z;unsigned char ink,shade;} SceneryPlantVertex;
typedef void (*SceneryPlantTriangle)(void*,const SceneryPlantVertex*,const SceneryPlantVertex*,const SceneryPlantVertex*);
/* Native map positions are stored in the VMap after its border offset. */
static int SceneryPlant_IsRightmostNativeColumn(int vmapX,int mapWidth,int mapOffset) {
    return mapWidth>0 && vmapX==mapOffset+mapWidth-1;
}
/* A right-wall plant shifts its pot inward from the clipped room edge. Shear stems and
 * whole leaf lenses together, then fold only any outward projected excess.
 * The 0.27 height start matches the stem at the soil surface. */
static float SceneryPlant_InwardRoomEdgeX(float x,float depth,float height,float modelHeight,
                                          int rightEdge,int ink) {
    if(!rightEdge || modelHeight<=0) return x;
    /* The pot also needs inset: a crown-only lean cannot clear the room mask. */
    float anchor=x-6.0f;
    if(ink>=3) return anchor;
    float rise=height/modelHeight;
    float t=(rise-.27f)/.43f;
    if(t<0)t=0;
    if(t>1)t=1;
    float lean=-8.5f*t;
    float projected=anchor+depth*.25f+lean;
    float excess=projected-1.5f;
    if(excess>0)lean-=excess*.85f;
    return anchor+lean;
}
static SceneryPlantVertex SceneryPlant_Point(float x,float y,float z,int ink,int shade) {
    return (SceneryPlantVertex){x,y,z,(unsigned char)ink,(unsigned char)shade};
}
static void SceneryPlant_Quad(void *ctx,SceneryPlantTriangle emit,
    SceneryPlantVertex a,SceneryPlantVertex b,SceneryPlantVertex c,SceneryPlantVertex d) {
    emit(ctx,&c,&b,&a);emit(ctx,&d,&c,&a);
}
static void SceneryPlant_EmitStyle(void *ctx,SceneryPlantTriangle emit,float height,float width,int rounded) {
    static const float dx[9]={1,.7071068f,0,-.7071068f,-1,-.7071068f,0,.7071068f,1};
    static const float dz[9]={0,.7071068f,1,.7071068f,0,-.7071068f,-1,-.7071068f,0};
    const float radii[4]={.14f,.22f,.25f,.19f},levels[4]={0,.24f,.29f,.29f};
    for(int band=0;band<3;band++)for(int e=0;e<8;e++) {
        int ink=band==2?4:3,shade=190+(e<4?35:0)+(band==2?20:0);
        SceneryPlant_Quad(ctx,emit,
            SceneryPlant_Point(dx[e]*width*radii[band],height*levels[band],dz[e]*width*radii[band],ink,shade),
            SceneryPlant_Point(dx[e+1]*width*radii[band],height*levels[band],dz[e+1]*width*radii[band],ink,shade),
            SceneryPlant_Point(dx[e+1]*width*radii[band+1],height*levels[band+1],dz[e+1]*width*radii[band+1],ink,shade),
            SceneryPlant_Point(dx[e]*width*radii[band+1],height*levels[band+1],dz[e]*width*radii[band+1],ink,shade));
    }
    for(int e=0;e<8;e++) {
        SceneryPlantVertex center=SceneryPlant_Point(0,0,0,3,150);
        SceneryPlantVertex a=SceneryPlant_Point(dx[e]*width*.14f,0,dz[e]*width*.14f,3,150);
        SceneryPlantVertex b=SceneryPlant_Point(dx[e+1]*width*.14f,0,dz[e+1]*width*.14f,3,150);
        emit(ctx,&center,&a,&b);
        center=SceneryPlant_Point(0,height*.29f,0,5,185);
        a=SceneryPlant_Point(dx[e]*width*.19f,height*.29f,dz[e]*width*.19f,5,185);
        b=SceneryPlant_Point(dx[e+1]*width*.19f,height*.29f,dz[e+1]*width*.19f,5,185);
        emit(ctx,&center,&b,&a);
    }
    for(int e=0;e<8;e+=2) {
        int j=e+2;
        SceneryPlant_Quad(ctx,emit,
            SceneryPlant_Point(dx[e]*width*.025f,height*.27f,dz[e]*width*.025f,2,200),
            SceneryPlant_Point(dx[j]*width*.025f,height*.27f,dz[j]*width*.025f,2,200),
            SceneryPlant_Point(dx[j]*width*.018f,height*.70f,dz[j]*width*.018f,2,220),
            SceneryPlant_Point(dx[e]*width*.018f,height*.70f,dz[e]*width*.018f,2,220));
        SceneryPlantVertex center=SceneryPlant_Point(0,height*.27f,0,2,180);
        SceneryPlantVertex a=SceneryPlant_Point(dx[e]*width*.025f,height*.27f,dz[e]*width*.025f,2,180);
        SceneryPlantVertex b=SceneryPlant_Point(dx[j]*width*.025f,height*.27f,dz[j]*width*.025f,2,180);
        emit(ctx,&center,&a,&b);
        center=SceneryPlant_Point(0,height*.70f,0,2,220);
        a=SceneryPlant_Point(dx[e]*width*.018f,height*.70f,dz[e]*width*.018f,2,220);
        b=SceneryPlant_Point(dx[j]*width*.018f,height*.70f,dz[j]*width*.018f,2,220);
        emit(ctx,&center,&b,&a);
    }
    if(rounded) {
        const float radius[3]={.26f,.49f,.36f},level[3]={.48f,.68f,.87f};
        for(int band=0;band<2;band++)for(int e=0;e<8;e++) {
            int ink=band,shade=195+band*25+(e<4?20:0);
            SceneryPlant_Quad(ctx,emit,
                SceneryPlant_Point(dx[e]*width*radius[band],height*level[band],dz[e]*width*radius[band],ink,shade),
                SceneryPlant_Point(dx[e+1]*width*radius[band],height*level[band],dz[e+1]*width*radius[band],ink,shade),
                SceneryPlant_Point(dx[e+1]*width*radius[band+1],height*level[band+1],dz[e+1]*width*radius[band+1],ink,shade),
                SceneryPlant_Point(dx[e]*width*radius[band+1],height*level[band+1],dz[e]*width*radius[band+1],ink,shade));
        }
        for(int e=0;e<8;e++) {
            SceneryPlantVertex center=SceneryPlant_Point(0,height*.44f,0,0,175);
            SceneryPlantVertex a=SceneryPlant_Point(dx[e]*width*radius[0],height*level[0],dz[e]*width*radius[0],0,175);
            SceneryPlantVertex b=SceneryPlant_Point(dx[e+1]*width*radius[0],height*level[0],dz[e+1]*width*radius[0],0,175);
            emit(ctx,&center,&a,&b);
            center=SceneryPlant_Point(0,height*.98f,0,1,245);
            a=SceneryPlant_Point(dx[e]*width*radius[2],height*level[2],dz[e]*width*radius[2],1,245);
            b=SceneryPlant_Point(dx[e+1]*width*radius[2],height*level[2],dz[e+1]*width*radius[2],1,245);
            emit(ctx,&center,&b,&a);
        }
        return;
    }
    /* Each leaf is a closed lens, with a ridge and a separate underside. */
    for(int leaf=0;leaf<8;leaf++) {
        float x=dx[leaf],z=dz[leaf],reach=leaf%3==0?.30f:.49f;
        float tip=leaf%3==0?.98f:.65f,shoulder=leaf%3==0?.80f:.72f;
        float wide=leaf%3==0?.11f:.16f;
        SceneryPlantVertex rim[4]={
            SceneryPlant_Point(0,height*.56f,0,0,210),
            SceneryPlant_Point(width*(x*reach*.52f-z*wide),height*shoulder,width*(z*reach*.52f+x*wide),0,210),
            SceneryPlant_Point(width*x*reach,height*tip,width*z*reach,0,210),
            SceneryPlant_Point(width*(x*reach*.52f+z*wide),height*shoulder,width*(z*reach*.52f-x*wide),0,210)};
        SceneryPlantVertex top=SceneryPlant_Point(width*x*reach*.52f,height*(shoulder+.065f),width*z*reach*.52f,leaf&1,245);
        SceneryPlantVertex bottom=SceneryPlant_Point(width*x*reach*.52f,height*(shoulder-.045f),width*z*reach*.52f,0,160);
        for(int e=0;e<4;e++) {
            SceneryPlantVertex a=rim[e],b=rim[(e+1)&3];
            a.ink=b.ink=top.ink;a.shade=b.shade=top.shade;
            emit(ctx,&a,&b,&top);
            a.ink=b.ink=bottom.ink;a.shade=b.shade=bottom.shade;
            emit(ctx,&b,&a,&bottom);
        }
    }
}
/* Modern Emerald's source-shaped leaves need a second, staggered crown at
 * the 286x160 field target. Closed lenses retain visible side and underside
 * facets; the pot and stem remain anchored to the native tile. */
static void SceneryPlant_EmitModernDenseLeaves(void *ctx,SceneryPlantTriangle emit,float height,float width) {
    static const float dx[8]={.924f,.383f,-.383f,-.924f,-.924f,-.383f,.383f,.924f};
    static const float dz[8]={.383f,.924f,.924f,.383f,-.383f,-.924f,-.924f,-.383f};
    for(int leaf=0;leaf<8;leaf++) {
        const float x=dx[leaf],z=dz[leaf];
        /* Stay within one 16 px tile before right-wall canopy lean. */
        const float reach=(leaf&1)?.48f:.51f;
        const float tip=(leaf&1)?.69f:.88f;
        const float shoulder=(leaf&1)?.61f:.72f;
        const float wide=.20f;
        SceneryPlantVertex rim[4]={
            SceneryPlant_Point(0,height*.49f,0,0,185),
            SceneryPlant_Point(width*(x*reach*.55f-z*wide),height*shoulder,width*(z*reach*.55f+x*wide),0,195),
            SceneryPlant_Point(width*x*reach,height*tip,width*z*reach,0,210),
            SceneryPlant_Point(width*(x*reach*.55f+z*wide),height*shoulder,width*(z*reach*.55f-x*wide),0,195)};
        SceneryPlantVertex crown=SceneryPlant_Point(width*x*reach*.52f,height*(shoulder+.075f),width*z*reach*.52f,leaf&1,245);
        SceneryPlantVertex underside=SceneryPlant_Point(width*x*reach*.52f,height*(shoulder-.07f),width*z*reach*.52f,0,160);
        for(int edge=0;edge<4;edge++) {
            SceneryPlantVertex a=rim[edge],b=rim[(edge+1)&3];
            a.ink=b.ink=crown.ink;a.shade=b.shade=crown.shade;
            emit(ctx,&a,&b,&crown);
            a.ink=b.ink=underside.ink;a.shade=b.shade=underside.shade;
            emit(ctx,&b,&a,&underside);
        }
    }
}
/* A thick stoneware urn and independently shaded foliage around the trunk.
 * Ink 6 is the lower foliage shadow; ink 7 is the upper foliage midtone. */
static void SceneryPlant_UrnBand(void *ctx,SceneryPlantTriangle emit,float width,float height,
                                float r0,float r1,float h0,float h1,int ink,int light) {
    static const float x[9]={1,.7071068f,0,-.7071068f,-1,-.7071068f,0,.7071068f,1};
    static const float z[9]={0,.7071068f,1,.7071068f,0,-.7071068f,-1,-.7071068f,0};
    for(int e=0;e<8;e++) {
        int shade=light-(int)(11*x[e]+8*z[e]);
        SceneryPlantVertex a=SceneryPlant_Point(x[e]*width*r0,height*h0,z[e]*width*r0,ink,shade);
        SceneryPlantVertex b=SceneryPlant_Point(x[e+1]*width*r0,height*h0,z[e+1]*width*r0,ink,shade);
        SceneryPlantVertex c=SceneryPlant_Point(x[e+1]*width*r1,height*h1,z[e+1]*width*r1,ink,shade);
        SceneryPlantVertex d=SceneryPlant_Point(x[e]*width*r1,height*h1,z[e]*width*r1,ink,shade);
        if(r0==0) emit(ctx,&d,&c,&a);
        else if(r1==0) emit(ctx,&c,&b,&a);
        else SceneryPlant_Quad(ctx,emit,a,b,c,d);
    }
}

static void SceneryPlant_EmitUrn(void *ctx,SceneryPlantTriangle emit,float height,float width) {
    SceneryPlant_UrnBand(ctx,emit,width,height,0,.24f,0,0,3,190);
    SceneryPlant_UrnBand(ctx,emit,width,height,.24f,.34f,0,.09f,3,197);
    SceneryPlant_UrnBand(ctx,emit,width,height,.34f,.40f,.09f,.23f,3,224);
    SceneryPlant_UrnBand(ctx,emit,width,height,.40f,.41f,.23f,.30f,4,221);
    SceneryPlant_UrnBand(ctx,emit,width,height,.41f,.31f,.30f,.325f,4,238);
    SceneryPlant_UrnBand(ctx,emit,width,height,.31f,.27f,.325f,.27f,3,170);
    SceneryPlant_UrnBand(ctx,emit,width,height,.27f,0,.27f,.27f,5,211);
    SceneryPlant_UrnBand(ctx,emit,width,height,.08f,.058f,.27f,.65f,2,226);
    const float r[7]={0,.23f,.40f,.48f,.38f,.22f,0};
    const float h[7]={.43f,.47f,.55f,.68f,.81f,.91f,.98f};
    const unsigned char ink[6]={6,6,0,7,1,1},light[6]={201,218,228,231,225,235};
    for(int k=0;k<6;k++)
        SceneryPlant_UrnBand(ctx,emit,width,height,r[k],r[k+1],h[k],h[k+1],ink[k],light[k]);
}


static inline void SceneryPlant_Emit(void *ctx,SceneryPlantTriangle emit,float height,float width) {
    SceneryPlant_EmitStyle(ctx,emit,height,width,0);
}
#endif
