"""Exercise the compiled Route 120 foam admission used by the ordered renderer."""
from argparse import ArgumentParser
from pathlib import Path
import json
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
WINDOWS_CLANG = Path(r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\Llvm\x64\bin\clang.exe")


def actual_statement(source, name):
    pattern = rf"const bool {name} = [^;]+;"
    match = re.findall(pattern, source)
    assert len(match) == 1, name
    return match[0]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()
    src = args.source.read_text(encoding="utf-8")
    place = src.index("// The PPU's OBJ layer:")
    obj = src[place:src.index("\nstatic ", src.index("static void drawObjects(",place)+1)]
    map_header = re.search(r'const uint32_t mapHeader = [^;]+;', obj).group()
    map_owner = actual_statement(obj, "route120UpperPond")
    piece_owner = actual_statement(obj, "route120PondFoam")
    clip_start = obj.index("if (route120PondFoam &&")
    clip_end = obj.index("continue;", clip_start)
    clip = obj[clip_start:clip_end] + "return false;"
    profile = json.loads((ROOT/"tools/scenery_profiles.json").read_text(encoding="utf-8-sig"))
    record = profile["modern_route120_upper_pond_foam"]
    crc, layout = int(record["rom_crc32"], 16), int(record["layout"],16)
    group, number = record["map"]
    width, height = record["dimensions"]
    foam = record["oam"]
    tile, pal = foam["tile"],foam["palette"]
    bw,bh = foam["bounds"]
    max_y = foam["exclusive_native_screen_y"]
    expected_rise = record["rise"]
    first_row,last_row = record["clip_map_rows"]
    first_pixel = record["clip_top_pixel_inset"]
    first_below = (last_row-first_row)*16
    assert f"if (route120PondFoam) z={expected_rise};" in obj
    template = """
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#define MAP_OFFSET 7
struct Snap { int group, num, width, height; };
struct Piece { int world, actor, tile, pal, y; };
enum { PK_WIDE_MAP_HEADER };
static uint32_t C[1];
static uint32_t r32(uint32_t pointer) { return pointer; }
static int voxelY(bool voxel, int y, int height) { assert(voxel); return y-height; }

static bool nativeProjection(uint32_t solidRom, uint32_t layout, bool voxel,
                             const struct Snap* s, const struct Piece* p,
                             int bw, int bh, int sy, int baseline, int* z) {
    int i=0, cy=(MAP_OFFSET+FIRST_MAP_ROW)*16;
    C[PK_WIDE_MAP_HEADER]=layout;
    SOURCE_MAP_HEADER
    SOURCE_MAP_OWNER
    SOURCE_PIECE_OWNER
    *z=baseline;
    if (route120PondFoam) *z=EXPECTED_RISE;
    SOURCE_CLIP
    return true;
}
"""
    harness = template.replace("SOURCE_MAP_HEADER", map_header).replace("SOURCE_MAP_OWNER",map_owner).replace("SOURCE_PIECE_OWNER",piece_owner)
    harness = harness.replace("SOURCE_CLIP",clip).replace("EXPECTED_RISE",str(expected_rise))
    harness = harness.replace("FIRST_MAP_ROW",str(first_row))
    harness += f"""
#define CRC {crc}u
#define LAYOUT {layout}u
#define MAX_Y {max_y}
#define RISE {expected_rise}
int main(void) {{
    struct Snap s={{ {group},{number},{width},{height} }};
    struct Piece p={{1,0,{tile},{pal},MAX_Y-1}};
    int z=0;
    assert(nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh},{first_pixel},12,&z) && z==RISE);
    assert(nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh},{first_below-1},12,&z) && z==RISE);
    assert(!nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh},{first_pixel-1},12,&z));
    assert(!nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh},{first_below},12,&z));
    assert(nativeProjection(CRC,LAYOUT,false,&s,&p,{bw},{bh},{first_pixel-1},12,&z) && z==12);
    assert(nativeProjection(CRC^1,LAYOUT,true,&s,&p,{bw},{bh},{first_pixel-1},12,&z) && z==12);
    assert(nativeProjection(CRC,LAYOUT^4,true,&s,&p,{bw},{bh},{first_pixel-1},12,&z) && z==12);
    s.group^=1;
    assert(nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh},{first_pixel-1},12,&z) && z==12);
    s.group^=1;
    s.num^=1;
    assert(nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh},{first_pixel-1},12,&z) && z==12);
    s.num^=1;
    s.width^=1;
    assert(nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh},{first_pixel-1},12,&z) && z==12);
    s.width^=1;
    s.height^=1;
    assert(nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh},{first_pixel-1},12,&z) && z==12);
    s.height^=1;
    p.world=0;
    assert(nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh},{first_pixel-1},12,&z) && z==12);
    p.world=1;
    p.actor=1;
    assert(nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh},{first_pixel-1},12,&z) && z==12);
    p.actor=0;
    p.tile^=1;
    assert(nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh},{first_pixel-1},12,&z) && z==12);
    p.tile^=1;
    p.pal^=1;
    assert(nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh},{first_pixel-1},12,&z) && z==12);
    p.pal^=1;
    assert(nativeProjection(CRC,LAYOUT,true,&s,&p,{bw}-1,{bh},{first_pixel-1},12,&z) && z==12);
    assert(nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh}-1,{first_pixel-1},12,&z) && z==12);
    p.y=MAX_Y;
    assert(nativeProjection(CRC,LAYOUT,true,&s,&p,{bw},{bh},{first_pixel-1},12,&z) && z==12);
    return 0;
}}
"""
    compiler = str(WINDOWS_CLANG) if WINDOWS_CLANG.is_file() else shutil.which("clang") or shutil.which("cc")
    if not compiler:
        raise RuntimeError("A C11 compiler is required for the Route 120 foam test")
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp)
        cfile = directory/"route120_foam.c"
        program = directory/"route120_foam.exe"
        cfile.write_text(harness,encoding="utf-8")
        subprocess.run([compiler,"-std=c11","-Wall","-Wextra","-Werror",str(cfile),"-o",str(program)],
                       cwd=directory,check=True)
        subprocess.run([str(program)],cwd=directory,check=True)
    print("Modern Route 120 foam guard, clipping bounds, and native/lower-pond bypass passed")


if __name__ == "__main__":
    main()
