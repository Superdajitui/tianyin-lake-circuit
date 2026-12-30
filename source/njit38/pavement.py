"""Audit the exported GLB, including Blender seam splits and the seven-material planar partition."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
import shapely as sh
from unpack import ROOT,read
doc,raw=read((ROOT/'NJIT-38.glb').read_bytes())

def values(i):
    a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
    n={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
    return np.frombuffer(raw,dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],
                         count=a['count']*n,offset=v['byteOffset']).reshape(-1,n)

all_top=[]
for m in doc['meshes']:
    if not m['name'].startswith('Road_'):continue
    p=m['primitives'][0]
    index=values(p['indices']).reshape(-1,3)
    pos=values(p['attributes']['POSITION']).astype(float)
    pts=pos[index][:,:,[0,2,1]]*[1,-1,1]
    a,b,c=pts.transpose(1,0,2)
    normal=np.cross(b-a,c-a)
    area=np.linalg.norm(normal,axis=1)
    assert area.min()>0 and normal[:,2].min()>=0,m['name']
    top=normal[:,2]>0
    all_top.append(pts[top,:,:2])
    if 'TEXCOORD_0' in p['attributes']:
        uv=values(p['attributes']['TEXCOORD_0']).astype(float)
        a,b,c=uv[index].transpose(1,0,2)
        uv_area=abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]))
        texels=1024*np.sqrt(uv_area/area)
        assert texels.min()>0
        print(m['name'],'texels/metre 1/50/99%',np.round(np.percentile(texels,[1,50,99]),1))
    print(m['name'],len(pts),'triangles,',int(top.sum()),'upward')
assert len(all_top)==7
tops=sh.polygons(np.concatenate(all_top))
assert sh.is_valid(tops).all()
assert sh.coverage_is_valid(tops),'Road surfaces overlap or have mismatched edges'
print('Valid edge-matched coverage',len(tops),'facets',round(sh.area(tops).sum(),2),'m2')
