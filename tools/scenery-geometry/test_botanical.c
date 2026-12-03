#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "scenery_plant_geometry.h"
typedef struct {long x,y,z;} Point;
typedef struct {Point a,b;int count;} Edge;
static Edge edges[1000];static int used,triangles,trellisMode;static double volume;static float maxX;
static double component[10];
static int rounded;
typedef struct { unsigned inks; int triangles; float rimWidth, leafWidth; } UrnCheck;
static int cmp(Point a,Point b){if(a.x!=b.x)return a.x<b.x?-1:1;if(a.y!=b.y)return a.y<b.y?-1:1;return a.z==b.z?0:a.z<b.z?-1:1;}
static Point point(const SceneryPlantVertex*p){return(Point){lroundf(p->x*10000),lroundf(p->y*10000),lroundf(p->z*10000)};}
static void edge(Point a,Point b){
 if(cmp(a,b)>0){Point t=a;a=b;b=t;}
 for(int i=0;i<used;i++)if(cmp(a,edges[i].a)==0&&cmp(b,edges[i].b)==0){edges[i].count++;return;}
 assert(used<1000);edges[used++]=(Edge){a,b,1};
}
static void emit(void*ctx,const SceneryPlantVertex*a,const SceneryPlantVertex*b,const SceneryPlantVertex*c){
 (void)ctx;const SceneryPlantVertex*p[]={a,b,c};triangles++;
 for(int i=0;i<3;i++){
  assert(isfinite(p[i]->x)&&isfinite(p[i]->y)&&isfinite(p[i]->z));
 assert(p[i]->y>=0&&p[i]->y<=28&&fabsf(p[i]->x)<=(trellisMode?24.0f:8.1f)&&fabsf(p[i]->z)<=8.1f);
  assert(p[i]->ink<6);
  if(p[i]->x>maxX)maxX=p[i]->x;
 }
 edge(point(a),point(b));edge(point(b),point(c));edge(point(c),point(a));
 double part=(a->x*(b->y*c->z-b->z*c->y)+a->y*(b->z*c->x-b->x*c->z)+a->z*(b->x*c->y-b->y*c->x))/6.;
 volume+=part;component[triangles<=64?0:triangles<=80?1:rounded?2:2+(triangles-81)/8]+=part;
}

static void emitUrn(void *ctx, const SceneryPlantVertex *a,
                    const SceneryPlantVertex *b, const SceneryPlantVertex *c) {
    UrnCheck *check = ctx;
    const SceneryPlantVertex *vertices[] = {a, b, c};
    const float ux = b->x - a->x, uy = b->y - a->y, uz = b->z - a->z;
    const float vx = c->x - a->x, vy = c->y - a->y, vz = c->z - a->z;
    const float area2 = hypotf(hypotf(uy*vz - uz*vy, uz*vx - ux*vz), ux*vy - uy*vx);
    assert(isfinite(area2) && area2 > 0.001f);
    for (int i = 0; i < 3; ++i) {
        const SceneryPlantVertex *p = vertices[i];
        assert(p->y >= 0 && p->y <= 28 && fabsf(p->x) <= 8 && fabsf(p->z) <= 8);
        assert(p->ink < 8);
        check->inks |= 1u << p->ink;
        const float width = fmaxf(fabsf(p->x), fabsf(p->z));
        if (p->ink == 4) check->rimWidth = fmaxf(width, check->rimWidth);
        if (p->ink == 0) check->leafWidth = fmaxf(width, check->leafWidth);
    }
    ++check->triangles;
}

static float roomEdgeMax,roomEdgeMin;
static void inspectRoomEdge(void *ctx,const SceneryPlantVertex *a,
                            const SceneryPlantVertex *b,const SceneryPlantVertex *c) {
 (void)ctx;
 const SceneryPlantVertex *v[3]={a,b,c};
 for(int i=0;i<3;i++)if(v[i]->ink<3) {
  float after=SceneryPlant_InwardRoomEdgeX(v[i]->x,v[i]->z,v[i]->y,28,1,v[i]->ink)+v[i]->z*.25f;
  if(after>roomEdgeMax)roomEdgeMax=after;
  if(after<roomEdgeMin)roomEdgeMin=after;
 }
}
static void emitTrellis(void *ctx,const SceneryPlantVertex *a,
                        const SceneryPlantVertex *b,const SceneryPlantVertex *c) {
 SceneryPlantVertex v[3]={*a,*b,*c};
 for(int i=0;i<3;i++)
  v[i].x=SceneryPlant_InwardRoomEdgeX(v[i].x,v[i].z,v[i].y,28,1,v[i].ink);
 emit(ctx,&v[0],&v[1],&v[2]);
}

