"""Linked bark and two-sided botanical cutouts. Local unit is one metre."""
import math,random,bpy
from math import sin,cos,tau
from mathutils import Vector
FORMS=['Yoshino','Maidenhair','Plane','Camphor','Willow']
SPECIES=['Sakura','Ginkgo','Deciduous','Evergreen','Deciduous']
def grow(i,wood,canopy):
    rng=random.Random(903+i)
    verts=[];uv=[];tones=[];faces=[];mats=[]
    def point(p,u,v,t):
        verts.append(tuple(p));uv.append((u,v));tones.append(t);return len(verts)-1
    def face(q,slot):
        faces.append(q);mats.append(slot)
    def limb(path,radii,segments):
        # Parallel-transport the radial axis along each curved, tapering stem.
        prev=side=None;dist=0
        for k,p in enumerate(path):
            d=(path[min(k+1,len(path)-1)]-path[max(k-1,0)]).normalized()
            if k:dist+=(p-path[k-1]).length
            if side is None:side=d.cross(Vector((.34,1,0))).normalized()
            side=(side-d*d.dot(side)).normalized()
            v=d.cross(side)
            ring=[]
            for j in range(segments+1):
                a=tau*j/segments
                ring.append(point(p+radii[k]*(cos(a)*side+sin(a)*v),j/segments,dist/2.8,.81+.14*k/len(path)))
            if prev:
                for j in range(segments):
                    face([prev[j],prev[j+1],ring[j+1],ring[j]],0)
            prev=ring
    tilt=[-.13,.07,.16,-.18,.23][i]
    stem=[Vector(v) for v in [(0,0,-.34),(.012,0,.29),(-.082,tilt*.6,1.67),(.09,-.04,3.23),(tilt,.18,4.92),(.17,.038,6.66)]]
    limb(stem,[.235,.167,.145,.111,.063,.027],6)
    sprays=[]
    for j in range(7):
        h=1.83+j*.49+rng.uniform(-.17,.12)
        theta=j*2.399+i*.96+rng.uniform(-.22,.22)
        length=[1.83,1.18,1.78,1.62,1.83][i]*(1.-.058*j)*rng.uniform(.89,1.08)
        reach=Vector((cos(theta),sin(theta),0))
        lateral=Vector((-sin(theta),cos(theta),0))
        level=[3.68,3.87,3.6,3.31,4.2][i]+.419*j+rng.uniform(-.17,.18)
        segment=2 if h<3.23 else 3
        base=stem[segment].lerp(stem[segment+1],(h-stem[segment].z)/(stem[segment+1].z-stem[segment].z))
        end=length*reach+Vector((0,0,level))
        joint=base.lerp(end,.54)+lateral*rng.uniform(-.22,.21)+Vector((0,0,.23))
        limb([base,joint,end],[.089-j*.006,.054,.019],4)
        for sign in [-1,1]:
            tip=joint.lerp(end,.53)+sign*lateral*rng.uniform(.46,.88)+Vector((0,0,rng.uniform(.24,.73)))
            limb([joint,tip],[.039,.011],3)
        sprays.append((end,joint,theta))
    sprays.append((stem[-1],stem[-2],i*.34))
    def cluster(p,q,az,j,n):
        # Each spray projects along a branch with independently rolled leaves.
        a=az+2.401*n+rng.uniform(-.51,.51)
        if n<3:a=az+(n-1)*1.85
        s=math.sin(a);c=math.cos(a)
        base=p.lerp(q,rng.uniform(.02,.6))
        slope=[.68,1.07,.82,.69,.23][i]
        pitch=slope+rng.uniform(-.65,.66)
        if n==0:pitch=.28
        if j==7:pitch+=.4
        if i==4 and n%2==0:pitch=-rng.uniform(.8,1.38)
        d=Vector((c*cos(pitch),s*cos(pitch),sin(pitch)))
        h=Vector((-s,c,0))
        roll=rng.uniform(-1.34,1.34)
        side=cos(roll)*h+sin(roll)*d.cross(h)
        l=[1.98,1.99,2.14,1.99,2.23][i]*rng.uniform(.79,1.14)
        if j==7:l*=.83
        w=l*rng.uniform(.5,.66)
        if i==1:w*=.78
        if i==4 and n%2==0:w*=.68
        start=base-d*l*.12;end=base+d*l*.88
        light=min(.97,rng.uniform(.72,.98)*(.8+.046*j))
        face([point(start-side*w,0,0,.63*light),point(start+side*w,1,0,.61*light),
              point(end+side*w,1,1,light),point(end-side*w,0,1,light*.97)],1)
    for n in range(11):
        for j,group in enumerate(sprays):cluster(*group,j,n)
    m=bpy.data.meshes.new('Tree_'+FORMS[i])
    m.from_pydata(verts,[],faces);m.materials.append(wood);m.materials.append(canopy)
    for p,k in zip(m.polygons,mats):p.material_index=k;p.use_smooth=(k==0)
    layer=m.uv_layers.new(name='UVMap')
    for loop in m.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
    col=m.color_attributes.new(name='COLOR_0',type='BYTE_COLOR',domain='POINT')
    for q,t in zip(col.data,tones):q.color=(t,t,t,1)
    m.update();assert not m.validate()
    return m
