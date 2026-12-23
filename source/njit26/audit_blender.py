"""Reopen the exact published GLB. Run in the dedicated, empty or factory Blender session."""
from pathlib import Path
import bpy, json, hashlib, math, gzip
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
manifest=root/'assets/campus-v26/manifest.json'
data=json.loads(manifest.read_text())
glb=root/'NJIT-26.glb'
output=root/'NJIT-26.blend'
assert hashlib.sha256(glb.read_bytes()).hexdigest()==data['sha256']
assert gzip.decompress(b''.join((manifest.parent/name).read_bytes() for name,size in data['parts']))==glb.read_bytes()
scene=bpy.context.scene
# Do not clear unrelated work in an interactive Blender session.
assert (not bpy.data.filepath and {o.name for o in scene.objects}<={'Cube','Camera','Light'}) or (
       bpy.data.filepath==str(output) and scene.get('campus26_owned')==True)
for ob in list(scene.objects):bpy.data.objects.remove(ob,do_unlink=True)
for collection in list(bpy.data.collections):bpy.data.collections.remove(collection)
bpy.data.orphans_purge(do_recursive=True)
scene['campus26_owned']=True
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(glb),merge_vertices=False)
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='METERS'
objects=[o for o in scene.objects if o.type=='MESH']
names={o.name for o in objects}
assert {'CY_Library_Stacks','Faculty','CY_Xuehai_Seminar','Residence','Terrain','CY_Boundary_Road',
        'CY_Bay_Atrium','CY_Design_bone','CY_Square_Paving'}<=names,sorted(names)[:8]
assert all(any(n.startswith('CY_Gate%d_'%j) for n in names) for j in range(1,6))
assert sum(len(o.data.polygons) for o in objects)==data['triangles']
assert data['ringClosed'] and data['gateCount']==5 and data['version']==26
# Verify the imported coordinates, including the east/north conversion from glTF.
def extent(key):
    vs=[o.matrix_world@Vector(p) for o in objects if o.name.startswith('CY_'+key+'_') for p in o.bound_box]
    assert vs,key
    return [(min(v),max(v)) for v in zip(*vs)]
bpy.context.view_layer.update()
west,east=extent('WestGarden'),extent('EastGarden')
stairs,hall,annex=extent('SouthSteps'),extent('SportsCentre'),extent('Annex')
seats,roof,walk=extent('Seats'),extent('Canopy'),extent('Ramp')
assert west[1][1]<-380 and -430<east[1][0]<-395 and east[1][1]<-300
assert sum(west[0])<sum(east[0]) and sum(west[1])<sum(east[1])
assert 'timber' not in names  # old pier cap was a global timber mesh
assert stairs[1][0]+16<hall[1][0] and stairs[1][1]<hall[1][0]+1
assert abs(sum(stairs[0])-sum(hall[0]))<.1 and annex[0][1]>hall[0][1]+45
# The landing is west of the east-facing seats, under the return of the canopy.
assert walk[0][1]<seats[0][0] and walk[0][0]<roof[0][0]<walk[0][1]
assert roof[0][1]>seats[0][1] and seats[1][0]<roof[1][0]<roof[1][1]<seats[1][1]
assert roof[1][0]>hall[1][1]+65 and walk[1][0]>hall[1][1]+24
deck=bpy.data.objects['CY_Ramp_concrete']
deck_top=max((deck.matrix_world@v.co).z for v in deck.data.vertices)
assert abs(deck_top-roof[2][0])<.01 and abs(deck_top-3.97)<.01
assert all('CY_Seats_'+m in names for m in ('seatred','seatblue','seatyellow'))
labels={'Library':'05  逸夫图书馆','Lanterns':'05  逸夫图书馆','Xuehai':'03  学海苑教学组团',
        'Towers':'03  学海苑教学组团','Athletics':'06a  田径场设施','SportsCentre':'06b  天健苑体育中心主馆',
        'SouthSteps':'06c  朝南入口与大台阶','Annex':'06d  副馆与双层连廊','SportsPark':'06e  体育公园',
        'Stand':'06f  西看台','Seats':'06g  西看台座席','Canopy':'06h  西看台挑棚','Ramp':'06i  西看台背坡',
        'WestGarden':'01b  映天路西侧阶梯园','EastGarden':'01c  映天路东侧林园',
        'Bay':'04  学海湾南馆与临水平台','Zhixin':'02a  至馨苑综合服务楼','Link':'02b  二层连廊',
        'Dining':'02c  萃园一食堂','Parcel':'02d  快递服务中心','Square':'02e  萃园广场与学海路',
        'Boundary':'08  校界围墙与外围道路','Design':'07  至美苑设计楼','Yingtian':'01a  天印湖映天路'}
