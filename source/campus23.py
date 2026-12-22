"""NJIT Jiangning. Local metres, east/north, origin 118.877 E 31.9248 N.
OpenStreetMap contributors (ODbL). Heights and facades are illustrative.
Run from repo root with the versions in campus-blender.yml.
"""
import json, math, random
from collections import defaultdict
import bpy
from shapely import Polygon, Point, LineString, box, union_all, constrained_delaunay_triangles
from shapely.affinity import rotate

bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(23)
ways=json.load(open('assets/campus23.json',encoding='utf8'))['ways']
boundary=Polygon(next(p for i,t,p in ways if i==467542562)).buffer(0)
batches=defaultdict(lambda:([],[]))

def face(key,points):
    vs,fs=batches[key]
    fs.append(list(range(len(vs),len(vs)+len(points))))
    vs.extend(points)

def parts(g):
    if g.is_empty:return
    if g.geom_type=='Polygon':
        if g.area>.01:yield g
    elif hasattr(g,'geoms'):
        for child in g.geoms:yield from parts(child)

def top(g,z,key):
    for poly in parts(g):
        for tri in constrained_delaunay_triangles(poly).geoms:
            pts=[(x,y,z) for x,y in list(tri.exterior.coords)[:3]]
            face(key,pts if tri.exterior.is_ccw else pts[::-1])

def sides(g,z,h,key,windows=False):
    for poly in parts(g):
        for ring in [poly.exterior,*poly.interiors]:
            for a,b in zip(ring.coords, list(ring.coords)[1:]):
                x,y=a
                dx,dy=b[0]-x,b[1]-y
                length=math.hypot(dx,dy)
                if length<.05:continue
                face(key,[(*a,z),(*b,z),(*b,h),(*a,h)])
                if windows and length>3:
                    n=max(1,round(length/3.8))
                    for j in range(n):
                        for k in range(max(1,int(h/3.5))):
                            def pt(u,v):
                                return (x+dx*(j+u)/n+dy*.08/length,y+dy*(j+u)/n-dx*.08/length,v+3.5*k)
                            face('Glass_36566a',[pt(.14,1),pt(.86,1),pt(.86,2.8),pt(.14,2.8)])

def solid(g,z,h,key):
    sides(g,z,h,key)
    top(g,h,key)

def photo(points):
    # North-up satellite reference, registered to the two stadiums and library
    return Polygon([((x-437)*2.84,(432-y)*2.83) for x,y in points]).buffer(0)

east=photo([(407,477),(418,450),(429,445),(445,445),(457,451),(475,451),(508,439),(532,437),(549,443),(573,466),(597,505),(595,528),(583,546),(565,556),(554,584),(527,586),(518,602),(544,619),(549,648),(541,658),(481,637),(466,619),(453,584),(434,535)])
water=[east]
woods=[]
buildings=[]
roads=defaultdict(list)
sports=[]
for i,t,p in ways:
    if 'highway' in t and len(p)>1:
        kind=t['highway']
        width={'footway':2.8,'pedestrian':5,'steps':3,'service':5.5,'primary':11,'tertiary':10}.get(kind,8)
        if kind in ['motorway','motorway_link','services']:continue
        line=LineString(p).intersection(boundary.buffer(19))
        if not line.is_empty:roads[width].append(line)
    if len(p)<4 or p[0]!=p[-1]:continue
    g=Polygon(p).buffer(0)
    if g.is_empty or not boundary.covers(g.representative_point()):continue
    if t.get('natural')=='water':water.append(g)
    elif t.get('natural') in ['wood','scrub']:woods.append(g)
    elif 'building' in t:buildings.append((i,t,g))
    elif 'sport' in t:sports.append((i,t,g))

island=next(Polygon(p) for i,t,p in ways if i==467729317)
lake=union_all(water).difference(island)
top(box(-4200,-4200,4200,4200),-.35,'Surroundings_93a78e')
top(boundary,0,'Lawn_83a565')
top(lake.buffer(2),.04,'Bank_bcb591')
top(lake,.08,'Tianyin_357d86')
top(island,.1,'Reserve_416e45')
paved=[]
for j,(width,lines) in enumerate(sorted(roads.items())):
    path=union_all(lines).buffer(width/2,quad_segs=3)
    paved.append(path)
    top(path.buffer(.55,quad_segs=2),.12+j*.024,'Kerb_d1ccb9')
    top(path,.134+j*.024,'Walk_c2b9a4' if width<=5 else 'Road_717778')

