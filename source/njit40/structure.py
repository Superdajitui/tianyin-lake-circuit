"""Reusable sections for the bridge solids."""
import bpy,bmesh
from mathutils import Vector
from math import cos,sin,pi,tau
class Shape:
    def __init__(self):
        self.v=[];self.faces=[];self.slots=[]
    def surface(self,pts,slot):
        i=len(self.v);self.v.extend(pts)
        self.faces.append(tuple(range(i,i+len(pts))));self.slots.append(slot)
    def join(self,a,b,slot,indices=(0,1,2,3)):
        for i in indices:
            j=(i+1)%len(a)
            self.surface([a[i],a[j],b[j],b[i]],slot)
    def cuboid(self,x,y,z,dx,dy,h,slot):
        pts=[(x+u*dx*.5,y+v*dy*.5,z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        top=[(x,y,z+h) for x,y,z in pts]
        self.surface(top,slot);self.surface(pts[::-1],slot);self.join(pts,top,slot)
    def tube(self,a,b,r,slot,n=7):
        a=Vector(a);b=Vector(b);d=(b-a).normalized()
        u=d.orthogonal().normalized();v=d.cross(u)
        ring=[r*(u*cos(i*tau/n)+v*sin(i*tau/n)) for i in range(n)]
        base=[a+p for p in ring];end=[b+p for p in ring]
        self.join(base,end,slot,range(n))
        self.surface(base[::-1],slot);self.surface(end,slot)
    def mesh(self,key,mats,bevel=0):
        m=bpy.data.meshes.new(key);m.from_pydata(self.v,[],self.faces)
        for mat in mats:m.materials.append(mat)
        for p,id in zip(m.polygons,self.slots):p.material_index=id
        if bevel:
            b=bmesh.new();b.from_mesh(m)
            bmesh.ops.remove_doubles(b,verts=list(b.verts),dist=.00005)
            b.normal_update()
            edges=[e for e in b.edges if e.is_manifold and e.calc_face_angle(0)>.56]
            if edges:bmesh.ops.bevel(b,geom=edges,offset=bevel,segments=1,affect='EDGES',clamp_overlap=True)
            b.normal_update();b.to_mesh(m);b.free()
        m.update();m.validate()
        unwrap(m)
        return m
def unwrap(m):
    uv=m.uv_layers.active or m.uv_layers.new(name='UVMap')
    for p in m.polygons:
        n=p.normal
        axis=0 if abs(n.x)>abs(n.y) else 1
        for j in p.loop_indices:
            x,y,z=m.vertices[m.loops[j].vertex_index].co
            uv.data[j].uv=(x*.25,y*.25) if abs(n.z)>.65 else ((x if axis else y)*.25,z*.25)
