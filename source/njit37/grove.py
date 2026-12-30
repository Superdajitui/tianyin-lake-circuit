"""Five linked meshes, shaped in local metres. XY radius 3 m and nominal height 8 m."""
import math,random
import bpy
from mathutils import Vector
from math import sin,cos,tau

SPECIES=['Sakura','Ginkgo','Deciduous','Evergreen','Deciduous']
FORMS=['Yoshino','Maidenhair','Plane','Camphor','Willow']

def grow(i,bark,leaves):
    rng=random.Random(543+i)
    verts=[];faces=[];tones=[]
    def point(p,t):
        verts.append(tuple(p));tones.append(t)
        return len(verts)-1
    def connect(a,b):
        for j in range(len(a)):
            faces.append((a[j-1],a[j],b[j],b[j-1]))
    def limb(path,sides):
        prev=[]
        for k,(x,y,z,w) in enumerate(path):
            t=Vector(path[min(k+1,len(path)-1)][:3])-Vector(path[max(0,k-1)][:3])
            u=t.cross(Vector((.24,1,0))).normalized()
            v=t.normalized().cross(u)
            ring=[point(Vector((x,y,z))+w*(cos(j*tau/sides)*u+sin(j*tau/sides)*v),.77+.17*k/len(path)) for j in range(sides)]
            if prev:connect(prev,ring)
            prev=ring
    sway=[.28,-.17,.22,-.12,.37][i]
    limb([(0,0,-.46,.285),(.02,0,.35,.224),(-sway*.34,.065,1.91,.166),
          (sway*.46,-.045,3.28,.137),(sway,.12,4.52,.085),(.18,.24,6.56,.037)],7)
    clusters=[]
    # Subtle asymmetry in branch height, spread and radial order.
    for j in range(6):
        a=j*2.40+i*.65+rng.uniform(-.23,.23)
        r=[1.95,1.19,1.74,1.48,1.8][i]*rng.uniform(.8,1.12)*(1-j*.042)
        x,y=r*cos(a),r*sin(a)
        z=[4.52,4.35,4.42,4.08,4.98][i]+j*.388+rng.uniform(-.24,.3)
        limb([(0,0,1.95+j*.413,.102-j*.008),(.55*x,.48*y,z-.96,.072), (x,y,z,.034)],4)
        clusters.append((x,y,z,[1.63,1.25,1.66,1.65,1.46][i],[1.34,1.74,1.53,1.62,1.95][i]))
    wood=len(faces)
    clusters.append((sway,.15,6.52,1.74 if i!=1 else 1.21,1.63))
    for j,(x,y,z,r,h) in enumerate(clusters):
        phase=rng.random()*tau
        n=6 if j<6 else 7
        shade=rng.uniform(.80,1.03)
        top=point((x+.18*r,y+.09*r,z+h*rng.uniform(.91,1.12)),1.0)
        bottom=point((x-.13*r,y-.12*r,z-h*(1.3 if i==4 else .83)),.44)
        prev=[]
        for row in range(2):
            ring=[]
            for k in range(n):
                a=phase+(k+.28*row)*tau/n
                scale=r*rng.uniform(.75,1.16)*(1-row*(.39 if i==1 else .17))
                ring.append(point((x+scale*cos(a),y+scale*sin(a),z+h*(.77*row+rng.uniform(-.38,-.06))),min(1,(.69+row*.25)*shade*rng.uniform(.86,1.13))))
            for k in range(n):
                if row:
                    faces.append((ring[k-1],ring[k],top))
                    faces.append((prev[k-1],prev[k],ring[k]))
                    faces.append((prev[k-1],ring[k],ring[k-1]))
                else:faces.append((ring[k],ring[k-1],bottom))
            prev=ring
    m=bpy.data.meshes.new('Tree_'+FORMS[i])
    m.from_pydata(verts,[],faces)
    m.materials.append(bark);m.materials.append(leaves)
    for p in m.polygons:
        p.material_index=int(p.index>=wood)
        p.use_smooth=True
    uv=m.uv_layers.new(name='UVMap')
    for l in m.loops:
        x,y,z=verts[l.vertex_index]
        uv.data[l.index].uv=(x*.23+y*.12,z*.25)
    col=m.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='POINT')
    for q,v in zip(col.data,tones):q.color=(v,v,v,1)
    m.update()
    assert not m.validate()
    return m
