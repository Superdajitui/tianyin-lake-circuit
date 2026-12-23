"""Reopen the exact published GLB. Run in the dedicated, empty or factory Blender session."""
from pathlib import Path
import bpy, json, hashlib, math, gzip
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
manifest=root/'assets/campus-v28/manifest.json'
data=json.loads(manifest.read_text())
glb=root/'NJIT-28.glb'
output=root/'NJIT-28.blend'
assert hashlib.sha256(glb.read_bytes()).hexdigest()==data['sha256']
assert gzip.decompress(b''.join((manifest.parent/name).read_bytes() for name,size in data['parts']))==glb.read_bytes()
scene=bpy.context.scene
# Do not clear unrelated work in an interactive Blender session.
assert (not bpy.data.filepath and {o.name for o in scene.objects}<={'Cube','Camera','Light'}) or (
       bpy.data.filepath==str(output) and scene.get('campus28_owned')==True)
for ob in list(scene.objects):bpy.data.objects.remove(ob,do_unlink=True)
for collection in list(bpy.data.collections):bpy.data.collections.remove(collection)
bpy.data.orphans_purge(do_recursive=True)
scene['campus28_owned']=True
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(glb),merge_vertices=False)
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='METERS'
objects=[o for o in scene.objects if o.type=='MESH']
names={o.name for o in objects}
assert {'CY_Library_Stacks','Faculty','CY_Xuehai_Seminar','Residence','Terrain','CY_Boundary_Road',
        'CY_Bay_Atrium','CY_Design_bone','CY_Square_Paving'}<=names,sorted(names)[:8]
assert all(any(n.startswith('CY_Gate%d_'%j) for n in names) for j in range(1,6))
assert sum(len(o.data.polygons) for o in objects)==data['triangles']
assert data['ringClosed'] and data['gateCount']==5 and data['version']==28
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
# Measure on the diagonal axis of the north-up sports-park reference, not
# the bounding rectangles of the rotated buildings. Positive depth faces SW.
def depths(prefix):
    values=[(290-p.x+468-p.y)/math.sqrt(2) for o in objects if o.name.startswith('CY_'+prefix)
            for v in o.data.vertices for p in [o.matrix_world@v.co]]
    return min(values),max(values)
front=depths('SouthSteps_')
assert front[0]>39 and front[1]>56 and depths('Annex_night')[1]<-39
assert all(sum(stairs[k])<sum(hall[k])-50 for k in (0,1))
# The landing is west of the east-facing seats, under the return of the canopy.
assert walk[0][1]<seats[0][0] and walk[0][0]<roof[0][0]<walk[0][1]
assert roof[0][1]>seats[0][1] and seats[1][0]<roof[1][0]<roof[1][1]<seats[1][1]
assert roof[1][0]>hall[1][1]+45 and walk[1][0]>hall[1][1]+7
deck=bpy.data.objects['CY_Ramp_concrete']
# Sample the walking surface through the full ramp, excluding the edge parapet.
deck_top=max((deck.matrix_world@v.co).z for v in deck.data.vertices
             if (deck.matrix_world@v.co).x>108)
assert abs(deck_top-roof[2][0])<.01 and abs(deck_top-3.97)<.01
assert all('CY_Seats_'+m in names for m in ('seatred','seatblue','seatyellow'))
# Sample the imported mesh itself, including the patches removed for paving.
def elevation(key,x,y):
    o=bpy.data.objects[key]
    origin=o.matrix_world.inverted()@Vector((x,y,60))
    direction=o.matrix_world.inverted().to_3x3()@Vector((0,0,-1))
    hit,co,_,_=o.ray_cast(origin,direction)
    return (o.matrix_world@co).z if hit else None
def terrain(x,y):
    for name in ('Terrain','CY_Square_Paving','CY_Boundary_Road','CY_Boundary_Verge'):
        h=elevation(name,x,y)
        if h is not None:return h
    raise ValueError((x,y))
control={'clinic':((320,163),(344,163)), 'shops':((486,4),(486,-17)),
         'runDining':((316,69),(338,69)), 'south':((-15,111),(-15,146)),
         'northStreet':((-15,540),(-15,515)), 'teaching':((-15,381),(-15,344)),
         'labs':((-223,156),(-223,190)), 'admin':((-306,-371),(-306,-397)),
         'sports':((190,602),(290,468)), 'bridge':((-10,-29),(-47,-35)),
         'monitor':((105,638),(105,676)), 'basement':((208,161),(208,175))}
for district,pair in control.items():
    h=[terrain(*xy) for xy in pair]
    assert h[1]-h[0]>.6 and all(abs(a-b)<.012 for a,b in zip(h,data['relief'][district])),(district,h)
# Check slopes on the imported surfaces, independently of the generator.
for y in (540,555,571,588,603,618,634):
    height=elevation('CY_Ramp_concrete',105,y)
    target=3.97-max(0,602.86876-y-32)*4.905/40
    assert abs(height-target)<.016,(y,height,target)
