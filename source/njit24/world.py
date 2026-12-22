"""Plan and surface in WGS84 local metres. Coordinates shared with campus23.json."""
import json, math
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, distance_transform_edt, gaussian_filter
from shapely import Point, LineString, Polygon, box, union_all
from mesh import parts, meshes

ROOT = Path(__file__).resolve().parents[2]
ways=json.loads((ROOT/'assets/campus23.json').read_text(encoding='utf8'))['ways']
polys={i:Polygon(p).buffer(0) for i,t,p in ways if len(p)>=4 and p[0]==p[-1]}
boundary=polys[467542562]
island=polys[467729317]
# V23 east shore tuned to the narrow causeway, north plaza and island.
east=Polygon([((x-437)*2.84,(432-y)*2.83) for x,y in [
    (407,477),(418,450),(429,445),(445,445),(457,451),(475,451),(508,439),
    (532,437),(549,443),(573,466),(597,505),(595,528),(583,546),(565,556),
    (554,584),(527,586),(518,602),(544,619),(549,648),(541,658),(481,637),
    (466,619),(453,584),(434,535)]]).buffer(12).buffer(-12)
water=[east]
woods=[]
buildings={}
roads=defaultdict(list)
sports={}
for i,t,p in ways:
    if 'highway' in t and len(p)>1:
        kind=t['highway']
        if kind not in ('motorway','motorway_link','services'):
            width={'footway':2.55,'pedestrian':4,'steps':2.8,'service':5.5,
                   'primary':11,'tertiary':10}.get(kind,8)
            line=LineString(p).intersection(boundary.buffer(14))
            if not line.is_empty and line.length>0:
                roads[width].append(line)
    g=polys.get(i)
    if g is None or g.is_empty or not boundary.covers(g.representative_point()):
        continue
    if t.get('natural')=='water':
        water.append(g)
    elif t.get('natural') in ('wood','scrub'):
        woods.append(g)
    elif 'building' in t:
        buildings[i]=[t,g]
    elif 'sport' in t:
        sports[i]=(t['sport'],g)
lake=union_all(water).difference(island)
forest=union_all(woods+[island])
fields={i:LineString([(g.centroid.x,g.centroid.y-42),(g.centroid.x,g.centroid.y+42)]).buffer(46)
        for i,(kind,g) in sports.items() if i in (467545620,587857401)}
paths={w:union_all(lines).buffer(w/2,quad_segs=3) for w,lines in roads.items()}
street=union_all(list(paths.values()))
# Keep Yinghui Road and the promenade on a graded bank, including the link
# across Xuehai Bay. The ornamental circular pier remains above open water.
shore_road=union_all([paths[8],paths[5.5]]).buffer(3)
lake=lake.difference(shore_road)
causeway=LineString(next(p for i,t,p in ways if i==306209516))
lake=lake.difference(causeway.buffer(8))
piazza=union_all([box(-30,199,-2,379),box(-73,129,41,172),
                   Point(-15.5,121).buffer(24.5),box(-38,115,8,154),
                   box(-107,242,75,253),box(104,413,172,494)])
# Single height field, with level playing fields and shorelines. V22.16 uses
# the V15 grid as offsets on top of the pre-existing coarse base model.
N=384
WEST,NORTH,SPAN=-1030.,1100.,2048.
step=SPAN/N
Y,X=np.mgrid[0:N+1,0:N+1]
X=WEST+X*step
Y=NORTH-Y*step
grid=json.loads((ROOT/'assets/track-v15/terrain-v15.json').read_text())
samples=np.array(grid['offsets']).reshape(grid['height'],grid['width'])
# Approximate old-model registration from library, teaching court and stadium.
def old_height(x,y):
    u=(.961*x+.042*y+11-grid['origin'][0])/grid['step']
    v=(.043*x-.935*y+251-grid['origin'][1])/grid['step']
    return map_coordinates(samples,[v,u],order=1,mode='constant')

def pixel(x,y,scale):
    return round((x-WEST)*scale),round((NORTH-y)*scale)

def paint(draw,geometry,color,scale,background=0):
    for part in parts(geometry):
        for k,ring in enumerate([part.exterior,*part.interiors]):
            draw.polygon([pixel(x,y,scale) for x,y in ring.coords],fill=background if k else color)

def mask(shape):
    img=Image.new('L',(N+1,N+1))
    paint(ImageDraw.Draw(img),shape,1,1/step)
    return np.asarray(img)>0

