"""Replace only the V37 road collection in an isolated Blender session."""
from pathlib import Path
import bpy,numpy as np,bmesh
ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'build38'
s=bpy.context.scene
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
        link(image(texture+'Color',False,495),ps.inputs['Base Color'])
    return mat

def build_roads():
    group=new_group("Campus_Roads")
    survey=np.load(WORK/"roads.npz")
    # Blender drops unreferenced vertices, so use the original pre-import GLB grid.
    p=survey['grid']
    assert p.shape==(385*385,3)
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from grade38 import grade,sample
    profile=grade(p)
    palette={'Asphalt':('586064',.84),'Sidewalk':('beb5a5',.86),'Curb':('bfbfb2',.85),
             'GardenEdge':('948e7c',.89),'Marking':('e3e1d1',.71),'Drain':('252d31',.58),'Grille':('737e80',.5)}
    for key,(color,rough) in palette.items():
        v=survey[key]
        v[:,2]+=np.where(v[:,2]>0,sample(profile,v[:,:2]),sample(p,v[:,:2]))
        m=bpy.data.meshes.new('Road_'+key)
        m.from_pydata(v.tolist(),[],survey[key+'Faces'].tolist())
        bm=bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
        # Half-edge construction defines the outside of open sheets. Don't flip a
        # disconnected riser according to the notional volume of an open mesh.
        bm.normal_update()
        bm.to_mesh(m);bm.free()
        m.update()
        assert not m.validate(verbose=False),key
        n=np.empty(3*len(m.polygons),dtype='f')
        m.polygons.foreach_get('normal',n)
        n=n.reshape(-1,3).astype(float)
        assert (n[:,2]>=-.00001).all(),(key,n[:,2].min())
        index=np.empty(len(m.loops),dtype='i')
        m.loops.foreach_get('vertex_index',index)
        vv=np.empty(len(m.vertices)*3,dtype='f')
        m.vertices.foreach_get('co',vv)
        q=vv.reshape(-1,3)[index].reshape(-1,3,3).astype(float)
        uv=q[:,:,:2].copy()
        # Vertical faces get true horizontal arc length and elevation. The
        # shoulder uses the same orthonormal tangent basis, independently of tilt.
        wall=n[:,2]<.95
        if wall.any():
            normal=n[wall]
            tangent=np.cross([0,0,1],normal)
            tangent/=np.linalg.norm(tangent,axis=1)[:,None]
            up=np.cross(normal,tangent)
            uv[wall]=q[wall]@np.stack((tangent,up),axis=2)
        uv=(uv/1.92).astype('f')
        uvmap=m.uv_layers.new(name='UVMap')
        uvmap.data.foreach_set('uv',uv.ravel())
        a,b,c=uv.astype(float).transpose(1,0,2)
        area=np.abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))
        assert np.all(area>0),(key,int((area==0).sum()))
        m.materials.append(finish('Road_'+key,color,rough,key if key in ('Asphalt','Sidewalk','Curb') else None))
        obj=bpy.data.objects.new(m.name,m)
        group.objects.link(obj)
        obj['metres_per_tile']=1.92
        assert tuple(obj.scale)==(1.,1.,1.)
        print(obj.name,len(m.vertices),len(m.polygons),round(float(n[:,2].min()),5))

def backup():
    assert s.get('campus37_owned') and Path(bpy.data.filepath)==ROOT/'NJIT-37.blend'
    group=bpy.data.collections['Campus_Roads']
    assert not bpy.data.collections.get('Backup_Roads_37') and len(group.objects)==7
    group.name='Backup_Roads_37'
    group.hide_render=group.hide_viewport=True
    for o in list(group.objects):
        o.name='V37_'+o.name
        o.data.name='V37_'+o.data.name
        o.active_material.name='V37_'+o.active_material.name
        for node in o.active_material.node_tree.nodes:
            if node.type=='TEX_IMAGE':node.image.name='V37_'+node.image.name

if __name__=='__main__':
    backup()
    build_roads()
    s['campus38_owned']=True
    bpy.context.view_layer.update()
    print('In-memory road revision complete.')
