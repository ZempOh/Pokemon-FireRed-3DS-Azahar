// Run against the renderer headers from the pinned patch chain.
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include "pk_field_lens.h"
static float inverseY(float y, int h, int z) {
    const float off=y-h*PK_FIELD_AXIS, dist=h*PK_FIELD_DIST;
    return (off*(dist-PK_FIELD_SIN*z)+PK_FIELD_MAG*dist*PK_FIELD_COS*z)/
           (PK_FIELD_MAG*dist*PK_FIELD_SIN+off*PK_FIELD_COS);
}
int main(void) {
    const int views[][2]={{216,144},{240,160},{256,144},{320,180},{320,200},
                          {286,160},{288,162},{384,216},{400,240}};
    int samples=0;
    for(unsigned i=0;i<sizeof views/sizeof views[0];i++) {
        int w=views[i][0],h=views[i][1];
        float x,y,q=pk_lens_project(w,h,0,0,0,&x,&y);
        assert(fabsf(x-.5f*w)<.0001f && fabsf(y-h*PK_FIELD_AXIS)<.0001f);
        assert(q==PK_FIELD_MAG && fabsf(PK_FIELD_SIN*PK_FIELD_SIN+PK_FIELD_COS*PK_FIELD_COS-1)<1e-6f);
        for(int z=0;z<=40;z+=4) {
            float prev=-1;
            for(int v=0;v<h;v++) {
                float dy=inverseY(v+.5f,h,z);
                float inv=(PK_FIELD_DIST*h-PK_FIELD_COS*dy-PK_FIELD_SIN*z)/(PK_FIELD_DIST*h*PK_FIELD_MAG);
                assert(inv>0 && (prev<0||inv<prev));
                prev=inv;
                for(int u=0;u<w;u++){
                    float dx=pk_lens_ray_x(w,u+.5f,inv);
                    q=pk_lens_project(w,h,dx,dy,z,&x,&y);
                    assert(isfinite(q) && fabsf(x-u-.5f)<.001f && fabsf(y-v-.5f)<.001f);
                    samples++;
                }
            }
        }
        q=pk_lens_project(w,h,0,h*4,3*h,&x,&y);
        assert(isfinite(y) && isfinite(x) && q<=PK_FIELD_MAG/.32f+.0001f);
    }
    printf("Checked %d forward and inverse points, camera axis and near limit in nine views.\n", samples);
    return 0;
}
