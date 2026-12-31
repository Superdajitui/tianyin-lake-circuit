"""Blender MCP. Vertical road ray, radial trunk probes, facade clearance and roof hits."""
from pathlib import Path
import bpy,numpy as np,math,json,collections,csv
from mathutils.bvhtree import BVHTree
from mathutils import Vector
D=Path(__file__).resolve().parents[2]/'build39'
s=bpy.context.scene
after=bool(s.get('campus39_owned'))
if after:
    data=json.loads((D/'accepted.json').read_text())
    byname={o.name:o for o in bpy.data.collections['Campus_Trees'].objects}
    assert len(data)==len(byname)
    for row in data:
        obj=byname[row[0]]
        assert np.linalg.norm(np.array(obj.matrix_world.translation)-row[2])<.0002
else:data=json.loads((D/'registry.json').read_text())
def bvh(names,filterface=None):
    vs=[];tri=[];labels=[];offset=0
    for name in names:
        obj=s.objects.get(name)
        if not obj:continue
        m=obj.data
        m.calc_loop_triangles()
        coord=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',coord)
        w=np.asarray(obj.matrix_world)
        v=coord.reshape(-1,3)@w[:3,:3].T+w[:3,3]
        f=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',f)
        f=f.reshape(-1,3)
        if filterface:
            p,q,r=v[f].transpose((1,0,2))
            n=np.cross(q-p,r-p)
            f=f[filterface(n)]
        if len(f):
            vs.append(v);tri.append(f+offset);offset+=len(v);labels.extend([name]*len(f))
    return BVHTree.FromPolygons(np.vstack(vs).tolist(),np.vstack(tri).tolist(),all_triangles=True),labels
top=lambda n:n[:,2]>.3*np.linalg.norm(n,axis=1)
roads=['Road_Asphalt','Road_Marking','Road_Drain','Road_Grille']
legacy=[o.name for o in s.objects if (o.name.endswith(('_asphalt','_asphalt27')) or o.name=='CY_Boundary_Road') and o.visible_get()]
car=bvh(roads,top);ext=bvh(legacy,top);kerb=bvh(['Road_Curb'],top)
path=bvh(['Road_Sidewalk'],top)
roof=bvh([ob.name for ob in s.objects if ob.type=='MESH' and ob.visible_get() and ob.active_material and ob.active_material.name.startswith('Mat_Roof_')],top)
walls=bvh([ob.name for ob in s.objects if ob.type=='MESH' and ob.visible_get() and ob.name.split('_')[-1] in
 ('Atrium','Class','Stacks','Office','North','East','Residence','Workshop','Alley','Seminar','Study','Lab','Faculty','clad','basalt','porcelain','brick30','wall31','stone','limestone','portico','concrete','wnCement','ivory','spandrel')],lambda n:abs(n[:,2])<.03*np.linalg.norm(n,axis=1))
over=bvh(['CY_WestLabs_college31','CY_WestLabs_soffit31','CY_WestLabs_slate31','CY_WestLabs_post31','CY_ArtEntry_artstone','CY_RunTwo_frost','CY_PondStreet_eave','CY_PondStreet_clad'],lambda n:abs(n[:,2])>.2*np.linalg.norm(n,axis=1))
def ray(group,x,y,z,limit=20):
    tree,labels=group
    p,_,i,_=tree.ray_cast((x,y,z+limit),(0,0,-1),limit+2)
    return (labels[i],round(p.z-z,3)) if p else ('',-20)
def drive(x,y,z):
    name,dy=ray(car,x,y,z)
    if name:return name
    name,dy=ray(ext,x,y,z,2)
    return name if -1<dy<.73 or name.endswith('_asphalt27') else ''
def check(x,y,z,r):
    name=drive(x,y,z)
    if name:return '车行道内',name
    name=ray(kerb,x,y,z)[0]
    if name:return '路缘压线',name
    name=ray(path,x,y,z)[0]
    if name:return '人行道内',name
    for group in [car,kerb,ext]:
        tree,labels=group
        q=tree.find_nearest((x,y,z),r+1.)
        if q[0] and math.hypot(q[0].x-x,q[0].y-y)<r-.005 and abs(q[0].z-z)<.68:
            return '树干侵占车道或路缘',labels[q[2]]
    # Sample vertical trunk, avoiding underground masonry and projecting roof edges.
    for h in (.39,.88,1.6,2.9,4.):
        p,_,i,_=walls[0].find_nearest((x,y,z+h),max(.08,r*(1-.13*h)))
        if p:return '树干穿墙',walls[1][i]
    name,dz=ray(roof,x,y,z,42)
    if name and dz>4:
        # Only count enclosed interior, not an open canopy.
        sides=0
        for u,v in [(1,0),(-1,0),(0,1),(0,-1)]:
            if walls[0].ray_cast((x,y,z+2.85),(u,v,0),45)[0]:sides+=1
        if sides==4:return '楼体内部',name
    return '',''
rows=[]
for name,typ,loc,scale,angles,hide,r in data:
    x,y,z=loc
    a,b=check(x,y,z,r)
    if not a:
        hit,dy=ray(over,x,y,z,scale[2]*8.4)
        if hit and dy>1.6:a,b='建筑或雨棚穿树',hit
    if not a:
        p,_,i,_=path[0].find_nearest((x,y,z+.158),r+.025)
        if p and math.hypot(p.x-x,p.y-y)<r:a,b='草地侧树干擦步道',path[1][i]
    if a:rows.append([name,*[round(v,4) for v in loc],a,b,round(r,3)])
print('after',after,'audited',len(data),'car',roads,'extra',legacy)
print(collections.Counter((row[4],row[5]) for row in rows))
print('total',len(rows),'legacy',sum('#' in q[0] for q in rows))
print('examples',rows[:4])
p='remaining' if after else 'issues'
(D/(p+'.json')).write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
with (D/(p+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
    c=csv.writer(f);c.writerow(['树木对象或批次编号','东向 X (m)','北向 Y (m)','地坪 Z (m)','问题','相交网格','基干半径 (m)','处置']);c.writerows([q+['删除' if q[4] in ('人行道内','车行道内','路缘压线','树干侵占车道或路缘') else '保留并避让'] for q in rows])