def smooth(x):
    f=np.clip(x,0,1)
    return f*f*(3-2*f)

H=old_height(X,Y)
raw=H.copy()
land=mask(boundary)
def distance(g):
    return distance_transform_edt(~mask(g))*step

# Preserve the annotated climbs. Fine undulations belong on the grass only.
exclusion=union_all([street.buffer(4),piazza,lake,*[g for t,g in buildings.values()],
                     *[g for kind,g in sports.values()],*fields.values()])
H+=smooth(distance(exclusion)/25)*(.33*np.sin(X/17+Y/31)+.21*np.cos(Y/15-X/29)+.13*np.sin(Y/7+X/19))
H+=2.5*smooth(distance(island.boundary.buffer(2))/37)*mask(island)
for g in [*fields.values(),piazza,*[shape for kind,shape in sports.values() if shape.area>1400]]:
    pad=mask(g)
    if pad.any():
        H+=(np.median(H[pad])-H)*(1-smooth(distance_transform_edt(~pad)*step/18))
# Keep the main water physically level and leave a graded, gently raised bank.
for basin in parts(lake):
    pad=mask(basin)
    if not pad.any():
        continue
    water_level=-1.55 if basin.area>5500 else min(-.25,np.median(raw[pad])-1)
    away=distance_transform_edt(~pad)*step
    coast=water_level+1.05*smooth((away-3)/9)
    H+=(coast-H)*(1-smooth((away-9)/36))
cause=distance(causeway.buffer(3.8))
H+=(np.maximum(.04,H)-H)*(1-smooth((cause-1.2)/8))
# Individual building platforms taper back into the sampled height in 12 m.
# The surface remains one continuous mesh. No skirt or second floor at Y=0.
for i,(t,g) in buildings.items():
    if g.area<180:continue
    x,y,u,v=g.bounds
    j=max(0,int((x-17-WEST)/step))
    k=max(0,int((NORTH-v-17)/step))
    sub=np.s_[k:int((NORTH-y+17)/step)+1,j:int((u+17-WEST)/step)+1]
    from shapely import contains_xy
    pad=contains_xy(g.buffer(1),X[sub],Y[sub])
    if pad.any():
        H[sub]+=(np.median(H[sub][pad])-H[sub])*(1-smooth(distance_transform_edt(~pad)*step/14))
# Keep the cutout distinct from the neutral presentation ground.
motor=mask(union_all([g for w,g in paths.items() if w>=5.5]))
# Soften transitions into service roads while keeping the old rises.
roadweight=1-smooth(distance_transform_edt(~motor)*step/13)
H+=(gaussian_filter(H,1.36)-H)*roadweight
rim=distance_transform_edt(~land)*step
H+=( -5.0-H)*smooth((rim-27)/42)
H=gaussian_filter(H,.54)
H[np.abs(H+5)<.0001]=-5
H[np.logical_and(mask(lake),H<-1.15)]=-1.55
H=np.round(H,3)

def ground(x,y):
    # Exactly the same NW-SE diagonal used in the exported mesh.
    u=(x-WEST)/step
    v=(NORTH-y)/step
    if not(0<=u<N and 0<=v<N):return -5
    a,b=int(u),int(v)
    u-=a
    v-=b
    return float(H[b,a]*(1-max(u,v))+H[b+1,a+1]*min(u,v)
                 +H[b,a+1]*max(0,u-v)+H[b+1,a]*max(0,v-u))

def surface():
    dy,dx=np.gradient(H,step)
    vec=np.stack([-dx,dy,np.ones_like(H)],axis=-1).reshape(-1,3)
    vec/=np.linalg.norm(vec,axis=1)[:,None]
    positions=np.stack([X,Y,H],axis=2).reshape(-1,3)
    uv=np.stack([(X-WEST)/SPAN,(NORTH-Y)/SPAN],axis=2).reshape(-1,2)
    p=np.arange(H.size).reshape(H.shape)[:-1,:-1].ravel()
    faces=np.stack([p,p+N+1,p+N+2,p,p+N+2,p+1],axis=1).reshape(-1,3)
    # Do not render a second square platform extending beyond the campus.
    faces=faces[np.any(positions[faces,2]>-4.99,axis=1)]
    meshes.append(('Terrain',positions.astype('f'),uv.astype('f'),faces,vec.astype('f')))