labels.update({'Gate'+str(i):'09'+chr(96+i)+'  '+str(i)+' 号门' for i in range(1,6)})
groups={}
def group(label):
    if label not in groups:
        col=bpy.data.collections.new(label)
        scene.collection.children.link(col)
        groups[label]=col
    return groups[label]
def relocate(ob,label):
    for c in list(ob.users_collection):c.objects.unlink(ob)
    group(label).objects.link(ob)
for o in objects:
    assert o.data.materials and len(o.data.vertices)>0
    mat=o.active_material
    assert mat and mat.node_tree
    key=o.name.split('_')[1] if o.name.startswith('CY_') else ''
    label=labels.get(key,'00  地形与水面' if o.name=='Terrain' else '10  校园其余建筑与绿化')
    relocate(o,label)
    if o.name=='Terrain':assert len(o.data.uv_layers)==1 and o.dimensions.z>6
    imgs=[node for node in mat.node_tree.nodes if node.type=='TEX_IMAGE']
    for node in imgs:assert node.image and node.image.size[0]>0 and o.data.uv_layers.active
    shader=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not shader:continue
    mat.diffuse_color=shader.inputs['Base Color'].default_value
    if o.name.rsplit('_',1)[-1] in ('sea','glass','mirror','spandrel','bayblue','inkglass','blueglass','frost','vitreous'):
        shader.inputs['Roughness'].default_value=.235
        shader.inputs['Metallic'].default_value=.24
    if o.name=='Terrain':
        # Projected reflections on the web, physical glossy water for Cycles.
        graph=mat.node_tree
        def new(kind,x,y):
            n=graph.nodes.new(kind);n.location=(x,y);return n
        xyz=new('ShaderNodeSeparateXYZ',-950,-540)
        graph.links.new(new('ShaderNodeNewGeometry',-1170,-540).outputs['Position'],xyz.inputs[0])
        level=new('ShaderNodeMath',-765,-540);level.operation='LESS_THAN'
        level.inputs[1].default_value=-1.42
        graph.links.new(xyz.outputs[2],level.inputs[0])
        col=new('ShaderNodeSeparateColor',-950,-870)
        graph.links.new(imgs[0].outputs['Color'],col.inputs[0])
        diff=new('ShaderNodeMath',-765,-830);diff.operation='SUBTRACT'
        graph.links.new(col.outputs[2],diff.inputs[0]);graph.links.new(col.outputs[0],diff.inputs[1])
        blue=new('ShaderNodeMath',-550,-750);blue.operation='GREATER_THAN';blue.inputs[1].default_value=.035
        graph.links.new(diff.outputs[0],blue.inputs[0])
        fac=new('ShaderNodeMath',-340,-540);fac.operation='MULTIPLY'
        graph.links.new(blue.outputs[0],fac.inputs[0]);graph.links.new(level.outputs[0],fac.inputs[1])
        water=new('ShaderNodeBsdfPrincipled',-93,-600)
        water.inputs['Base Color'].default_value=(.024,.114,.099,1)
        water.inputs['Metallic'].default_value=.26
        water.inputs['Roughness'].default_value=.1
        mix=new('ShaderNodeMixShader',379,-120)
        graph.links.new(fac.outputs[0],mix.inputs[0]);graph.links.new(shader.outputs[0],mix.inputs[1])
        graph.links.new(water.outputs[0],mix.inputs[2])
        end=next(n for n in graph.nodes if n.type=='OUTPUT_MATERIAL')
        end.location=(601,0);graph.links.new(mix.outputs[0],end.inputs['Surface'])
for ob in list(scene.objects):
    if ob.type=='EMPTY' and not ob.children:bpy.data.objects.remove(ob,do_unlink=True)
