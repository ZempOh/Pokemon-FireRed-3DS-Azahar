#include <assert.h>
#include <stdio.h>
#include "pk_battle_volume.h"
static struct BattleVolumePixel screen[136*136];
static unsigned char art[2048],mask[64][64];
static int seen[136*136],queue[136*136];
int main(void){
 for(int dir=-1;dir<=1;dir+=2){
  memset(art,0,sizeof art);
  for(int i=0;i<19;i++){
   int x=32+i*dir,y=20+i;
   art[(y/8*8+x/8)*32+y%8*4+x%8/2]|=3<<((x&1)*4);
  }
  for(int scale=1;scale<=2;scale++){
   int w=68*scale;
   for(int angle=-2;angle<=2;angle++){
    battleVolumeRaster(screen,scale,mask,art,.03f*angle,.01f*angle,false,NULL,true);
    memset(seen,0,sizeof seen);
    int n=0,regions=0;
    for(int i=0;i<w*w;i++){
     if(!screen[i].ink)continue;
     assert(screen[i].ink==3);
     n++;
     if(seen[i])continue;
     regions++;
     int last=1;queue[0]=i;seen[i]=1;
     for(int j=0;j<last;j++)for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
      int k=queue[j]+dy*w+dx;
      if(k>=0&&k<w*w&&!seen[k]&&screen[k].ink){seen[k]=1;queue[last++]=k;}
     }
    }
    printf("direction %d scale %d angle %d ink %d components %d\n",dir,scale,angle,n,regions);
    if(regions!=1)return 1;
   }
  }
 }
}
