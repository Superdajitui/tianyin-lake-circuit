"""Run in Blender's scripting environment. See README.md for prerequisites."""
import gzip,hashlib,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
for p in (HERE.parent/'njit24', HERE.parent/'njit25', HERE.parent/'njit26', HERE.parent/'njit27', HERE):
    if str(p) in sys.path:sys.path.remove(str(p))
    sys.path.insert(0,str(p))
import world,mesh,architecture,cykit,precinct,cuiyuan,perimeter,lakeside,landmarks,patchground,sports28,places28
from world import ROOT,H,land

def build():
    start=time.monotonic()
    perimeter.grade()
    lakeside.grade()
    places28.grade()
    sports28.grade()
    world.paths={width:world.union_all(lines).buffer(width/2,quad_segs=3) for width,lines in world.roads.items()}
    world.street=world.union_all(list(world.paths.values()))
    # Load the landscape after updating the shore geometry.
    import landscape,roads28
    roads28.submerged=world.lake.intersection(world.causeway.buffer(79))
    world.surface()
    def additions():
        lakeside.build()
        return landmarks.build()|perimeter.build()|places28.build()
    architecture.build(lambda:cuiyuan.build(additions),landmarks)
    trees=landscape.bake(roads28,include_pier=False)+sum(1 for x,y,h,r in precinct.shades if h>3)
    patchground.plaza()
    patchground.roads()
    out=ROOT/'NJIT-28.glb'
    triangles=mesh.export(out,'NJIT Jiangning V28 / Blender')
    data=out.read_bytes()
    payload=gzip.compress(data,6,mtime=0)
    digest=hashlib.sha256(data).hexdigest()
    folder=ROOT/'assets/campus-v28'
    folder.mkdir(exist_ok=True)
    parts=[]
    for i in range(0,len(payload),320000):
        name='part-%02d.bin'%len(parts)
        part=payload[i:i+320000]
        (folder/name).write_bytes(part)
        parts.append([name,len(part)])
    manifest=dict(version=28,parts=parts,bytes=len(payload),unpackedBytes=len(data),
                  sha256=digest,triangles=triangles,trees=trees,gateCount=len(perimeter.gates),
                  ringMetres=round(perimeter.ring.length,2),ringClosed=perimeter.ring.is_ring,
                  roadChecks=roads28.checks,relief=places28.relief(),elevation=[float(H[land].min()),float(H[land].max())])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({**manifest,'parts':len(parts)}))
    assert len(architecture.stats)>=75 and trees>=1800 and len(parts)<=80 and len(data)<70e6
    print('Building groups',len(architecture.stats),'seconds',round(time.monotonic()-start,2))
if __name__=='__main__':build()