scene['map_credit']='© OpenStreetMap contributors, ODbL 1.0'
scene['model_source']='NJIT V26 · Jiangning · 118.877° E 31.9248° N · elevations and architectural details are estimates'
scene['web_sha256']=data['sha256']
scene['ring_length_m']=data['ringMetres']
scene['camera_help']='时间轴标记可切换视角，1 全校，2 学海湾，3 萃园，4 图书馆，5 设计楼，6 体育中心，7 天印湖，8 教学楼，9 至 13 校门，14 映天路俯视，15 体育公园俯视，16 跑道望主馆，17 西看台，18 坡道，19 看台背面'
scene.timeline_markers.clear()
def camera(label,xyz,look,lens=34,scale=None):
    cam=bpy.data.objects.new(label,bpy.data.cameras.new(label));group('11  相机与日光').objects.link(cam)
    cam.location=xyz
    cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_end=7800;cam.data.clip_start=.26;cam.data.lens=lens
    if scale:
        cam.data.type='ORTHO'
        cam.data.ortho_scale=scale
    frame=len(scene.timeline_markers)+1
    scene.timeline_markers.new(label,frame=frame).camera=cam
    cam.hide_set(True)
    return cam
allcam=camera('01 全校',(-400,-1230,1980),(-53,60,0),scale=2860)
camera('02 学海湾',(-15.5,-6,4.47),(-15.5,162,4.78),27.2)
camera('03 萃园广场',(-16,388,4.55),(-16,506,10.05),26)
camera('04 图书馆',(-304,-160,59),(-181,4,13.5),38)
camera('05 设计楼',(179,-52,5.1),(180,21,8.4),31)
camera('06 体育中心南入口',(281,368.5,3.66),(281,439,12.42),25.5)
camera('07 映天路南段双园',(11,-512,207),(11,-409,.2),27)
camera('08 公共教学组团',(-15.5,407,5.46),(-15.5,352,11.58),27)
for k,(x,y,a,d) in enumerate([(271.93,-691.54,.47,50),(-456.92,-393.07,-.63,63),
               (-.36,870.93,2.69,36),(423.25,515.36,2.438,49),(648,-314.25,1.305,48)],1):
    camera('%02d 校门 %d'%(8+k,k),(x+d*math.sin(a),y-d*math.cos(a),7.8),(x,y,3.1),26)
camera('14 映天路正北俯视',(-10,-361,940),(-10,-361,0),scale=926)
camera('15 体育公园正北俯视',(226,542,800),(226,542,0),scale=623)
camera('16 跑道望体育中心',(212,620.3,2.35),(299,490,11.17),27)
camera('17 西看台座席',(190,640,2.17),(124,606,7.88),27)
camera('18 西看台上坡',(102.3,536.9,2.1),(113,581,9.61),26)
camera('19 西看台背面',(20,538,61),(119,600,6),27)
scene.camera=allcam;scene.frame_start=1;scene.frame_end=len(scene.timeline_markers);scene.frame_set(1)
sun=bpy.data.objects.new('东南日光',bpy.data.lights.new('日光','SUN'))
group('11  相机与日光').objects.link(sun)
sun.location=(415,-350,715)
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
sun.data.energy=2.65;sun.data.angle=.07;sun.data.color=(1,.945,.858)
sun.hide_set(True)
scene.world=bpy.data.worlds.new('天印湖晴空')
scene.world.use_nodes=True
bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs['Color'].default_value=(.54,.716,.91,1);bg.inputs['Strength'].default_value=.73
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1920;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
bpy.ops.object.select_all(action='DESELECT')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        s=area.spaces.active
        s.clip_end=12000;s.clip_start=.23;s.shading.type='SOLID';s.shading.color_type='TEXTURE'
        s.shading.show_cavity=True;s.shading.cavity_type='WORLD';s.shading.show_specular_highlight=False
        s.overlay.show_overlays=False
        v=s.region_3d;v.view_perspective='ORTHO';v.view_distance=1780
        v.view_location=Vector((-44,82,6));v.view_rotation=allcam.rotation_euler.to_quaternion()
bpy.ops.file.pack_all()
assert all(img.packed_file for img in bpy.data.images if img.source=='FILE' and img.users>0)
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
data.update(blender=bpy.app.version_string,mesh_count=len(objects),views=len(scene.timeline_markers))
manifest.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
print('NJIT26 audited',len(objects),len(groups),len(scene.timeline_markers),output.stat().st_size)

