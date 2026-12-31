"""V39 isolated Blender MCP build. The external .blend remains the complete backup."""
import bpy,sys,json,numpy as np,bmesh,math
from pathlib import Path
src=Path(__file__).resolve().parent
ROOT=src.parents[1];D=ROOT/'build39'
sys.path.insert(0,str(src))
for key in ('roads','grove','structure'):sys.modules.pop(key,None)
assert bpy.context.scene.get('campus38_owned')
if bpy.context.scene.get('rebuilding39'):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'NJIT-38.blend'),use_scripts=False)
s=bpy.context.scene;s['rebuilding39']=True
import roads,grove,structure
read=lambda f:json.loads((D/(f+'.json')).read_text())
meta=read('names');meta['tints']={};meta['glass']=[];meta['plain']=[]
panels=read('panels');cut=read('cut')
old=[bpy.data.collections[k] for k in ('Campus_Roads','Campus_Trees')]
dispose=[o for c in old for o in c.objects]
for name,spans in cut.items():
    o=s.objects[name];m=o.data
    if sum(hi-lo for lo,hi in spans)==len(m.vertices):dispose.append(o);continue
    b=bmesh.new();b.from_mesh(m);b.verts.ensure_lookup_table()
    bmesh.ops.delete(b,geom=[b.verts[i] for start,end in spans for i in range(start,end)],context='VERTS')
    b.normal_update();b.to_mesh(m);b.free();m.update()
    if len(m.polygons):
        o['remnant39']=True;meta['plain'].append(name)
    else:dispose.append(o)
for name in panels:dispose.append(s.objects[name])
meshes={o.data for o in dispose};materials={m for mesh in meshes for m in mesh.materials if m}
bpy.data.batch_remove(ids=dispose+old)
bpy.data.batch_remove(ids=[m for m in meshes if not m.users])
bpy.data.batch_remove(ids=[m for m in materials if not m.users])
meta['remove']+=list(cut)+list(panels)
bpy.context.view_layer.update()
print('kept mixed',len(meta['plain']))
sites=structure.roof_sites(s)
print('mounts',len(sites))
def finish(name,col,rough=.84,tile=None,metal=0):
    mat=roads.finish(name,col,rough,tile)
    if tile:mat['tile']=tile
    ps=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    ps.inputs['Metallic'].default_value=metal
    return mat
for name,row in read('objects').items():
    o=s.objects.get(name)
    if not o or o.type!='MESH':continue
    suffix=name.split('_')[-1]; m=o.active_material
    if m.name.startswith('Mat_Roof_') and suffix not in ('solar32','roofglass30') or suffix=='basalt' or name in ['CY_Bay_step','CY_Bay_stone','CY_Bay_portico','CY_Bay_concrete','CY_Bay_ivory']:
        prev=m.name;m.name='Old39_'+prev
        tile='Zinc' if prev.startswith('Mat_Roof_') else 'Cast'
        mat=finish(prev.removeprefix('Mat_') if tile=='Zinc' else 'Masonry_'+name,'686868' if tile=='Zinc' else 'bcb5a7',.82,tile)
        if suffix=='basalt':mat['stone']=True
        o.data.materials[0]=mat
        if not m.users:bpy.data.materials.remove(m)
        structure.unwrap(o.data);o['masonry39']=True
        meta['remove'].append(name)
        continue
    if m is None or not m.node_tree:continue
    ps=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not ps or ps.inputs['Base Color'].is_linked:continue
    rgb=np.array(ps.inputs['Base Color'].default_value[:3])
    rough=ps.inputs['Roughness'].default_value;metal=ps.inputs['Metallic'].default_value
    neutral=rgb@[.213,.715,.072]
    glass=suffix.lower() in ('glass','smoke','shadowglass','bayblue','mist30','spandrel','blueglass','glint','turquoise30','sea','glass30','glass31','frost','dusk')
    if glass:
        rgb=.18*rgb+np.array([.043,.071,.086])
        rough=.245;metal=.51;meta['glass'].append(name)
    else:
        rgb=(.68*rgb+.32*neutral)*.94
        if metal<.15:rough=max(.71,rough)
    ps.inputs['Base Color'].default_value=(*rgb,1);m.diffuse_color=(*rgb,1)
    ps.inputs['Roughness'].default_value=rough;ps.inputs['Metallic'].default_value=metal
    meta['tints'][name]=list(np.round([*rgb,rough,metal],5))
