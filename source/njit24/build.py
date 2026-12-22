"""Build the standalone browse GLB, then emit deterministic, short HTTP requests."""
import gzip
import hashlib
import json
from pathlib import Path
import architecture, mesh, landscape
from world import ROOT, H, raw, land, surface

def build():
    surface()
    architecture.build()
    trees=landscape.bake()
    out=ROOT/'campus24.glb'
    triangles=mesh.export(out)
    data=out.read_bytes()
    payload=gzip.compress(data,6,mtime=0)
    digest=hashlib.sha256(data).hexdigest()
    folder=ROOT/'assets/campus-v24'
    folder.mkdir(exist_ok=True)
    parts=[]
    for i in range(0,len(payload),320000):
        name='part-%02d.bin'%len(parts)
        part=payload[i:i+320000]
        (folder/name).write_bytes(part)
        parts.append([name,len(part)])
    manifest=dict(version=24,parts=parts,bytes=len(payload),unpackedBytes=len(data),
                  sha256=digest,triangles=triangles,trees=trees,
                  elevation=[float(H[land].min()),float(H[land].max())])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({**manifest,'parts':len(parts)}))
    assert triangles<950000 and len(architecture.stats)>=72 and trees>=1800
    assert len(parts)<=40
    print('Buildings and groups',len(architecture.stats),'legacy grid range',raw.min(),raw.max())

if __name__=='__main__':
    build()