for i,t,g in buildings:
    name=t.get('name','')
    blue='翠园' in name and ('幢' in name or '公寓' in name)
    h=3.5*int(float(t.get('building:levels',6 if blue or '润园' in name else 4)))
    h={432338084:31.5,432338094:17.5,432338095:10.5}.get(i,h)
    if i==432338084:
        g=g.difference(rotate(box(-199,-14,-163,22),-33))
    top(g.buffer(2),.11,'Apron_b6ae9f')
    sides(g,0,h,'Brick_b78064' if i%3==0 else 'Stone_e2d6bd',True)
    roof=g.buffer(.56,join_style='mitre',mitre_limit=2)
    solid(roof,h,h+.75,'Blue_6097bc' if blue else 'Slate_60666b' if i%2 else 'Silver_aeaea3')
    if g.area>420:
        cap=g.buffer(-4.2,join_style='mitre')
        solid(cap,h+.75,h+1.4,'Ridge_82b3d2' if blue else 'Parapet_bbb8aa')

def stripe(line,z):
    top(line.buffer(.15,quad_segs=2),z,'SportLines_f6edda')

for i,t,g in sports:
    sport=t['sport']
    if i in (467545620,587857401):
        x,y=g.centroid.coords[0]
        axis=LineString([(x,y-42),(x,y+42)])
        oval=axis.buffer(46)
        sports_key='Athletics_c47454'
        top(oval,.31,sports_key)
        for r in range(37,47):
            stripe(axis.buffer(r).boundary,.325)
        top(axis.buffer(36.7),.33,'Infield_619457')
    if sport=='soccer':
        top(g,.34,'Pitch_699d5a')
        stripe(g.boundary,.36)
        x,y=g.centroid.coords[0]
        stripe(Point(x,y).buffer(9.15).boundary,.36)
        stripe(LineString([(x-35,y),(x+35,y)]),.36)
        for sign in [-1,1]:
            stripe(box(x-20,y+sign*52,x+20,y+sign*36).boundary,.36)
    else:
        top(g,.31,'Court_408d81' if sport=='basketball' else 'CourtBlue_5388a9')
        a,b,c,d=g.bounds
        nx,ny=max(1,round((c-a)/18)),max(1,round((d-b)/31))
        for j in range(nx):
            for k in range(ny):
                u,v=(c-a)/nx,(d-b)/ny
                x,y=a+u*(j+.5),b+v*(k+.5)
                rect=box(x-u*.43,y-v*.43,x+u*.43,y+v*.43)
                if g.covers(rect.centroid):
                    stripe(rect.boundary.intersection(g),.335)
                    stripe(LineString([(x-u*.43,y),(x+u*.43,y)]).intersection(g),.335)
                    stripe(Point(x,y).buffer(1.8,quad_segs=5).boundary,.335)

from shapely import prepare
clear=boundary.difference(union_all([*paved,lake,*[g for _,_,g in buildings+sports]]).buffer(3.8))
forest=union_all([*woods,island])
prepare(clear)
prepare(forest)
for _ in range(27000):
    x,y=random.uniform(-830,690),random.uniform(-825,1006)
    p=Point(x,y)
    if not clear.contains(p) or (not forest.contains(p) and random.random()>.19):continue
    r=random.uniform(2.2,4.8)
    key=random.choice(['Pine_356948','Elm_558549','Laurel_447651','Ash_73994f'])
    ring=[(x+r*math.cos(j*math.pi/3),y+r*math.sin(j*math.pi/3),r*1.5) for j in range(6)]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        face(key,[a,b,(x,y,2.7*r)])
        face(key,[b,a,(x,y,1.4)])
    sides(p.buffer(.28,quad_segs=1),0,r*1.6,'Trunk_705842')
    top(p.buffer(r*1.1,quad_segs=2),.115,'Shade_577844')

for key,(vs,fs) in batches.items():
    mesh=bpy.data.meshes.new(key)
    mesh.from_pydata(vs,[],fs)
    mesh.validate()
    mesh.update()
    obj=bpy.data.objects.new(key,mesh)
    bpy.context.collection.objects.link(obj)
    mat=bpy.data.materials.new(key)
    mat.diffuse_color=[(v/255)**2.2 for v in bytes.fromhex(key.split('_')[-1])]+[1]
    mat.roughness=.85
    mesh.materials.append(mat)
print('Campus',len(buildings),'buildings',len(sports),'sports',len(batches),'batches')
assert len(buildings)>65 and len(sports)>10
import os
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('campus23.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath('campus23.glb'),export_format='GLB',export_yup=True)