assert walk[1][1]<636
def surface_height(material,x,y):
    levels=[elevation(name,x,y) for name in material]
    return max(h for h in levels if h is not None)
red=['CY_Monitor_redpave','CY_Monitor_border']
levels=[surface_height(red,105,y) for y in range(640,675)]
assert all(b>a for a,b in zip(levels,levels[1:])) and levels[-1]-levels[0]>1.38
assert min(surface_height(red,105,y)-terrain(105,y) for y in range(640,675))>.01
ramp=[elevation('CY_Clinic_pavers',327.57,171.82+i) for i in range(17)]
assert all(a>b for a,b in zip(ramp,ramp[1:]))
assert abs(elevation('CY_Clinic_pavers',327.57,188.05)-terrain(327.57,188.05))<.055
assert abs(elevation('CY_North12_zinc',-182.7,900.5)-3.28)<.01
assert elevation('CY_Dining_step',-62,423.1)>5.2
assert elevation('CY_Dining_step',-52.15,427.4) is None
assert elevation('CY_CuiDining_pavers',-194,423.33)>1.7
assert elevation('CY_RunTwo_concrete',322,62.46)>3.11
assert elevation('CY_RunDining_pavers',370,-32.02)>2.59
assert 'CY_Labs_pavers' not in names
for x in (-58.5,27.5):assert elevation('CY_Skywalk_darkstone',x,251) is None
assert elevation('CY_Skywalk_darkstone',-15.5,251)>15.8
a=math.atan2(-7,-99)
def wenli(u,d):return (233.5+math.cos(a)*u+math.sin(a)*d,156.5+math.sin(a)*u-math.cos(a)*d)
for u in (20.6,25,29.4):
    garage=[elevation('CY_Wenli_slate',*wenli(u,d)) for d in range(3,19)]
    assert all(a<b for a,b in zip(garage,garage[1:]))
    assert all(z>terrain(*wenli(u,i)) for i,z in enumerate(garage,3)),(u,garage)
assert elevation('CY_Wenli_pavers',*wenli(10,13))>3.25
for side,j,u,d,going,rest in [('SW',0,-1,55.1,.54,2.25),('NE',2,0,53.92,.431,1.68),('NW',3,-3,58.65,.397,1.83)]:
    ang=math.radians(-33.25+90*j)
    def sample(v):return (-181+math.cos(ang)*u+math.sin(ang)*v,4+math.sin(ang)*u-math.cos(ang)*v)
    toe=d+32*going+rest
    heights=[elevation('CY_Lib'+side+'_concrete',*sample(toe-(k+.5)*going-(rest if k>=16 else 0))) for k in range(32)]
    assert all(.165<b-a<.185 for a,b in zip(heights,heights[1:])),(side,heights)
    assert .13<heights[0]-terrain(*sample(toe))<.22 and heights[-1]>6.65
assert data['roadChecks']['after']==0 and data['roadChecks']['channelSamples']==165
for x in range(-31,13,3):
    for y in (-35,-30,-25):assert abs(terrain(x,y)+1.55)<.01
assert elevation('CY_Bridge_asphalt27',-10,-29)>terrain(-10,-29)+2.7
for x in (-47.99,27.99):
    for offset in (-8.,0,8.):
        y=-28.55-.0061*(x+8)**2+offset
        surface=elevation('CY_Bridge_pavers' if offset else 'CY_Bridge_asphalt27',x,y)
        assert abs(surface-terrain(x,y))<.06,(x,y,surface,terrain(x,y))
labels={'Library':'05  逸夫图书馆','Lanterns':'05  逸夫图书馆','Xuehai':'03  学海苑教学组团',
        'Towers':'03  学海苑教学组团','Athletics':'06a  田径场设施','SportsCentre':'06b  天健苑体育中心主馆',
        'SouthSteps':'06c  南侧广场与西南向大台阶','Annex':'06d  副馆与双层连廊','SportsPark':'06e  体育公园',
        'Stand':'06f  西看台','Seats':'06g  西看台座席','Canopy':'06h  西看台挑棚','Ramp':'06i  西看台背坡',
        'WestGarden':'01b  映天路西侧阶梯园','EastGarden':'01c  映天路东侧林园',
        'Bay':'04  学海湾南馆与临水平台','Zhixin':'02a  至馨苑综合服务楼','Link':'02b  二层连廊',
        'Dining':'02c  萃园一食堂','Parcel':'02d  快递服务中心','Square':'02e  萃园广场与学海路',
        'Boundary':'08  校界围墙与外围道路','Design':'07  至美苑设计楼','Yingtian':'01a  天印湖映天路'}
