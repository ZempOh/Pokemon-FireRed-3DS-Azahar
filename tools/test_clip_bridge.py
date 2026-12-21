"""Test the private importer with original clips, a triangle and a one-pixel material."""
import tempfile, unittest
from scenery_clip_bridge import compile_route,digest,decode
from pathlib import Path
import struct,json,copy

class ClipBridgeTest(unittest.TestCase):
    def test_fixture(self):
        with tempfile.TemporaryDirectory() as root:
            self.convert(Path(root))

    def convert(self, p):
        origin=json.loads((Path(__file__).resolve().parents[1]/'tools/scenery_motion.json').read_text())
        pack=lambda fmt,*xs:struct.pack('<'+fmt,*xs)
        s=b'DSM3'+pack('6HfB3f',901,1,1,1,2,0,1,0,18,0,8)+b'\0'*700
        s+=pack('7h3i',-1,0,0,0,0,0,0,65536,65536,65536)
        s+=pack('HBBhBHHH',0,0,0,-1,0,0,3,3)
        for x,y in [(0,0),(3,5),(6,0)]:s+=pack('5h4B',x,y,0,0,0,0,0,127,0)
        s+=pack('3H',0,1,2)+pack('HHI',1,1,4)+bytes([255,158,49,255])
        for name,keys in origin['tracks'].items():
            count=len(keys)
            s+=pack('B',len(name))+name.encode()+pack('HHhB',count,0,-1,1)
            for ch in range(9):
                if ch in (0,1,5):s+=pack('B'+'h'*count,1,*[r[{0:2,1:1,5:0}[ch]] for r in keys])
                elif ch>5:s+=pack('Bi',0,65536)
                else:s+=pack('Bh',0,0)
        (p/'original.dsm').write_bytes(s)
        reqs=[dict(owner=901,sha256=digest(s),bone=0,subpixels_per_unit=1,slot=n,clip=n,path='original.dsm',permission='Original project test rig, no external assets') for n in ('Idle','Stride')]
        (p/'inputs.json').write_text(json.dumps(reqs,indent=2))
        recipe=copy.deepcopy(origin)
        recipe['tracks']={}
        converted,report=compile_route(p,reqs,recipe)
        assert converted==origin and all(len(c['clips'])==2 and c['mesh'][0]['triangles']==1 and c['textures'][0]['width']==1 for c in report)
        rejected=0
        for delta in [dict(sha256=''),dict(bone=2),dict(clip='fake'),dict(owner=902)]:
            try:decode(s,reqs[0]|delta)
            except ValueError:rejected+=1
        for raw in [s+b'\0', s[:-1],s[:24],b'NOPE'+s[4:]]:
            try:decode(raw,reqs[0]|dict(sha256=digest(raw)))
            except ValueError:rejected+=1
        for req in [reqs*2,[reqs[0]|dict(path='../original.dsm')],[reqs[0]|dict(permission='')]]:
            try:compile_route(p,req,copy.deepcopy(origin))
            except ValueError:rejected+=1
        assert rejected==11

if __name__ == '__main__':
    unittest.main()
