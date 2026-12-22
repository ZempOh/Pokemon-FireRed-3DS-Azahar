/* Build with the patched Android C sources, once per PK_SCULPT_TEST value. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <time.h>
#include <string.h>
#include "pk_miniature.h"

enum { W = 128, H = 96 };
static uint32_t frame[W*H], z[W*H], palette[16];
static uint32_t tiles[4*(2+160*180)];
static uint64_t digest = 14695981039346656037ULL;

static void collect(const uint32_t *src, size_t n) {
    for (size_t i=0; i<n; ++i) digest = (digest ^ src[i]) * 1099511628211ULL;
}

static int draw(int kind, int pose, int mirror, int lens) {
    pk_mini_begin();
    pk_mini_lens(W,H,lens);
    if (!pk_mini_queue(kind,pose,mirror,64,64,512,palette)) return 0;
    pk_mini_finish(frame,z,W,H,0xdd88761c);
    return 1;
}

int main(void) {
    for (unsigned i=0; i<16; ++i) palette[i]=0xff000000u | (0xffffffu & (i*0x15738bu));
    int cases=0;
    for(int kind=1;kind<=16;++kind) for(int lens=0;lens<=1;++lens)
    for(int pose=0;pose<9;++pose) for(int mirror=0;mirror<=1;++mirror) {
        for(int i=0;i<W*H;++i) {
            frame[i]=0x88000000u | ((i*0x94371u) & 0xffffffu);
            z[i]=i%17 ? 1 : UINT32_MAX;
        }
        if(!draw(kind,pose,mirror,lens)) return 2;
        for(int i=0;i<W*H;i+=17)
            if(frame[i]!=(0x88000000u | ((i*0x94371u) & 0xffffffu))) return 3;
        if(pk_mini_export(tiles,sizeof tiles,frame,W,H)!=1) return 4;
        collect(frame,W*H);
        collect(tiles,2+160*180);
        ++cases;
    }
    printf("%d cases, output fingerprint %016llx\n",cases,(unsigned long long)digest);
    for(int i=0;i<30;++i) if(!draw(1,i%9,0,1))return 5;
    const int frames=3000;
    clock_t start=clock();
    for(int i=0;i<frames;++i) if(!draw(1,i%9,0,1))return 6;
    printf("%.1f microseconds per actor draw\n",1e6*(clock()-start)/CLOCKS_PER_SEC/frames);
    return 0;
}
