"""Blender MCP. Inventory bridge endpoints, faces, foundation levels and gallery landings."""
import bpy, math, numpy as np,csv
from mathutils.bvhtree import BVHTree
from pathlib import Path
D=Path(__file__).resolve().parents[2]/'build40'
s=bpy.context.scene
rev=40 if s.get('owned40') else 39
rows=[['对象','端点或构件','X','Y','高程','检查']]
def bvh(k):
    o=s.objects[k];m=o.data
    return BVHTree.FromPolygons([v.co[:] for v in m.vertices],[p.vertices[:] for p in m.polygons])
for k,xy in [('CY_Skywalk_deck30',[(x,y) for x in [-41.25,10.25] for y in [229.31,270.85]]+[(x,263.1) for x in [-39.15,-20.65,-10.35,8.15]]),
    ('CY_Bay_deck33',[(-15.5,187.64),(-15.5,211.23)]),('CY_Link_chalk',[(-73.92,490.48),(-73.92,506.38)])]+[('CY_'+side+'Links_walk31',[(x,y)for y in (280.18,307.91,317.29,346.32)]) for x,side in ((-41.25,'West'),(10.25,'East'))]:
    b=bvh(k)
    for x,y in xy:
        q,n,_,_=b.ray_cast((x,y,22),(0,0,-1),26)
        rows.append([k,'连廊',x,y,round(q.z,4) if q else '',('楼间连廊，不与路面并接' if q else '检查墙线')])
for k in ('CY_Bridge_asphalt27','CY_Bridge_pavers','CY_Bridge_slate'):
    if not s.objects.get(k):continue
    if rev==40:
        rows.append([k,'闭合实体','','','','底面与支座检测见 checks.py'])
        continue
    m=s.objects[k].data
    count=sum(1 for p in m.polygons if p.normal.z*(1 if k.endswith('slate') else -1)>.1)
    rows.append([k,'法线','','','',str(count)+' 面朝向错误'])
for x,y,side in [(-48,-38.31,'西'),(28,-36.4556,'东')]:
    rows.append(['CY_Bridge',side,x,y,.104 if rev==39 else .118 if x<0 else .122,'南侧走道及底板翻面，护栏提前 4 m 结束，桥头横断面错接' if rev==39 else '断面见接缝测量'])
if rev==39:
    from collections import Counter
    a=np.asarray([v.co[:] for v in s.objects['CY_Bridge_stone'].data.vertices])
    print('pier feet',len(a[a[:,2]<-2.69]),'points')
    for x in [-41,-23,3,21]:
        for h in [-6,0,6]:
            y=-28.55-.0061*(x+8)**2+h
            near=np.linalg.norm(a[:,:2]-[x,y],axis=1)<.7
            rows.append(['CY_Bridge_stone','桥墩底',x,round(y,3),round(float(a[near,2].min()),3),'现有水面下延，需核对河床'])
with (D/('spans%d.csv'%rev)).open('w',newline='',encoding='utf-8-sig') as f:csv.writer(f).writerows(rows)
print('spans',[(r[0],r[1],r[5]) for r in rows if not r[4] or r[1]=='法线'])
print('levels',sorted(set((r[0],r[4]) for r in rows if r[1]=='连廊')))
