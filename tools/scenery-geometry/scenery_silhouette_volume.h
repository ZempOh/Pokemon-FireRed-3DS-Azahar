/* Source-art silhouette volume recipe for the Pokédaisy renderer.
 * Inspired by the connected-boundary mesh approach in Dramatic Shape Voxel
 * Mod (https://github.com/scottcandy34/DramaticShapeVoxelMod-latest).
 * Copyright for this implementation belongs to Pokédaisy contributors.
 * The caller decodes pixels from the user's cartridge; this file contains no
 * ROM graphics. Every call is guarded by cartridge and source signatures.
 */
#ifndef SCENERY_SILHOUETTE_VOLUME_H
#define SCENERY_SILHOUETTE_VOLUME_H

#include <stddef.h>
#include <stdint.h>

typedef struct { float x, y, z, u, v; } ScenerySilhouetteVertex;
typedef void (*ScenerySilhouetteQuad)(void *, const ScenerySilhouetteVertex[4]);
typedef struct {
    uint32_t cartridge_crc, expected_cartridge_crc;
    uint32_t source_signature, expected_source_signature;
    const uint8_t *opacity; /* 0 or 1, row-major, decoded from owned art */
    unsigned width, height, stride, atlas_x, atlas_y;
    float depth;
    unsigned max_quads;
} ScenerySilhouetteRecipe;

enum { SCENERY_SILHOUETTE_OK=0, SCENERY_SILHOUETTE_BAD_INPUT=-1,
       SCENERY_SILHOUETTE_SOURCE_MISMATCH=-2, SCENERY_SILHOUETTE_BUDGET=-3 };

static int ScenerySilhouette_Emit(const ScenerySilhouetteRecipe *r,
                                  ScenerySilhouetteQuad emit, void *ctx,
                                  unsigned *quad_count) {
    unsigned total=0, needed=0;
    if (quad_count) *quad_count=0;
    if (!r || !emit || !r->opacity || !r->width || !r->height ||
        r->width>256 || r->height>256 || r->stride<r->width || r->stride>4096 ||
        r->depth<=0 || !r->max_quads) return SCENERY_SILHOUETTE_BAD_INPUT;
    if (r->cartridge_crc!=r->expected_cartridge_crc ||
        r->source_signature!=r->expected_source_signature)
        return SCENERY_SILHOUETTE_SOURCE_MISMATCH;
    /* Refuse the whole model before drawing; a partial prop is worse than
     * leaving the original 2D source artwork in place. */
    for (unsigned y=0;y<r->height;++y) for (unsigned x=0;x<r->width;++x) {
        if (!r->opacity[y*r->stride+x]) continue;
        needed+=2;
        if (!y || !r->opacity[(y-1)*r->stride+x]) ++needed;
        if (y+1==r->height || !r->opacity[(y+1)*r->stride+x]) ++needed;
        if (!x || !r->opacity[y*r->stride+x-1]) ++needed;
        if (x+1==r->width || !r->opacity[y*r->stride+x+1]) ++needed;
        if (needed>r->max_quads) return SCENERY_SILHOUETTE_BUDGET;
    }
    for (unsigned y=0;y<r->height;++y) for (unsigned x=0;x<r->width;++x) {
        if (!r->opacity[y*r->stride+x]) continue;
        const float x0=(float)x,x1=x0+1,z0=(float)y,z1=z0+1,h=r->depth;
        const float u0=(float)(r->atlas_x+x),u1=u0+1;
        const float v0=(float)(r->atlas_y+y),v1=v0+1;
        ScenerySilhouetteVertex q[4];
#define SS_Q(A,B,C,D) do { \
    if (total>=r->max_quads) return SCENERY_SILHOUETTE_BUDGET; \
    q[0]=(A);q[1]=(B);q[2]=(C);q[3]=(D);emit(ctx,q);++total; \
} while(0)
#define SS_V(X,Y,Z,U,V) ((ScenerySilhouetteVertex){(X),(Y),(Z),(U),(V)})
        SS_Q(SS_V(x0,h,z0,u0,v0),SS_V(x1,h,z0,u1,v0),SS_V(x1,h,z1,u1,v1),SS_V(x0,h,z1,u0,v1));
        SS_Q(SS_V(x0,0,z1,u0,v1),SS_V(x1,0,z1,u1,v1),SS_V(x1,0,z0,u1,v0),SS_V(x0,0,z0,u0,v0));
        if (!y || !r->opacity[(y-1)*r->stride+x])
            SS_Q(SS_V(x1,0,z0,u1,v0),SS_V(x0,0,z0,u0,v0),SS_V(x0,h,z0,u0,v1),SS_V(x1,h,z0,u1,v1));
        if (y+1==r->height || !r->opacity[(y+1)*r->stride+x])
            SS_Q(SS_V(x0,0,z1,u0,v0),SS_V(x1,0,z1,u1,v0),SS_V(x1,h,z1,u1,v1),SS_V(x0,h,z1,u0,v1));
        if (!x || !r->opacity[y*r->stride+x-1])
            SS_Q(SS_V(x0,0,z0,u0,v0),SS_V(x0,0,z1,u1,v0),SS_V(x0,h,z1,u1,v1),SS_V(x0,h,z0,u0,v1));
        if (x+1==r->width || !r->opacity[y*r->stride+x+1])
            SS_Q(SS_V(x1,0,z1,u0,v0),SS_V(x1,0,z0,u1,v0),SS_V(x1,h,z0,u1,v1),SS_V(x1,h,z1,u0,v1));
#undef SS_V
#undef SS_Q
    }
    if (quad_count) *quad_count=total;
    return SCENERY_SILHOUETTE_OK;
}
#endif
