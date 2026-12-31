"""Editable window bays, roof flashings, plant and handrails."""
import math,bpy,bmesh,numpy as np,random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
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
def module(style,mats):
    s=Shape();wide=style=='Atrium'
    w=1.886 if wide else 1.24 if style=='Brick' else 1.592
    low=.18 if wide else .82 if style=='Brick' else .78
    high=3.84 if wide else 3.34
    def rect(x,l,h,depth):
        return [(-x,depth,l),(x,depth,l),(x,depth,h),(-x,depth,h)]
    # Outward is -Y. Reveal and sill are part of the opening, not a texture.
    edge=rect(2,0,4,.018);finish=rect(1.981,.018,3.982,-.016)
    aperture=rect(w+.024,low-.024,high+.024,-.016)
    throat=rect(w,low,high,.012)
    frame=rect(w,low,high,.176)
    glass=rect(w-.079,low+.077,high-.073,.199)
    s.join(finish,aperture,0)
    s.surface(glass,2)
    s.join(frame,glass,1)
    s.join(throat,frame,0)
    s.join(edge,finish,0)
    s.join(aperture,throat,0)
    # The front planes and returns of the actual anodized profiles.
    def member(x,l,r,h,y,b,edges):
        a=[(x,y,l),(r,y,l),(r,y,h),(x,y,h)]
        s.surface(a,1);s.join([(i,b,k) for i,_,k in a],a,1,edges)
    for x in [-w*.336,w*.336]:member(x-.025,low+.065,x+.025,high-.064,.146,.197,(1,3))
    member(-w+.07,high-.677,w-.07,high-.627,.132,.197,(0,2))
    member(-w-.064,low-.081,w+.064,low-.012,-.113,.168,(0,1,2,3))
    return s.mesh('Module_'+style,mats)
def roof_sites(scene):
    # Ray-check each proposed mount against the actual roof and existing plant.
    verts=[];tri=[];who=[]
    for ob in list(scene.objects):
        if ob.type!='MESH' or not ob.visible_get() or ob.name.startswith(('Road_','V37_','Original_')):continue
        if ob.dimensions.z+ob.location.z<0 or ob.active_material.name.startswith(('Mat_Leaf','Mat_Tree')):continue
        m=ob.data
        if max(z[2] for z in ob.bound_box)<6:continue
        m.calc_loop_triangles()
        v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v)
        ix=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',ix)
        ofs=len(verts);verts.extend(v.reshape(-1,3).tolist());tri.extend((ix.reshape(-1,3)+ofs).tolist())
        who.extend([ob.name]*len(m.loop_triangles))
    b=BVHTree.FromPolygons(verts,tri,all_triangles=True)
    points=[]
    for ob in scene.objects:
        if ob.name.split('_')[-1] not in ('roof','labroof32') or not ob.visible_get():continue
        v=np.array([v.co[:] for v in ob.data.vertices])
        for p in ob.data.polygons:
            if p.normal.z<.99:continue
            x,y,z=v[list(p.vertices)].mean(0)
            if z<9 or any(math.hypot(x-u,y-v)<27 for u,v,w in points):continue
            def fits(x,y):
                q,n,k,_=b.ray_cast((x,y,60),(0,0,-1),65)
                return q and who[k]==ob.name and abs(q.z-z)<.015
            if all(fits(x+a,y+c) for a in (-2.8,-1.4,0,1.4,2.8) for c in (-1.64,0,1.64)):
                points.append((x,y,z))
    return points
def unit(mats):
    s=Shape()
    for a in (-.54,.54):s.cuboid(0,a,0,2.87,.19,.18,0)
    s.cuboid(0,0,.18,2.62,1.48,1.05,0)
    s.cuboid(0,0,1.23,2.69,1.55,.064,1)
    for x in (-.664,.664):
        s.tube((x,0,1.292),(x,0,1.412),.51,2,14)
        s.tube((x,0,1.414),(x,0,1.456),.117,1,9)
        for y in range(-4,5):
            half=math.sqrt(.49**2-(y*.1)**2)
            s.cuboid(x,y*.10,1.415,half*2,.022,.025,1)
    for y in [-.75,.75]:
        s.cuboid(0,y,.267,2.36,.032,.85,2)
        for j in range(8):s.cuboid(0,y*1.037,.31+j*.103,2.42,.061,.031,1)
    s.tube((1.24,0,.83),(2.03,0,.83),.188,0,10)
    s.tube((2.03,0,.01),(2.03,0,.87),.19,0,10)
    return s.mesh('Roof_Plant',mats,.009)
def court(mats):
    # Two rail returns and a stainless intermediate rail at the long stair.
    s=Shape()
    for sign in [-1,1]:
        for u in [14.,43.5]:
            a=math.atan(.01052*u)
            def pos(d,h):return (-15.5+sign*(u+d*sin(a)),165.15-.00526*u*u+d*cos(a),h)
            for h,r in [(5.08,.041),(4.69,.026)]:s.tube(pos(-1.4,h),pos(-14.08,h-2.36),r,1)
            for i in range(8):
                t=i/7;d=-1.4-12.68*t
                s.tube(pos(d,3.97-2.36*t),pos(d,5.08-2.36*t),.036,1)
    # Glass entrance canopy and fascia, tied back to the two jambs.
    s.cuboid(-15.5,161.18,7.62,13.2,3.56,.092,2)
    s.cuboid(-15.5,159.38,7.52,13.38,.126,.195,1)
    for j in range(-3,4):
        s.cuboid(-15.5+j*2.11,161.17,7.46,.073,3.46,.147,1)
        if abs(j) in (1,3):s.tube((-15.5+j*2.11,159.53,7.74),(-15.5+j*2.11,163.22,8.93),.022,1)
    return s.mesh('Bay_Entrance_Rails',mats,.008)