int main(void){
 /* Exact Oldale room: native rightmost x=9 is VMap x=16 after offset 7. */
 assert(SceneryPlant_IsRightmostNativeColumn(16,10,7));
 assert(!SceneryPlant_IsRightmostNativeColumn(9,10,7));
 assert(!SceneryPlant_IsRightmostNativeColumn(15,10,7));
 assert(!SceneryPlant_IsRightmostNativeColumn(17,10,7));
 assert(!SceneryPlant_IsRightmostNativeColumn(16,0,7));
 SceneryPlant_Emit(NULL,emit,28,16);
 for(int i=0;i<used;i++)assert(edges[i].count==2);
 assert(volume>0&&triangles<=160);
 for(int i=0;i<10;i++)assert(component[i]>0);
 printf("Botanical family: %d triangles, %d closed edges, positive volume %.3f; bounds/materials passed\n",triangles,used,volume);
 used=triangles=0;volume=0;rounded=1;memset(edges,0,sizeof(edges));memset(component,0,sizeof(component));
 SceneryPlant_EmitStyle(NULL,emit,28,16,1);
 for(int i=0;i<used;i++)assert(edges[i].count==2);
 for(int i=0;i<3;i++)assert(component[i]>0);
 assert(triangles==128);
 printf("Rounded topiary: %d triangles, %d closed edges; bounds/materials passed\n",triangles,used);
 used=triangles=0;volume=0;maxX=0;rounded=0;memset(edges,0,sizeof(edges));memset(component,0,sizeof(component));
 /* The Modern Emerald second crown is tested at its actual 16 px profile. */
 SceneryPlant_EmitModernDenseLeaves(NULL,emit,28,16);
 for(int i=0;i<used;i++)assert(edges[i].count==2);
 assert(triangles==64&&fabs(volume)>1);
 assert(maxX<=7.6f&&maxX-3.0f<=4.6f); /* right-wall leaf lean, pot stays put */
 printf("Modern dense leaves: %d triangles, %d closed edges; 16 px bounds passed\n",triangles,used);
 roomEdgeMax=roomEdgeMin=0;
 SceneryPlant_EmitStyle(NULL,inspectRoomEdge,28,16,0);
 SceneryPlant_EmitModernDenseLeaves(NULL,inspectRoomEdge,28,16);
 assert(roomEdgeMax<=0.5f&&roomEdgeMin<=-16.0f);
 assert(fabsf(SceneryPlant_InwardRoomEdgeX(0,0,28*.27f,28,1,2)+6)<.01f);
 assert(SceneryPlant_InwardRoomEdgeX(0,0,28*.70f,28,1,2)<-8);
 assert(SceneryPlant_InwardRoomEdgeX(7.5f,7.5f,28*.7f,28,0,0)==7.5f);
 assert(SceneryPlant_InwardRoomEdgeX(0,0,28*.7f,28,1,3)==-6);
 used=triangles=0;volume=0;trellisMode=1;memset(edges,0,sizeof(edges));memset(component,0,sizeof(component));
 SceneryPlant_EmitStyle(NULL,emitTrellis,28,16,0);
 for(int i=0;i<used;i++)assert(edges[i].count==2);
 assert(triangles==144&&volume>0);
 used=triangles=0;volume=0;memset(edges,0,sizeof(edges));memset(component,0,sizeof(component));
 SceneryPlant_EmitModernDenseLeaves(NULL,emitTrellis,28,16);
 for(int i=0;i<used;i++)assert(edges[i].count==2);
 assert(triangles==64&&fabs(volume)>1);
 trellisMode=0;
 printf("Modern wall-leaning canopy: projected right %.2f, inward reach %.2f; closed volumes and inward pot anchor\n",
        roomEdgeMax,roomEdgeMin);
 UrnCheck urn = {0};
 SceneryPlant_EmitUrn(&urn, emitUrn, 28, 16);
 assert(urn.triangles == 192 && urn.inks == 0xff);
 assert(urn.rimWidth > 6.5f && urn.leafWidth > urn.rimWidth);
 printf("Stoneware urn: %d nondegenerate triangles, eight source inks and raised foliage passed\n", urn.triangles);
}
