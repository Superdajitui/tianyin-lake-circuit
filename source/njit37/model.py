"""Build from an open NJIT-34.blend in a dedicated Blender process. No input file writes."""
from pathlib import Path
import json,math,sys
import bpy,numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WORK=ROOT/'build37'
sys.path.insert(0,str(HERE))
import grove
s=bpy.context.scene
OLD=['trunk','leaf','fern','pine','willow','lime','cherry']
PALETTE={'Sakura':'eab9b5','Ginkgo':'93ae57','Deciduous':'739a55','Evergreen':'446e55'}
def new_group(name):
    group=bpy.data.collections.new(name)
    s.collection.children.link(group)
    return group

def finish(name,hexcol,rough=.86,texture=None):
    rgb=[(int(hexcol[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]
    mat=bpy.data.materials.new('Mat_'+name)
    mat.use_nodes=True
    mat.diffuse_color=rgb
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    ps=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    ps.inputs['Base Color'].default_value=rgb
    ps.inputs['Roughness'].default_value=rough
    def image(fn,noncolor,y):
        node=nodes.new('ShaderNodeTexImage');node.location=(-930,y)
        node.image=bpy.data.images.load(str(WORK/(fn+'.png')),check_existing=True)
        if noncolor:node.image.colorspace_settings.name='Non-Color'
        node.image.pack()
        return node.outputs['Color']
    if texture:
        normal=nodes.new('ShaderNodeNormalMap');normal.location=(-415,-130)
        normal.inputs['Strength'].default_value=.59
        link(image(texture+'Normal',True,-200),normal.inputs['Color'])
        link(normal.outputs[0],ps.inputs['Normal'])
        separate=nodes.new('ShaderNodeSeparateColor');separate.location=(-415,180)
        link(image(texture+'ORM',True,140),separate.inputs[0])
        link(separate.outputs[1],ps.inputs['Roughness'])
        if texture=='Sidewalk':link(image('Slabs',False,495),ps.inputs['Base Color'])
    if name.startswith('Leaf_'):
        col=nodes.new('ShaderNodeVertexColor');col.layer_name='COLOR_0';col.location=(-760,330)
        mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(-390,310)
        mix.inputs[0].default_value=1
        mix.inputs[1].default_value=rgb
        link(col.outputs[0],mix.inputs[2]);link(mix.outputs[0],ps.inputs['Base Color'])
    return mat

def rename(n):
    k=n.split('_')[-1]
    if n=='Terrain':return 'Mat_Grass'
    if k in ('roof','labroof32','tar31','solar32','rooftile','roof33') or 'roof' in k.lower():return 'Mat_Roof_'+n
    if k in ('lawn','turf','grass','sod'):return 'Mat_Grass_'+n
    if k in ('trunk','bark','stalk'):return 'Mat_Tree_Bark_'+n
    if k in ('cypress','hedge','sprouts','pine'):return 'Mat_Leaf_Evergreen_'+n
    if k in ('linden','sunleaf','lime'):return 'Mat_Leaf_Ginkgo_'+n
    if k in ('leaf','fern','olive','frond','willow'):return 'Mat_Leaf_'+('Sakura' if k=='leaf' and any(x in n for x in ('Bay','Garden','Yingtian','Towers','Square','Lib')) else 'Deciduous')+'_'+n
    if k in ('asphalt','asphalt27','Road'):return 'Mat_Road_Asphalt_'+n
    if k in ('curb30','pavers','walkway32'):return 'Mat_Road_'+('Curb' if k=='curb30' else 'Sidewalk')+'_'+n
    if k in ('edgeLED','standlight','honey','lamp','bulb','light'):return 'Mat_Lamp_'+n
    return n

def prepare():
    assert Path(bpy.data.filepath)==ROOT/'NJIT-34.blend' and s.get('campus34_owned')
    assert len(s.objects)==1590 and not bpy.data.collections.get('Backup_Original')
    backup=new_group('Backup_Original')
    backup.hide_render=backup.hide_viewport=True
    names={}
    for ob in list(s.objects):
        if ob.type!='MESH':continue
        n=ob.name
        if n in OLD:
            backup.objects.link(ob)
            for c in list(ob.users_collection):
                if c!=backup:c.objects.unlink(ob)
            continue
        label=rename(n)
        if label!=n:
            assert ob.active_material.name==n
            names[n]=label
        if n=='Terrain' or label.startswith(('Mat_Road_','Mat_Leaf_','Mat_Tree_')) or n.startswith(('CY_Paving30','CY_Square_Paving','CY_Boundary_Verge')):
            original=ob.copy()
            original.data=ob.data.copy()
            original.name='Original_'+n
            backup.objects.link(original)
            original.active_material=ob.active_material.copy()
            original.active_material.name='Original_'+n
        if label!=n:ob.active_material.name=label
    (WORK/'names.json').write_text(json.dumps(dict(rename=names,remove=OLD),indent=1))
    print('Retained:',len(backup.objects),'original objects;',len(names),'named surfaces')

def trees():
    group=new_group('Campus_Trees')
    bark=finish('Tree_Bark','654b3b')
    leaves={k:finish('Leaf_'+k,c) for k,c in PALETTE.items()}
    templates=[grove.grow(i,bark,leaves[k]) for i,k in enumerate(grove.SPECIES)]
    for j,(idx,hidden,x,y,z,r,h,a,b,c) in enumerate(np.load(WORK/'trees.npy')):
        i=int(idx)
        o=bpy.data.objects.new(grove.FORMS[i]+'_%04d'%j,templates[i])
        o.location=(x,y,z)
        o.rotation_euler=(b,c,a)
        o.scale=(r/3,r/3,h/8)
        o['raceHide']=bool(hidden)
        group.objects.link(o)
    print('Grove',len(group.objects),'instances /',len(templates),'meshes')

def shift_bay():
    original=np.load(WORK/'bay.npz')
    moves=json.loads((WORK/'moves.json').read_text())
    for name in moves:
        data=bpy.data.objects[name].data
        before=np.empty(len(data.vertices)*3,dtype='f')
        data.vertices.foreach_get('co',before)
        assert np.allclose(before.reshape(-1,3),original[name],atol=.0011),name
    for name,ranges in moves.items():
        data=bpy.data.objects[name].data
        pts=original[name]
        ids=original[name+'_id']
        for lo,hi,x,z,ny in ranges:
            pts[(ids>=lo)&(ids<hi)]+=[x,-ny,z]
        data.vertices.foreach_set('co',pts.astype('f').ravel())
        data.update()
    print('Adjusted bay meshes',len(moves))

def build_roads():
    group=new_group('Campus_Roads')
    survey=np.load(WORK/'roads.npz')
    # Blender drops unreferenced vertices, so use the original pre-import GLB grid.
    p=survey['grid']
    assert p.shape==(385*385,3)
    def height(xy):
        u,v=((xy-p[0,:2])*[1,-1]*384/2048).T
        i,j=u.astype(int),v.astype(int)
        k=i+j*385
        a,b=u-i,v-j
        return (p[k,2]*(1-np.maximum(a,b))+p[k+386,2]*np.minimum(a,b)
               +p[k+1,2]*np.maximum(a-b,0)+p[k+385,2]*np.maximum(b-a,0))
    def mesh(key,verts,faces,color,rough,tex=None):
        m=bpy.data.meshes.new('Road_'+key)
        v=np.asarray(verts)
        v[:,2]+=height(v[:,:2])
        m.from_pydata(v.tolist(),[],np.asarray(faces).tolist())
        m.update()
        m.validate(verbose=False)
        uv=m.uv_layers.new(name='UVMap')
        lt=np.empty(len(m.loops),dtype=np.int32)
        m.loops.foreach_get('vertex_index',lt)
        uv.data.foreach_set('uv',(v[lt,:2]/(2.4 if key=='Sidewalk' else 1.72)).astype('f').ravel())
        m.materials.append(finish('Road_'+key,color,rough,tex))
        obj=bpy.data.objects.new(m.name,m)
        group.objects.link(obj)
    for key,col,offset in [('Asphalt','596267',.032),('Sidewalk','bfb5a3',.158)]:
        xy=survey[key]
        mesh(key,np.c_[xy,np.full(len(xy),offset)],survey[key+'Faces'],col,.86,key)
    vs=[];fs=[]
    # Five centimetre bullnose, low reveal and a pitched return to garden grade.
    for line in np.split(survey['curb'],np.where(np.diff(survey['curb'][:,4])!=0)[0]+1):
        direction=line[1,:2]-line[0,:2]
        if direction[0]*line[0,3]-direction[1]*line[0,2]<0:line=line[::-1]
        for j,(x,y,u,v,_) in enumerate(line):
            a=len(vs)
            for d,z in [(-.055,.024),(-.055,.143),(-.023,.184),(.16,.184),(.185,.154)]:
                vs.append([x+d*u,y+d*v,z])
            if j:
                for k in range(4):fs.append([a-5+k,a+k,a+k+1,a-4+k])
    for line in np.split(survey['returns'],np.where(np.diff(survey['returns'][:,2])!=0)[0]+1):
        for j,(x,y,_) in enumerate(line):
            a=len(vs)
            vs.extend([(x,y,.021),(x,y,.158)])
            if j:fs.append([a-2,a-1,a+1,a])
    mesh('Curb',vs,fs,'c5c4b8',.78,'Curb')
    # A slim umber stone edging against lawns, kept out of path openings.
    vs=[];fs=[]
    for line in np.split(survey['rim'],np.where(np.diff(survey['rim'][:,4])!=0)[0]+1):
        for j,(x,y,u,v,_) in enumerate(line):
            a=len(vs)
            for d,z in [(-.082,.167),(.014,.167),(.034,.017)]:vs.append([x+d*u,y+d*v,z])
            if j:
                for k in range(2):
                    face=[a-3+k,a+k,a+k+1,a-2+k]
                    dx,dy=line[j,:2]-line[j-1,:2]
                    fs.append(face if dx*v-dy*u>0 else face[::-1])
    mesh('GardenEdge',vs,fs,'8f8a74',.89)
    vs=[];fs=[]
    def rect(x,y,u,v,l,w,z,dl=0,dw=0):
        if l>1.15:
            for i in range(4):rect(x,y,u,v,l/4,w,.043,dl+(i-1.5)*l/4,dw)
            return
        a=len(vs)
        for along,across in [(-l,-w),(l,-w),(l,w),(-l,w)]:
            vs.append([x+u*(along*.5+dl)-v*(across*.5+dw),y+v*(along*.5+dl)+u*(across*.5+dw),z])
        fs.append([a,a+1,a+2,a+3])
    for x,y,u,v,w in survey['zebra']:
        n=int(w/.83)
        for j in range(n):rect(x,y,u,v,3.34,.416,.056,dw=.83*(j-(n-1)*.5))
    for row in survey['paint']:rect(*row,2.96,.118,.058)
    mesh('Marking',vs,fs,'e7e4d4',.71)
    vs=[];fs=[]
    for row in survey['covers']:rect(*row,.82,.44,.063)
    mesh('Drain',vs,fs,'272f33',.58)
    vs=[];fs=[]
    for row in survey['covers']:
        for j in range(-4,5):rect(*row,.043,.41,.074,j*.085)
        for side in [-1,1]:rect(*row,.85,.037,.075,dw=side*.221)
    mesh('Grille',vs,fs,'727979',.46)
    print('Road objects',[(o.name,len(o.data.polygons)) for o in group.objects])

if __name__=='__main__':
    prepare()
    trees()
    shift_bay()
    build_roads()
    s['campus37_owned']=True
    bpy.context.view_layer.update()
    print('Generated V37 in memory only')
