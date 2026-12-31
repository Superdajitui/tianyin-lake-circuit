"""Rebuild editable assets in the isolated MCP workspace. Never modify the input file."""
from pathlib import Path
import bpy,sys,numpy as np,collections
here=Path(__file__).resolve().parent
R=here.parents[1];D=R/'build40'
sys.path.insert(0,str(here))
for k in ['datum','roads','bridge','structure','surfaces']:sys.modules.pop(k,None)
if bpy.context.scene.get('building40'):
    bpy.ops.wm.open_mainfile(filepath=str(R/'NJIT-39.blend'),use_scripts=False)
s=bpy.context.scene
assert s.get('campus39_owned') and bpy.data.collections['Backup_Original'].hide_render
s['building40']=True
old=bpy.data.collections['Campus_Roads']
drop=list(old.objects)+[o for o in s.objects if o.type=='MESH' and o.visible_get() and not o.hide_render and o.name.startswith(('Terrain','CY_Square_Paving','CY_Boundary_Road','CY_Boundary_Verge','CY_Yingtian_ivory','CY_Boundary_concrete','CY_Paving30_','CY_Bridge_'))]
meshes={o.data for o in drop}
mats={mat for o in drop if not o.name.startswith('Road_') for mat in o.data.materials}
bpy.data.batch_remove(ids=drop+[old])
bpy.data.batch_remove(ids=[m for m in meshes if m.users==0])
bpy.data.batch_remove(ids=[m for m in mats if m.users==0])
import roads,bridge
roads.build_roads()
bridge.build()
land=np.load(D/'land.npz')
group=roads.new_group('Campus_Surface')
for key,name,rgb in [
    ('Terrain','Grass','ffffff'),('Woodland','Grass_Woods','d0d3ca'),('Quad','Road_Plaza_Quad','d0c6b4'),
    ('Sports_Green','Sports_Green','608170'),('Sports_Blue','Sports_Blue','577f90'),('Sports_Track','Sports_Track','a55946'),
    ('Sports_Pitch','Sports_Pitch','5e8754'),('Sports_Bands','Sports_Bands','72955b'),('Sports_Stripe','Sports_Stripe','eee8d9'),
    ('Bank','Bank','ffffff'),('Water_Surface','Water','ffffff')]:
    v=land[key].astype('f');f=land[key+'_ix']
    a,b,c=v[f].astype(float).transpose(1,0,2)
    f=f[np.cross(b-a,c-a)[:,2]>0]
    m=bpy.data.meshes.new(key);m.from_pydata(v.tolist(),[],f.tolist());m.update()
    assert not m.validate(),key
    mat=bpy.data.materials.new('Mat_'+name)
    assert mat.name=='Mat_'+name,mat.name
    mat.diffuse_color=[(int(rgb[i:i+2],16)/255.)**2.2 for i in (0,2,4)]+[1]
    m.materials.append(mat)
    ob=bpy.data.objects.new(key,m);group.objects.link(ob)
bpy.context.view_layer.update()
print('Base ready',len(group.objects))
s['base40']=True