labels.update({'Gate'+str(i):'09'+chr(96+i)+'  '+str(i)+' 号门' for i in range(1,6)})
extra={'Pavilion':'06j  北田径场红砖广场配楼','Clinic':'12  校门诊部与坡道','North12':'13a  萃园十二幢','CuiDorm':'13b  萃园公寓',
       'RunDorm':'13c  润园公寓','CuiDining':'02f  萃园二食堂','RunDining':'14a  润园一食堂','RunTwo':'14b  润园二食堂',
       'Monitor':'06k  体质监测中心与下坡','LibSW':'05a  图书馆西南大楼梯','LibNE':'05b  图书馆东北大楼梯',
       'LibNW':'05c  图书馆西北大楼梯','LibSE':'05d  图书馆临湖入口','LibFronts':'05e  图书馆幕墙与花窗',
       'PondStreet':'15  润园小吃街','NStreet':'02g  北区商街','Bridge':'04b  学海湾南桥',
       'Wenli':'07b  至和苑文理楼','Labs':'16  基础实验中心','Admin':'17  湖畔行政楼',
       'WestLabs':'18  工程实践区','Skywalk':'03b  教学楼架空连廊',
       'Information':'19  信息楼','Business':'20  商学院'}
assert all(any(n.startswith('CY_'+k+'_') for n in names) for k in extra)
labels.update(extra)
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
scene['model_source']='NJIT V28 · Jiangning · 118.877° E 31.9248° N · elevations and architectural details are estimates'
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
camera('06 体育中心南入口',(223.05,395.61,7.07),(259,437,11.69),26.8)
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
# (east, north, yaw, pitch, radius, target above grade) matches the web view.
local_views=[
    ('南馆小桥',-10,-30,1.05,0.27,73,3.1),
    ('学海苑连廊',-15.5,251,1.32,-0.144,20,7.31),
    ('萃园十二幢',-166,905,0.664,0.201,61,7.25),
    ('北区商街',-18,534,-0.82,-0.101,24,6.92),
    ('萃园二食堂',-189,424,2.653,-0.098,30,6.62),
    ('润园一食堂',372,-33,-2.93,-0.09,44,7.53),
    ('润园二食堂',325,65,2.41,-0.178,34,7.82),
    ('润园小吃街',505,-10,-1.04,0.29,66,5.1),
    ('门诊部',333,164,-2.895,-0.096,32,4.73),
    ('商学院',-339,-172,0.31,0.01,56,9.11),
    ('信息楼',-211,-225,0.5,0.05,56,8.92),
    ('文理楼',218,158,-1.697,-0.057,39,6.02),
    ('工程实践区',-570,-120,0.53,0.53,148,6.84),
    ('基础实验中心',-221,195,1.15,0.42,110,6.9),
    ('行政楼',-310,-418,1.22,0.459,131,7.09),
    ('体育中心副馆连廊',333,480,0.68,0.023,48,7.78),
    ('图书馆主入口',-211,-42,2.03,-0.132,54,10.21),
    ('学海湾临水台阶',-15.5,157,1.4,0.21,103,8.2),
    ('北田径场红砖广场',110,699,2.243,.075,31,2.79),
    ('萃园一食堂侧梯',-58,431,1.04,0.169,35,6.02),
    ('图书馆东北楼梯',-153,49,-0.843,0.049,49,10.64),
    ('图书馆西北楼梯',-230,36,-2.4,0.116,70,9.23),
    ('图书馆临湖入口',-129,-24,0.87,-0.108,57,9.16),
    ('体质监测中心',108,637,-1.704,0.038,40,6.09),
    ('南馆桥下',-11,-29,1.15,0.038,38,1.87),
    ('5 号门湖畔路口',540,-244,1.87,1.105,177,2),
    ('润园宿舍支路',521,-239,0.71,0.08,45,2.41),
]
for i,(name,x,y,yaw,pitch,d,h) in enumerate(local_views,20):
    z=terrain(x,y)+h
    a=x+math.cos(yaw)*math.cos(pitch)*d
    b=y-math.sin(yaw)*math.cos(pitch)*d
    camz=max(terrain(a,b)+1.7,z+d*math.sin(pitch))
    camera('%02d %s'%(i,name),(a,b,camz),(x,y,z),26 if d<110 else 20)
scene['camera_help']+='，'+ '，'.join('%d %s'%(i,row[0]) for i,row in enumerate(local_views,20))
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
        v=s.region_3d;v.view_perspective='ORTHO';v.view_distance=1530
        v.view_location=Vector((-44,82,6));v.view_rotation=allcam.rotation_euler.to_quaternion()
bpy.ops.file.pack_all()
assert all(img.packed_file for img in bpy.data.images if img.source=='FILE' and img.users>0)
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
data.update(blender=bpy.app.version_string,mesh_count=len(objects),views=len(scene.timeline_markers))
manifest.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
print('NJIT28 audited',len(objects),len(groups),len(scene.timeline_markers),output.stat().st_size)

