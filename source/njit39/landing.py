"""Blender MCP. Finish the lakeside forecourt and the base and roof returns."""
import bpy,numpy as np,sys,math
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'build39'
sys.path.insert(0,str(R/'source/njit38'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
import structure,roads
from grade38 import sample
s=bpy.context.scene
assert s.get('campus39_owned')
def insert(key,m):
    o=bpy.data.objects.get(key)
    if o:
        old=o.data;o.data=m
        if not old.users:bpy.data.meshes.remove(old)
        m.name=key
    else:
        o=bpy.data.objects.new(key,m);bpy.data.collections['Campus_Detail'].objects.link(o)
    return o
a=np.load(D/'piazza.npz')
m=bpy.data.meshes.new('Bay_Granite')
m.from_pydata(a['v'].tolist(),[],a['f'].tolist());m.update();m.validate()
mat=bpy.data.materials.get('Mat_Road_Plaza') or roads.finish('Road_Plaza','b9b09d',.84,'Sidewalk')
mat['tile']='Sidewalk';m.materials.append(mat)
structure.unwrap(m)
for i,u in enumerate(m.uv_layers.active.data):
    u.uv=(u.uv.x*1.31,u.uv.y*1.31)
insert('Bay_Granite',m)
p=np.load(D/'roads.npz')['grid']
total=adjusted=0
for o in list(s.objects):
    if not o.get('masonry39') or not o.active_material.get('stone'):continue
    m=o.data
    v=np.array([v.co[:] for v in m.vertices])
    h=sample(p,v[:,:2])
    # Keep the original plinth top, extend only a short suspended bottom return.
    low=np.zeros(len(v),bool)
    for poly in m.polygons:
        if abs(poly.normal.z)>.15:continue
        ids=list(poly.vertices)
        for i in ids:
            if v[i,2]<=v[ids,2].min()+.001:low[i]=True
    total+=low.sum()
    take=low&(v[:,2]>h-.03)&(v[:,2]-h<1.3)
    for i in np.flatnonzero(take):m.vertices[i].co.z=h[i]-.041
    adjusted+=take.sum()
    m.update();structure.unwrap(m)
    col=m.color_attributes.get('COLOR_0') or m.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='POINT')
    for i,a in enumerate(col.data):
        t=.35+.34*np.clip((v[i,2]-h[i])*.9,0,1)
        a.color=(t,t*.96,t*.90,1)
    mat=o.active_material
    n=mat.node_tree.nodes;link=mat.node_tree.links.new
    ps=next(n for n in n if n.type=='BSDF_PRINCIPLED')
    if ps.inputs['Base Color'].links[0].from_node.type=='TEX_IMAGE':
        tex=ps.inputs['Base Color'].links[0].from_socket
        shade=n.new('ShaderNodeVertexColor');shade.layer_name='COLOR_0';shade.location=(-740,690)
        tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.location=(-400,480);tint.inputs[0].default_value=1
        link(tex,tint.inputs[1]);link(shade.outputs[0],tint.inputs[2]);link(tint.outputs[0],ps.inputs['Base Color'])
print('plinth edge samples',total,'extended',adjusted)
shape=structure.Shape()
# Inner roof flashing with overhanging coping, stepped in from the original fascia.
for owner in ['CY_Xuehai_roof','CY_RunDorm_roof','CY_WestLabs_roof','CY_Engineering_roof','CY_NorthLabs_roof','CY_SouthHall_roof']:
    o=s.objects[owner]
    v=np.array([v.co[:] for v in o.data.vertices])
    for i in range(0,len(v)-5,6):
        pts=v[i:i+6]
        x,y,z=pts.min(0);a,b,c=pts.max(0)
        if c-z>.002 or min(a-x,b-y)<9 or len(np.unique(pts[:,0]))>2 or len(np.unique(pts[:,1]))>2:continue
        for h,t,r,d in [(0,.115,.345,.065),(.345,.186,.064,.032)]:
            for u in [x+d+t*.5,a-d-t*.5]:shape.cuboid(u,(y+b)*.5,z+h,t,b-y-2*d,r,0)
            for w in [y+d+t*.5,b-d-t*.5]:shape.cuboid((x+a)*.5,w,z+h,a-x-2*d-2*t,t,r,0)
if shape.v:insert('Roof_Inner_Coping',shape.mesh('Roof_Inner_Coping',[bpy.data.materials['Mat_Roof_Equipment']],.008))
s.cycles.transparent_max_bounces=12
bpy.context.view_layer.update()
print('coping segments',len(shape.v)//24,'landing faces',len(s.objects['Bay_Granite'].data.polygons))

