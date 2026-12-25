"""Check the V34 campus meshes along the actual driving surface."""
from pathlib import Path
import sys, json
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import course


def audit():
    data=json.loads((course.ROOT/'course-njit.json').read_text())
    rows=np.asarray(data['points'])
    pos=rows[:,:3]
    lateral=course.directions(pos[:,[0,2]])
    offsets=np.insert(lateral*rows[:,3,None],1,0.,axis=1)
    tree=cKDTree(pos[:,[0,2]])
    names=[]
    faces=[]
    vertices=[]
    for name,v,tri in course.glb():
        v=v+[49,0,265]
        if name in data['clearTrees']:
            exclude=np.zeros(len(v),dtype=bool)
            for a,b in data['clearTrees'][name]:exclude[a:b]=True
            assert not np.any(exclude[tri].any(axis=1)!=exclude[tri].all(axis=1))
            tri=tri[~exclude[tri[:,0]]]
        # A triangle farther than its horizontal span cannot reach the track.
        p=v[tri][:,:,[0,2]]
        span=np.linalg.norm(p[:,1:]-p[:,:1],axis=2).max(axis=1)
        dist,_=tree.query(p[:,0],distance_upper_bound=48)
        keep=(dist<=span+8)|(span>39)
        tri=tri[keep]
        if not len(tri):continue
        ids,f=np.unique(tri,return_inverse=True)
        faces.extend((f.reshape((-1,3))+len(vertices)).tolist())
        vertices.extend(v[ids].tolist())
        names.extend([name]*len(tri))
    bvh=BVHTree.FromPolygons(vertices,faces,all_triangles=True)
    print('Triangles checked',len(faces),flush=True)
    bad={}
    count=0
    def cast(point,vector,distance,metres):
        nonlocal count
        count+=1
        hit,no,i,d=bvh.ray_cast(point,vector,distance)
        if i is not None:bad.setdefault(names[i],[]).append((metres,tuple(round(x,3) for x in hit)))
    for t in [0,.25,.5,.75]:
        def mix(p):return p*(1-t)+np.roll(p,-1,axis=0)*t
        for i,(a,b) in enumerate(zip(mix(pos),mix(offsets))):
            for h in [.04,.29,.9,1.52,2.18]:
                cast(a-.995*b+[0,h,0],b,np.linalg.norm(b)*1.99,i)
            for u in np.linspace(-.992,.992,29):
                cast(a+u*b+[0,.025,0],(0,1,0),2.32,i)
    print('Probes',count)
    for name,hits in bad.items():
        print(name,len(hits),hits[0],hits[-1])
    assert not bad

if __name__=='__main__':audit()
