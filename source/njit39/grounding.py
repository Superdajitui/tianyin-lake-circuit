"""Check support beneath the raised Art Entry planters and edge distance of the final trunks."""
import bpy, math, json
from pathlib import Path
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
trees=bpy.data.collections['Campus_Trees'].objects
for o in trees:
    if o.name.startswith('CY_ArtEntry_bark27'):
        x,y,z=o.location
        for a in s.objects:
            if a.type!='MESH' or not a.visible_get() or not (a.name.startswith('CY_ArtEntry') or a.name=='Terrain'):continue
            hit,q,n,i=a.ray_cast((x,y,z+1),(0,0,-1),distance=9)
            if hit:print(o.name,a.name,round(q.z,3))
for name in ('Road_Asphalt','Road_Curb','Road_Sidewalk','Bay_Granite'):
    m=s.objects[name].data
    b=BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices[:] for p in m.polygons if p.normal.z>.5],all_triangles=True)
    hits=[]
    for o in trees:
        x,y,z=o.location
        r=.20*o.scale.x
        q,n,i,d=b.find_nearest((x,y,z+.09),1.)
        if q and math.hypot(q.x-x,q.y-y)<r and abs(q.z-z)<.46:
            hits.append([o.name,round(r-math.hypot(q.x-x,q.y-y),3)])
    print(name,len(hits),hits[:12])
