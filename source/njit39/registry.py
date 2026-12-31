"""Match generated part indices back to checked Blender world coordinates."""
import numpy as np,json,sys
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'build39'
sys.path[:0]=[str(ROOT/'source/njit38'),str(ROOT/'source/njit34')]
from unpack import read
import course
raw=ROOT/'NJIT-38.glb'
if not raw.is_file() or raw.stat().st_size!=77373676:
    from unpack import assemble
    doc,buf=read(assemble())
else:doc,buf=read(raw.read_bytes())
def access(i):
    a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
    return np.frombuffer(buf,dtype={5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']],count=a['count']*{'VEC2':2,'VEC3':3,'SCALAR':1,'VEC4':4}[a['type']],offset=v['byteOffset']).reshape(a['count'],-1)
def record(m):
    p=m['primitives'][0]
    return access(p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1],access(p['indices']).reshape(-1,3)
if __name__=='__main__':
    a=np.load(D/'scene.npz')
    pending=json.loads((D/'pending.json').read_text())
    for i in range(3):
        k='CY_ArtEntry_'
        ranges={k+s:[len(a[k+s])-(3-i)*n,len(a[k+s])-(2-i)*n] for s,n in [('bark27',58),('clad',58),('leaf',90),('fern',240)]}
        pending.append(['art',0,0,2.58,ranges])
    cuts=defaultdict(list);objects={};convert={}
    for *_,parts in pending:
        for key,(lo,hi) in parts.items():cuts[key].append([lo,hi])
    for m in doc['meshes']:
        k=m['name']
        if k not in cuts:continue
        v,t=record(m)
        ids=np.unique(t)
        assert len(a[k])==len(ids) and np.max(np.abs(a[k]-v[ids]))<.0015,k
        objects[k]=v
        convert[k]=ids
    ground=course.ground()
    plants=json.loads((D/'trees.json').read_text())
    plants=[r+[.224*r[3][0]] for r in plants]
    n=defaultdict(int);rng=np.random.default_rng(391)
    for typ,ox,oy,r,parts in pending:
        k=next(key for key in parts if key.endswith(('trunk','bark','bark27')))
        lo,hi=parts[k]
        v=objects[k][lo:hi]
        ring=8 if typ=='willow' else 7
        x,y,z=v[:ring*4:4].mean(0)
        if typ=='willow':z+=.31
        elif typ=='tree':
            z+=.28 if hi-lo==116 else -1.2
        assert abs(x-ox)<.003 or k.startswith('CY_Bay') or typ=='art',(x,ox,k)
        base=next(h for h,span in parts.items() if h.endswith(('leaf','olive','cypress','fern','sunleaf','lime','linden','frond')))
        t='Willow' if typ=='willow' else 'Yoshino' if base.endswith('leaf') and any(c in base for c in ('Bay','Garden','Yingtian','Towers','Square','Lib')) else 'Maidenhair' if base.endswith(('linden','lime','sunleaf')) else 'Camphor' if base.endswith('cypress') else 'Plane'
        n[k]+=1;name=k+'#%03d'%n[k]
        rad=r*(1.13 if typ!='willow' else 1.38);h=r*(2.63 if typ!='art' else 3.24)
        plants.append([name,'Tree_'+t,[x,y,z],[rad/3,rad/3,h/8],[*rng.uniform(-.045,.045,2),rng.uniform(0,6.283)],False,.32 if typ=='willow' else .19 if typ=='art' else r*.061])
    compact={}
    for k,spans in cuts.items():
        compact[k]=[]
        for lo,hi in sorted(spans):
            clip=np.searchsorted(convert[k],[lo,hi]).tolist()
            if compact[k] and compact[k][-1][1]==clip[0]:compact[k][-1][1]=clip[1]
            else:compact[k].append(clip)
    print('Individual trees',len(plants),'batched',sum(n.values()),'patches',len(compact))
    (D/'registry.json').write_text(json.dumps(plants))
    (D/'cut.json').write_text(json.dumps(compact))

