"""Import the public model into Blender, audit it and save an editable packed source."""
import json
from pathlib import Path
import bpy
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
manifest=root/'assets/campus-v24/manifest.json'
data=json.loads(manifest.read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
ret=bpy.ops.import_scene.gltf(filepath=str(root/'campus24.glb'),merge_vertices=False)
assert 'FINISHED' in ret
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
objects=[obj for obj in scene.objects if obj.type=='MESH']
assert sum(o.name=='Terrain' for o in objects)==1
assert {'Stacks','Faculty','Seminar','Residence','Atrium','Terrain'}.issubset({o.name for o in objects})
assert sum(len(o.data.polygons) for o in objects)==data['triangles']
for obj in objects:
    assert obj.data.materials and len(obj.data.vertices)>0
    if obj.name=='Terrain':
        assert len(obj.data.uv_layers)==1 and obj.dimensions.z>6
    if obj.name in {'Residence','Terrain','Seminar','Faculty','Stacks','Atrium'}:
        assert obj.data.uv_layers.active
        assert any(n.type=='TEX_IMAGE' and n.image.size[0]>0 for n in obj.active_material.node_tree.nodes)
scene['map_credit']='© OpenStreetMap contributors, ODbL 1.0'
scene['model_source']='NJIT V24 · 118.877° E, 31.9248° N · simulated heights'
scene['web_sha256']=data['sha256']
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.object.camera_add(location=(-520,-935,1820))
cam=bpy.context.object
cam.rotation_euler=(Vector((-42,90,0))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=2520
cam.data.clip_end=8000
scene.camera=cam
bpy.ops.object.light_add(type='SUN',location=(490,388,570))
sun=bpy.context.object
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
sun.data.energy=2.6
sun.data.use_shadow=False
scene.world=bpy.data.worlds.new('Overcast')
scene.world.color=(.54,.62,.68)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root/'NJIT-24.blend'),compress=True)
data.update(blender=bpy.app.version_string,mesh_count=len(objects))
manifest.write_text(json.dumps(data,indent=2)+'\n')
print('Validated exported campus with Blender',bpy.app.version_string,data['sha256'])
