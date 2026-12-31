"""Independent, full-resolution check of exported tree bases and the plaza."""
import numpy as np,shapely as sh,json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from unpack import ROOT,read,GPU,FOLDER
from scipy.spatial.transform import Rotation
doc,data=read((ROOT/'NJIT-40.glb').read_bytes())
def attr(i):
    a=doc['accessors'][i]
    count={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    return np.frombuffer(data,{5126:'f',5125:'I',5123:'H'}[a['componentType']],count=a['count']*count,
        offset=doc['bufferViews'][a['bufferView']]['byteOffset']).reshape(-1,count)
trees=[];areas={}
for node in doc['nodes']:
    mesh=doc['meshes'][node['mesh']]
    name=node['name']
    if 'raceInstances' in node.get('extras',{}):
        at=node['extensions'][GPU]['attributes']
        t=attr(at['TRANSLATION']);s=attr(at['SCALE']);rot=Rotation.from_quat(attr(at['ROTATION'])).as_matrix()
        # Interpolate the actual six-sided base at the planting level and at the sidewalk top.
        p=mesh['primitives'][0]
        stem=attr(p['attributes']['POSITION'])[:14].reshape(2,7,3)[:,:6,:]
        points=(stem.reshape(-1,3)*s[:,None,:])@rot.transpose(0,2,1)
        a,b=points.reshape(-1,2,6,3).transpose(1,0,2,3)
        sections=[]
        for h in [0.,.17]:
            u=((h-a[:,:,1])/(b[:,:,1]-a[:,:,1]))[:,:,None]
            sections.append(t[:,None,:]+a+(b-a)*u)
        rings=np.concatenate(sections,axis=1)[:,:,[0,2]]*[1,-1]
        trees.extend(sh.convex_hull(sh.multipoints(rings)))
    if name.startswith('Road_') or name=='Bay_Granite':
        p=mesh['primitives'][0];xyz=attr(p['attributes']['POSITION'])
        tri=xyz[attr(p['indices']).reshape(-1,3)]
        n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        areas[name]=sh.polygons(tri[n[:,1]>1e-6][:,:,[0,2]]*[1,-1])
total=json.loads((FOLDER/'manifest.json').read_text())['instances']
assert len(trees)==total
mask=sh.box(-59.298,114.703,29.098,130.097)
print('Basal cross sections',total,'trees')
for name,tri in areas.items():
    idx=sh.STRtree(tri)
    patches=idx.query(mask,predicate='intersects')
    if name.startswith('Road_'):assert not len(patches),name
    if name=='Bay_Granite':assert sh.covers(sh.union_all(tri),sh.Point(-15.5,125))
    if name=='Road_GardenEdge':continue
    i,j=idx.query(trees,predicate='intersects')
    print(name,len(set(i)),'contacts',round(sum(sh.area(sh.intersection(np.asarray(trees)[i],tri[j]))),5))
    assert not len(i),name

