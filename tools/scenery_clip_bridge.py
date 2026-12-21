"""Local, hash-bound DSM3 motion bridge for user-provided rigs.
Format and track decoding adapted with permission from scottcandy34,
Dramatic Shape Voxel Mod, lib/StadiumPack.lua at 33dea39d52a36641bca9499ad8ad59774ac183ae.
Does not load scripts, use the network or read from any game cartridge.
"""
from pathlib import Path
import struct, json, hashlib, sys, argparse, math
from scenery_animation_profiles import validate_tracks

def ensure(ok, label):
    if not ok: raise ValueError(label)

def digest(b): return hashlib.sha256(b).hexdigest()

class Cursor:
    def __init__(self, raw):
        self.raw, self.i = raw, 0
    def span(self, size):
        start = self.i
        self.i += size
        ensure(0 <= size and self.i <= len(self.raw), 'truncated data')
        return self.raw[start:self.i]
    def take(self, fmt):
        layout = struct.Struct('<'+fmt)
        return layout.unpack(self.span(layout.size))
    def count(self): return self.take('H')[0]
    def byte(self): return self.take('B')[0]

def decode(blob, request):
    ensure(len(blob) <= 32*1024*1024 and digest(blob) == request['sha256'], 'unreviewed source')
    c = Cursor(blob)
    ensure(c.span(4) == b'DSM3', 'unknown container')
    owner, bones, prims, textures, animations, aux = c.take('6H')
    ensure(owner == request['owner'] and 0 < bones <= 256 and 0 < animations <= 1024, 'wrong rig')
    root, static, height, floor, radius = c.take('fB3f')
    ensure(all(math.isfinite(f) for f in [root,height,floor,radius]) and root > 0 and height > 0, 'invalid bounds')
    ensure(not static, 'static source')
    c.span(165*4 + 20*2)
    skeleton = []
    for i in range(bones):
        row = c.take('7h3i')
        ensure(-1 <= row[0] < i, 'bad parent')
        skeleton.append(row)
    meshes, images = [], []
    for _ in range(prims):
        start = c.i
        tex, cull, blend, anim, count = c.take('HBBhB')
        ensure(tex == 65535 or tex < textures, 'unknown material')
        c.span(count * 3)
        c.span(c.count()*2)
        nv, ni = c.take('2H')
        vertices=c.span(14*nv)
        indices=c.span(2*ni)
        ensure(all(x < bones for x in vertices[13::14]), 'bone binding')
        ensure(ni%3 == 0 and all(i < nv for i, in struct.iter_unpack('<H',indices)), 'indices')
        meshes.append(dict(offset=start, length=c.i-start, material=tex, vertices=nv, triangles=ni//3,
                           sha256=digest(blob[start:c.i])))
    for _ in range(textures):
        w,h,n = c.take('HHI')
        ensure(w>0 and h>0 and n==4*w*h, 'texture bounds')
        images.append(dict(offset=c.i, width=w, height=h, sha256=digest(c.span(n))))
    clips=[]
    keys=None
    chosen=request['bone']
    ensure(0<=chosen<bones, 'unknown joint')
    for _ in range(animations):
        name=c.span(c.byte()).decode('utf8')
        length,loop,side=c.take('HHh')
        ensure(0 < length <= 4096, 'duration')
        selected=name==request['clip']
        if selected:
            ensure(keys is None and 2 <= length <= 120 and loop==0, 'choose a short zero-origin loop')
        start=c.i
        for b in range(bones):
            if not c.byte(): continue
            streams=[]
            for channel in range(9):
                n=length if c.byte() else 1
                raw=c.span(n*(2 if channel<6 else 4))
                if selected and b==chosen:
                    a=struct.unpack('<'+str(n)+('h' if channel<6 else 'i'),raw)
                    streams.append(a if n>1 else a*length)
            if streams:
                scale=request['subpixels_per_unit']
                ensure(isinstance(scale,int) and 1<=scale<=256,'integer scale')
                # Rotation around Z, elevation and horizontal travel relative to the bind pose.
                def angle(v):return (v+32768)%65536-32768
                t=skeleton[b]
                keys=[[angle(r-t[6]),(y-t[2])*scale,(x-t[1])*scale] for r,y,x in zip(streams[5],streams[1],streams[0])]
        clips.append(dict(name=name,keys=length,loop=loop,offset=start,bytes=c.i-start))
    for _ in range(aux):
        frames,loop,n=c.take('HHH')
        for _ in range(n): c.span(c.count()*2)
    ensure(c.i==len(blob) and keys is not None, 'missing animation, joint or unexpected trailer')
    return dict(owner=owner,sha256=digest(blob),bones=bones,mesh=meshes,textures=images,clips=clips),keys

def compile_route(folder,registry,recipe):
    catalog=[]
    slots=set()
    for req in registry:
        path=(folder/req['path']).resolve()
        ensure(path.is_relative_to(folder.resolve()) and path.suffix.lower()=='.dsm','invalid source path')
        ensure(path.stat().st_size<=32*1024*1024 and req['permission'].strip(), 'source record')
        slot=req['slot']
        ensure(slot in ('Stride','Idle') and slot not in slots, 'ambiguous target')
        slots.add(slot)
        data,clip=decode(path.read_bytes(),req)
        data.update(slot=slot,clip=req['clip'],bone=req['bone'],permission=req['permission'])
        recipe['tracks'][slot]=clip
        catalog.append(data)
    ensure(slots,'no inputs')
    validate_tracks(recipe['tracks'])
    return recipe,catalog

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('base',type=Path)
    parser.add_argument('out',type=Path)
    a=parser.parse_args()
    read=lambda path:json.loads(path.read_text('utf-8-sig'))
    recipe,log=compile_route(a.manifest.parent,read(a.manifest),read(a.base))
    a.out.mkdir(exist_ok=False)
    for name,data in [('scenery_motion',recipe),('private-inventory',log)]:
        (a.out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    print(len(log),'motion bindings. Catalogued geometry and textures stay in the local source.')
