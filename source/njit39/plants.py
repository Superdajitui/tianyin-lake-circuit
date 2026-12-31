"""Reproduce historic per-material spans; verify each against the actual V38 GLB and Blender mesh."""
from pathlib import Path
import json,sys,numpy as np
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'build39'
sys.path.insert(0,str(ROOT/'source/njit34'))
import course
course.roads33()
import bay,mesh,precinct,world,architecture,cuiyuan,landmarks,perimeter,lakeside,places32,academic32,cykit
from shapely import union_all
import math
items=[]
def alias(f,wrapper):
    for m in list(sys.modules.values()):
        if getattr(m,'__file__',None) and 'njit' in str(m.__file__):
            for k,v in list(vars(m).items()):
                if v is f:setattr(m,k,wrapper)
def capture(func,kind):
    def grow(x,y,r=3.8,*args,**kwargs):
        before={m:len(b[0]) for m,b in mesh.buffers.items()}
        func(x,y,r,*args,**kwargs)
        changed={m:(id(b),before.get(m,0),len(b[0])) for m,b in mesh.buffers.items() if len(b[0])>before.get(m,0)}
        items.append([kind,x,y,r,changed])
    alias(func,grow)
capture(precinct.tree,'tree')
capture(bay.willows,'willow')
world.paths={width:union_all(lines).buffer(width/2,quad_segs=3) for width,lines in world.roads.items()}
world.street=union_all(list(world.paths.values()))
world.surface()
def additions():
    lakeside.build()
    return landmarks.build()|perimeter.build()|places32.build()
architecture.build(lambda:cuiyuan.build(additions),landmarks)
keys={id(v):k for k,v in mesh.buffers.items()}
print('Found',len(items),Counter(it[0] for it in items))
spans=defaultdict(list)
# The art building adds three trees directly with primitive calls.
for k in ['CY_ArtEntry_bark27','CY_ArtEntry_leaf','CY_ArtEntry_clad','CY_ArtEntry_fern']:
    buf=mesh.buffers[k]
    print(k,len(buf[0]),np.round(buf[0][-1],2))
for k,v in mesh.buffers.items():
    if not k.endswith('bark27'):continue
    if k!='CY_ArtEntry_bark27':continue
    print('bark27 start',np.round(v[0][:3],2))
for j,(typ,x,y,r,parts) in enumerate(items):
    for mat,(b,i,k) in parts.items():spans[keys[b]].append([i,k,j])
for k,v in mesh.buffers.items():
    if k.split('_')[-1] in ('trunk','stalk','bark'):
        covered=sum(b-a for a,b,j in spans[k])
        if len(v[0])!=covered:print('unresolved',k,len(v[0]),covered)
print('Primary batches',len(spans))
(D/'pending.json').write_text(json.dumps([[str(k),float(x),float(y),float(r),{keys[key]:[a,b] for mat,(key,a,b) in ranges.items()}] for k,x,y,r,ranges in items]))

