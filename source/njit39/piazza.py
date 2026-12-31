"""Cut the memorial landing to the existing terrain triangles, planting beds and stair."""
import numpy as np,shapely as sh,sys,json
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'build39'
sys.path.insert(0,str(R/'source/njit38'))
from grade38 import sample
p=np.load(D/'roads.npz')['grid']
west=[(-59.3,119.7),(-56.1,114.70),(-45.1,114.70),(-38.5,116.9),(-38.5,123.71)]
top=[(x,152.8-.00542*(x+15.5)**2) for x in np.linspace(31.7,-62.7,41)]
perimeter=sh.Polygon(west+[(-31-x,y) for x,y in reversed(west)]+[(30.4,127.8)]+top+[(-61.4,127.8)])
for _,_,(x,y,z),*_ in json.loads((D/'accepted.json').read_text()):
    if perimeter.distance(sh.Point(x,y))<1.8:perimeter=perimeter.difference(sh.Point(x,y).buffer(1.69,quad_segs=8))
a=np.load(D/'scene.npz');v=a['Terrain'];ix=a['Terrain_ix']
patch=sh.intersection(sh.polygons(v[ix,:2][(abs(v[ix,0].mean(1)+15.5)<56)&(abs(v[ix,1].mean(1)-134)<29)]),perimeter)
tri=sh.get_parts(sh.constrained_delaunay_triangles(patch))
tri=sh.orient_polygons(tri[sh.area(tri)>.00001])
xy,idx=np.unique(sh.get_coordinates(tri).reshape(-1,4,2)[:,:3].reshape(-1,2).round(5),axis=0,return_inverse=True)
faces=idx.reshape(-1,3)
z=sample(p,xy)+.056
x,y=xy.T
z+=np.clip(1.-np.maximum(abs(x+15.5)-23,0)/3-abs(y-123.71)/4,0,1)*(.246-z)
xyz=np.column_stack((xy,z))
# Downstands along outer edge and around the open tree wells.
all_edges=np.vstack([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]])
_,ids,count=np.unique(np.sort(all_edges,axis=1),axis=0,return_counts=True,return_index=True)
u,w=all_edges[ids[count==1]].T
edge,idx=np.unique(np.r_[u,w],return_inverse=True);lo,hi=np.split(idx+len(xyz),2)
xyz=np.vstack((xyz,xyz[edge]-[0,0,.195]))
faces=np.vstack((faces,np.column_stack((u,lo,hi)),np.column_stack((u,hi,w))))
np.savez(D/'piazza.npz',v=xyz,f=faces)
print('regraded',perimeter.area,len(faces))

