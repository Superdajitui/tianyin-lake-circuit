"""Run in Blender's scripting environment. See README.md for prerequisites."""
import gzip,hashlib,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
for p in (HERE.parent/'njit24', HERE.parent/'njit25', HERE.parent/'njit26', HERE.parent/'njit27', HERE.parent/'njit28', HERE.parent/'njit30', HERE.parent/'njit32', HERE):
    if str(p) in sys.path:sys.path.remove(str(p))
    sys.path.insert(0,str(p))
import world,mesh,architecture,cykit,precinct,cuiyuan,perimeter,lakeside,landmarks,patchground,sports32,places32
from world import ROOT,H,land

def build():
    start=time.monotonic()
    perimeter.grade()
    lakeside.grade()
    places32.grade()
    sports32.grade()
    import site32
    site32.grade()
    import axis32
    axis32.footways()
    print("Road slopes (%)",site32.diagnostics())
    world.paths={width:world.union_all(lines).buffer(width/2,quad_segs=3) for width,lines in world.roads.items()}
    world.street=world.union_all(list(world.paths.values()))
    # Load the landscape after updating the shore geometry.
    import landscape,roads28
    roads28.submerged=world.lake.intersection(world.causeway.buffer(79))
    world.surface()
    def additions():
        lakeside.build()
        return landmarks.build()|perimeter.build()|places32.build()
    architecture.build(lambda:cuiyuan.build(additions),landmarks)
    # Retain the same ten pairs and planting seed. Keep the stair and the crossing open.
    rows=[287.7,299.7,305.3,312.15,318.0,325.2,337.5,343.0,350.7,359.0]
    trees=landscape.bake(roads28,include_pier=False,axis_rows=rows)+sum(1 for x,y,h,r in precinct.shades if h>3)
    patchground.plaza()
    patchground.roads()
    import roads32
    roads32.finish()
    import solar32
    out=ROOT/'NJIT-33.glb'
    triangles=mesh.export(out,'NJIT Jiangning V33 / Blender')
    data=out.read_bytes()
    payload=gzip.compress(data,6,mtime=0)
    digest=hashlib.sha256(data).hexdigest()
    folder=ROOT/'assets/campus-v33'
    folder.mkdir(exist_ok=True)
    parts=[]
    checksums=[]
    for i in range(0,len(payload),320000):
        name='part-%02d.bin'%len(parts)
        part=payload[i:i+320000]
        (folder/name).write_bytes(part)
        parts.append([name,len(part)])
        checksums.append(hashlib.sha256(part).hexdigest())
    manifest=dict(version=33,solarTables=solar32.counts,bellNorth=axis32.BELL,parts=parts,partSHA256=checksums,bytes=len(payload),unpackedBytes=len(data),
                  sha256=digest,triangles=triangles,trees=trees,gateCount=len(perimeter.gates),
                  ringMetres=round(perimeter.ring.length,2),ringClosed=perimeter.ring.is_ring,
                  roadChecks=roads28.checks,roadGrades=site32.diagnostics(),relief=places32.relief(),elevation=[float(H[land].min()),float(H[land].max())])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({**manifest,'parts':len(parts)}))
    assert len(architecture.stats)>=75 and trees>=1800 and len(parts)<=80 and len(data)<70e6
    print('Building groups',len(architecture.stats),'seconds',round(time.monotonic()-start,2))
if __name__=='__main__':build()
