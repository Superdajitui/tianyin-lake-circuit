"""Replace only the V39 road collection in an isolated Blender session."""
from pathlib import Path
import bpy,numpy as np,bmesh
ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'build40'
s=bpy.context.scene
def new_group(name):
    group=bpy.data.collections.new(name)
    s.collection.children.link(group)
    return group

def build_roads():
    group=new_group("Campus_Roads")
    survey=np.load(WORK/"roads.npz")
    # Blender drops unreferenced vertices, so use the original pre-import GLB grid.
    p=survey['grid']
    assert p.shape==(385*385,3)
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    sys.path.insert(0,str(ROOT/'source/njit38'))
    from grade38 import grade,sample
    profile=grade(p)
    from datum import profile as road_level
    palette={'Asphalt':('586064',.84),'Sidewalk':('beb5a5',.86),'Curb':('bfbfb2',.85),
             'GardenEdge':('948e7c',.89),'Marking':('e3e1d1',.71),'Drain':('252d31',.58),'Grille':('737e80',.5)}
    for key,(color,rough) in palette.items():
        v=survey[key]
        v[:,2]+=road_level(v[:,:2],np.where(v[:,2]>0,sample(profile,v[:,:2]),sample(p,v[:,:2])))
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
        m.materials.append(bpy.data.materials['Mat_Road_'+key])
        obj=bpy.data.objects.new(m.name,m)
        group.objects.link(obj)
        obj['metres_per_tile']=1.92
        assert tuple(obj.scale)==(1.,1.,1.)
        print(obj.name,len(m.vertices),len(m.polygons),round(float(n[:,2].min()),5))