roads.build_roads()
for o in bpy.data.collections['Campus_Roads'].objects:
    tile=o.name[5:]
    if tile in ('Asphalt','Sidewalk','Curb'):o.active_material['tile']=tile
def create(c,m,key,xyz=(0,0,0),sc=(1,1,1),rot=(0,0,0)):
    o=bpy.data.objects.new(key,m);o.location=xyz;o.scale=sc;o.rotation_euler=rot
    c.objects.link(o);return o
wood=finish('Tree_Bark','56463e',.86,'Bark')
leaves={}
im=bpy.data.images.load(str(D/'Shoot.png'),check_existing=True);im.pack()
for key,color in zip(['Sakura','Ginkgo','Deciduous','Evergreen'],['e3c8bb','92a068','778e60','4d6b56']):
    m=leaves[key]=finish('Leaf_'+key,color,.79)
    n=m.node_tree.nodes;link=m.node_tree.links.new
    ps=next(n for n in n if n.type=='BSDF_PRINCIPLED')
    tex=n.new('ShaderNodeTexImage');tex.image=im;tex.location=(-1040,240)
    tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.location=(-688,396);tint.inputs[0].default_value=1;tint.inputs[1].default_value=m.diffuse_color
    link(tex.outputs['Color'],tint.inputs[2])
    vertex=n.new('ShaderNodeVertexColor');vertex.layer_name='COLOR_0';vertex.location=(-734,560)
    tone=n.new('ShaderNodeMixRGB');tone.blend_type='MULTIPLY';tone.location=(-385,420);tone.inputs[0].default_value=1
    link(tint.outputs[0],tone.inputs[1]);link(vertex.outputs[0],tone.inputs[2]);link(tone.outputs[0],ps.inputs['Base Color'])
    alpha=n.new('ShaderNodeMath');alpha.operation='GREATER_THAN';alpha.inputs[1].default_value=.32;alpha.location=(-367,20)
    link(tex.outputs['Alpha'],alpha.inputs[0]);link(alpha.outputs[0],ps.inputs['Alpha'])
trees=roads.new_group('Campus_Trees')
forms={'Tree_'+name:grove.grow(i,wood,leaves[grove.SPECIES[i]]) for i,name in enumerate(grove.FORMS)}
for name,form,xyz,sc,rot,hide,r in read('accepted'):
    o=create(trees,forms[form],name,xyz,sc,rot);o['raceHide']=hide
    assert o.name==name
print('planting',len(trees.objects))
concrete=finish('Facade_Concrete','b4aba0',.85,'Cast')
brick=finish('Facade_Brick','997262',.84,'Brick')
metal=finish('Mullion','726f68',.41,None,.55)
glass=finish('ArchitecturalGlass','435662',.206,None,.54)
vent=finish('Vent','303537',.71,None,.32)
cap=finish('Roof_Equipment','a29e92',.69,None,.31)
detail=roads.new_group('Campus_Detail')
create(detail,structure.court([concrete,metal,glass]),'Bay_Rails')
facades=roads.new_group('Campus_Facades')
kits={k:structure.module(k,[brick if k=='Brick' else concrete,metal,glass]) for k in ('Cast','Brick','Atrium')}
for owner,rows in panels.items():
    num=0
    for x,y,z,dx,dy,h,n,floors,k in rows:
        span=math.hypot(dx,dy)/n
        for i in range(floors):
            for j in range(n):
                xyz=(x+dx*(j+.5)/n,y+dy*(j+.5)/n,z+h*i/floors)
                create(facades,kits[k],owner+'__%04d'%num,xyz,(span*.25,1,h*.25/floors),(0,0,math.atan2(dy,dx)))
                num+=1
equipment=roads.new_group('Campus_Equipment')
unit=structure.unit([cap,metal,vent])
for i,p in enumerate(sites):create(equipment,unit,'Roof_Plant_%03d'%i,p)
print('bays',len(facades.objects),'rooftops',len(equipment.objects))
bpy.context.view_layer.update()
s['campus39_owned']=True
(D/'metadata.json').write_text(json.dumps(meta))
print('V39',len(s.objects),'elements')

