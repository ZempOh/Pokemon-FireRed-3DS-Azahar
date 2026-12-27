"""Exercise the same render-only motion used in the Android app, without ROMs."""
import argparse
from pathlib import Path
import subprocess
import tempfile

# Test the real C implementation up to the start of the voxel/material renderer.
# Use a deterministic pair of linked maps and one non-neighbor.
CLASSIC = r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
HEADER
static bool guestShift(int g, int m, int tg, int tm, int *x, int *y) {
    *x = (m - tm) * 10;
    *y = 0;
    return g == tg && abs(m - tm) == 1;
}
int main(void) {
    visitorPosition(1,2,7,8,1,1000);
    visitorPosition(1,2,8,9,4,1250);
    struct GuestSpot p=guestSpot(1320);
    visitorPosition(1,2,8,9,1,1320);
    struct GuestSpot q=guestSpot(1320);
    if (p.x!=q.x || p.y!=q.y) {
        fprintf(stderr,"corner jumped from %d,%d to %d,%d on turn\n",p.x,p.y,q.x,q.y);
        return 1;
    }
    assert(guest.at==1250 && p.x==7*16 && p.y==8*16+8);
    assert(guestSpot(1700).facing==1 && !guestSpot(1700).stride);
    visitorPosition(1,2,9,9,0,2000);
    assert(guestSpot(2700).facing==4);
    visitorPosition(1,3,0,9,4,3000);
    assert(guestSpot(3000).x==-16 && guestSpot(3500).x==0);
    assert(guestOn(1,2,3500,&p) && p.x==160);
    assert(!guestOn(2,3,3500,&p));
    visitorPosition(1,8,22,21,1,3600);
    assert(guestSpot(3600).x==22*16);
    visitorPosition(1,8,1,1,2,3800);
    assert(guestSpot(3800).y==16);
    visitorPosition(1,8,1,7,2,4800);
    assert(guestSpot(4800).y==112);
    visitorPosition(-1,0,0,0,0,5000);
    assert(!guestOn(1,8,5050,&p));
    visitorPosition(1,2,16384,2,1,5250);
    assert(!guest.active);
    int count=0;
    for(int dx=-2;dx<=2;dx++) for(int dy=-2;dy<=2;dy++)
    for(int first=1;first<=4;first++) for(int last=1;last<=4;last++) {
        if(!dx && !dy) continue;
        guest.active=false;
        visitorPosition(1,1,4,4,2,1000);
        visitorPosition(1,1,4+dx,4+dy,first,1250);
        const unsigned pace=guest.pace;
        p=guestSpot(1250);
        for(unsigned n=1;n<=pace;n++) {
            const int t=1250+n;
            q=guestSpot(t);
            assert(abs(q.x-p.x)+abs(q.y-p.y)<=1);
            if(n==pace/3) {
                visitorPosition(1,1,4+dx,4+dy,last,t);
                assert(q.x==guestSpot(t).x && q.y==guestSpot(t).y);
            }
            p=q;
        }
        assert(q.x==(4+dx)*16 && q.y==(4+dy)*16 && q.facing==last && !q.stride);
        count++;
    }
    printf("PASS classic motion: %d paths plus adjacent maps, invalidation and warp\n",count);
}
"""
DS = r"""
#include "nds/pk_guest_motion.h"
#include <cassert>
#include <cstdio>
static double arc(double a,double b) {
    return std::fabs(std::remainder(a-b,2*PkGuestMotion::pi));
}
int main() {
    PkGuestMotion p;
    int count=0;
    for(int dx=-4;dx<=4;dx++) for(int dz=-4;dz<=4;dz++)
    for(int first=0;first<=4;first++) for(int last=0;last<=4;last++) {
        if(std::abs(dx)+std::abs(dz)>4) continue;
        p.report(10,10,3,false);
        p.report(10+dx,10+dz,first,true);
        const bool route=p.horizontalLast;
        for(int n=0;n<72;n++) {
            double x=p.x,z=p.z,h=p.heading;
            if(n>=2) p.report(10+dx,10+dz,last,true);
            assert(p.horizontalLast==route && p.x==x && p.z==z);
            const double swing=p.advance();
            assert((p.x==x || p.z==z) && std::abs(p.x-x)+std::abs(p.z-z)<=6.00001);
            assert(arc(h,p.heading)<=p.pi/4+1e-6);
            assert(std::abs(swing)<=2 && p.stride>=0 && p.stride<32);
        }
        assert(p.x==168+dx*16 && p.z==168+dz*16 && p.advance()==0);
        if(last) assert(arc(p.heading,p.angle(last))<1e-6);
        count++;
    }
    p.report(0,0,3,false);
    p.report(0,0,2,true);
    p.advance(); p.advance();
    assert(arc(p.heading,p.pi)<1e-6);
    p.report(1,0,99,true);
    for(int n=0;n<32;n++) p.advance();
    assert(arc(p.heading,p.pi/2)<1e-6);
    p.report(6,0,1,true);
    assert(p.x==104 && p.stride==0 && p.advance()==0);
    p.report(6,1,4,false);
    assert(p.z==24 && p.stride==0 && p.heading==p.pi/2);
    printf("PASS DS motion: %d paths plus heading wrap, fallback, warp and reconnect\n",count);
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="root containing app/src/main/cpp")
    parser.add_argument("--zig", default="zig")
    parser.add_argument("--classic-only", action="store_true")
    args = parser.parse_args()
    cpp = args.source.resolve() / "app/src/main/cpp"
    header = (cpp / "pk_adventure_visitor.h").read_text(encoding="utf-8")
    header = header[:header.index("/** A fade or the weather")].replace("#pragma once", "")
    with tempfile.TemporaryDirectory() as tmp:
        for driver, name, code in [
            ("cc", "classic.c", CLASSIC.replace("HEADER", header)),
            ("c++", "ds.cpp", DS),
        ]:
            if driver == "c++" and args.classic_only:
                continue
            case = Path(tmp, name)
            case.write_text(code, encoding="utf-8")
            exe = case.with_suffix(".exe")
            subprocess.run([args.zig, driver, "-O1", "-I", cpp, case, "-o", exe],
                           check=True, cwd=tmp)
            subprocess.run([exe], check=True, cwd=tmp)


if __name__ == "__main__":
    main()
