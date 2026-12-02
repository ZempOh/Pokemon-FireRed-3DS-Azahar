"""Compile the exact patched Route 23 adapter with a synthetic live tile source."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
WINDOWS_CLANG = Path(r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\Llvm\x64\bin\clang.exe")
START = "struct RedRoute23VolumeContext {"
END = "static enum RedMaterial gbVoxelMaterial("


def main() -> None:
    compiler = str(WINDOWS_CLANG) if WINDOWS_CLANG.is_file() else shutil.which("clang") or shutil.which("cc")
    if not compiler:
        raise RuntimeError("A C11 compiler is required for the Route 23 adapter check")
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()
    source = args.source.read_text(encoding="utf-8")
    assert source.count(START) == 1 and source.count(END) == 1
    adapter = source.split(START, 1)[1].split(END, 1)[0]
    adapter = START + adapter
    harness = r'''
#include <stdbool.h>
#include <stdint.h>
#include <assert.h>
#include "pk_gen1_silhouette_volume.h"
struct VoxelView { int dummy; };
struct SolidTree { uint32_t art[2]; };
static uint32_t gbGen1BattleCrc=0x9f7fdd53u;
static uint8_t gbAttrSeen[256],gbTileAttr[256],gbAttrDefault;
static int boxes,mounds,leaf_boxes,only_checker;
static int voxelRiseAt(const struct VoxelView* v,int x,int y){(void)v;(void)x;(void)y;return 0;}
static uint32_t gbBgTileBase(unsigned tile,uint8_t attr){(void)attr;return tile;}
static int gbTilePixel(uint32_t base,int x,int y){
    int gx=(base==0x08 || base==0x18)?x+8:x;
    int gy=(base==0x17 || base==0x18)?y+8:y;
    int dx=gx-7,dy=gy-7;
    return !only_checker && dx*dx+dy*dy<49 ? 2+((gx+gy)&1) : ((gx+gy)&1);
}
static uint32_t gbBgColor(uint8_t attr,int pixel,uint32_t alpha,bool bg){
    (void)attr;(void)bg;assert(pixel>=2);return alpha|pixel|0x000a6030u;
}
static uint32_t climateLeafColor(uint32_t c){return c;}
static uint32_t climateMix(uint32_t a,uint32_t b,unsigned w){(void)b;(void)w;return a;}
static void voxelPropBox(const struct VoxelView* v,int x,int y,int w,int d,int z,int h,uint32_t color){
    (void)v;(void)x;(void)y;(void)w;(void)d;(void)z;(void)h;(void)color;
    ++boxes;if(h>=5)++leaf_boxes;
}
static void propMound(const struct VoxelView* v,const struct SolidTree* s,
    int x,int y,int z,float w,float h,int a,int b,int c,void* p){
    (void)v;(void)s;(void)x;(void)y;(void)z;(void)w;(void)h;
    (void)a;(void)b;(void)c;(void)p;++mounds;
}
'''
    harness += adapter
    harness += r'''
int main(void){
    struct VoxelView view={0};struct SolidTree shrub={{0xff408f50u,0xff60ab64u}};
    redRoute23Crown(&view,&shrub,8,4,0xff6a5136u,0x18170807u);
    assert(boxes>1 && leaf_boxes>0 && leaf_boxes<=58 && mounds==0);
    boxes=mounds=leaf_boxes=0;
    redRoute23Crown(&view,&shrub,8,4,0xff6a5136u,0x18170806u);
    assert(boxes==1 && leaf_boxes==0 && mounds==2);
    boxes=mounds=leaf_boxes=0;only_checker=1;
    redRoute23Crown(&view,&shrub,8,4,0xff6a5136u,0x18170807u);
    assert(boxes==1 && leaf_boxes==0 && mounds==2);
    only_checker=0;
    boxes=mounds=leaf_boxes=0;gbGen1BattleCrc=0xdeadbeefu;
    redRoute23Crown(&view,&shrub,8,4,0xff6a5136u,0x18170807u);
    assert(boxes==1 && leaf_boxes==0 && mounds==2);
    return 0;
}
'''
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp)
        (directory / "adapter.c").write_text(harness, encoding="utf-8")
        header = ROOT / "tools/scenery-geometry/scenery_silhouette_volume.h"
        (directory / "pk_gen1_silhouette_volume.h").write_text(
            header.read_text(encoding="utf-8").replace(
                "SCENERY_SILHOUETTE_VOLUME_H", "PK_GEN1_SILHOUETTE_VOLUME_H"), encoding="utf-8")
        exe = directory / "adapter.exe"
        subprocess.run([compiler, "-std=c11", "-Wall", "-Wextra", "-Werror",
                        str(directory / "adapter.c"), "-o", str(exe)], check=True)
        subprocess.run([str(exe)], check=True)
    print("Route 23 patched adapter: source volume, signature fallback, CRC fallback PASS")


if __name__ == "__main__":
    main()
