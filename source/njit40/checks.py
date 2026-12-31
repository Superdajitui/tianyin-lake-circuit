"""Probe actual evaluated top surfaces on both sides of the abutment stations."""
import bpy,bmesh,csv,sys
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(Path(__file__).resolve().parent))
from datum import cy,level
D=R/'build40'
assert bpy.context.scene['owned40']
depg=bpy.context.evaluated_depsgraph_get()
def tree(name):return BVHTree.FromObject(bpy.data.objects[name],depg)
sheets={k:tree('Road_'+k) for k in ('Asphalt','Curb','Sidewalk','Marking','Drain','Grille')}
slab=tree('CY_Bridge_slate')
rows=[];bad=[]
for end,x,sg in [('西',-48,-1),('东',28,1)]:
    for offset in np.arange(-8.25,8.251,.125):
        edges=[]
        for factor in [-1,1]:
            a=x+.002*sg*factor;y=float(cy(a)+offset)
            hits=[]
            for key,g in sheets.items():
                p,n,_,_=g.ray_cast((a,y,4),(0,0,-1),6)
                if p and n.z>.15:hits.append((p.z,key,n.z))
            if not hits:bad.append((end,offset));hits=[(10,'-',0)]
            edges.append(max(hits))
        (z0,k0,n0),(z1,k1,n1)=edges
        rows.append([end,x,round(cy(x)+offset,4),offset,k0,z0,n0,k1,z1,n1,round(1000*(z1-z0),4)])
        if k0!=k1 or abs(z1-z0)>.001:bad.append(rows[-1])
    part=[r for r in rows if r[0]==end]
    print(end,len(part),'largest delta (mm)',max(abs(r[-1]) for r in part))
print('unmatched',len(bad),bad[:3])
with (D/'bridge40.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    csv.writer(stream).writerows([['端点','X','Y','横向偏移','桥面','高程','法线Z','引道','高程','法线Z','跨缝4mm高差mm'],*rows])
assert not bad
for ob in bpy.data.collections['Campus_Bridges'].objects:
    b=bmesh.new();b.from_mesh(ob.data)
    count=sum(not e.is_manifold or not e.is_contiguous for e in b.edges)
    print(ob.name,'unclosed / reversed edges',count,'signed volume',round(b.calc_volume(signed=True),3))
    assert count==0 and b.calc_volume(signed=True)>0
    b.free()
for x in range(-47,28):
    for d in (-7.,0.,7.):
        p,n,_,_=slab.ray_cast((x,cy(x)+d,-3.3),(0,0,1),6)
        assert n.z<-.88
        p,n,_,_=sheets['Sidewalk' if d else 'Asphalt'].ray_cast((x,cy(x)+d,6),(0,0,-1),8)
        if n is None:n=sheets['Marking'].ray_cast((x,cy(x)+d,6),(0,0,-1),8)[1]
        assert n.z>.95
for x in (-41,-23,3,21):
    for d in (-6.,0.,6.):
        k=tree('CY_Bridge_concrete').ray_cast((x,cy(x)+d,-4),(0,0,1),6)[0]
        j=tree('CY_Bridge_bed').ray_cast((x,cy(x)+d,0),(0,0,-1),6)[0]
        assert j.z-k.z>.5
with (D/'materials40.csv').open(encoding='utf-8-sig') as f:
    rows=list(csv.reader(f))[1:]
    assert all(min(map(int,r[6:8]))>=1024 and r[8]=='PNG' and not int(r[12]) and r[13]=='Linear' and r[14]=='3' for r in rows)
print('PBR',len(rows),'slots, supports 12, normal probes 450')
bpy.context.scene['checked40']=True
