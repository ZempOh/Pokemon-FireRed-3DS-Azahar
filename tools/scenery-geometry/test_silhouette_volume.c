#include "scenery_silhouette_volume.h"
#include <assert.h>
#include <math.h>

typedef struct { unsigned count, sides; float min_y, max_y; } Capture;
static void capture(void *ctx, const ScenerySilhouetteVertex q[4]) {
    Capture *c=(Capture *)ctx;
    ++c->count;
    if (q[0].y!=q[1].y || q[1].y!=q[2].y) ++c->sides;
    for (int i=0;i<4;++i) {
        if (q[i].y<c->min_y) c->min_y=q[i].y;
        if (q[i].y>c->max_y) c->max_y=q[i].y;
        assert(isfinite(q[i].u) && isfinite(q[i].v));
    }
}
int main(void) {
    const uint8_t solid[4]={1,1,1,1};
    ScenerySilhouetteRecipe r={0x1234,0x1234,0x18170807,0x18170807,
                               solid,2,2,2,8,16,3.0f,32};
    Capture c={0,0,100.0f,-100.0f}; unsigned count=0;
    assert(ScenerySilhouette_Emit(&r,capture,&c,&count)==SCENERY_SILHOUETTE_OK);
    assert(count==16 && c.count==16 && c.sides==8);
    assert(c.min_y==0 && c.max_y==3.0f);
    r.source_signature=0x18170806;
    c.count=0;
    assert(ScenerySilhouette_Emit(&r,capture,&c,&count)==SCENERY_SILHOUETTE_SOURCE_MISMATCH);
    assert(c.count==0);
    r.source_signature=r.expected_source_signature;
    r.max_quads=15;
    c.count=0;
    assert(ScenerySilhouette_Emit(&r,capture,&c,&count)==SCENERY_SILHOUETTE_BUDGET);
    assert(c.count==0);
    const uint8_t hollow[9]={1,1,1,1,0,1,1,1,1};
    r.opacity=hollow;r.width=3;r.height=3;r.stride=3;r.max_quads=64;
    c=(Capture){0,0,100.0f,-100.0f};
    assert(ScenerySilhouette_Emit(&r,capture,&c,&count)==SCENERY_SILHOUETTE_OK);
    assert(count==32 && c.sides==16);
    return 0;
}
