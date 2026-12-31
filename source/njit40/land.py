"""Vector landscape. Split existing survey triangles at material boundaries and paint edges."""
from pathlib import Path
import numpy as np,shapely as sh,sys,math
from shapely import Point,LineString,box,union_all
R=Path(__file__).resolve().parents[2];D=R/'build40'
sys.path[:0]=[str(R/'source/njit34'),str(R/'source/njit38')]
import course
from grade38 import sample
routes=course.roads33()
import world as w
src=np.load(D/'blender39.npz')
grid=np.load(D/'roads.npz')['grid']
def frame(g,width=.115):return g.boundary.buffer(width/2,quad_segs=2,join_style='mitre')
def rect(x,y,a,b):return box(x-.5*a,y-.5*b,x+.5*a,y+.5*b)
def stripe(x,y,r):
    return Point(x,y).buffer(r,quad_segs=18)
def filled(geo):
    return sh.set_precision(sh.union_all(geo),.002).simplify(.008)
clay=[];mint=[];blue=[];white=[];pitch=[];light=[]
for i,(kind,g) in w.sports.items():
    x,y=g.centroid.coords[0]
    if kind=='soccer':
        if i in w.fields:
            oval=w.fields[i]
            clay.append(oval);pitch.append(oval.buffer(-10))
            for j in range(9):white.append(frame(oval.buffer(-1.22*j),.098))
            for j in range(8):white.append(rect(x+41,y-40+j*2.6,9.65,.1))
        pitch.append(rect(x,y,68,105))
        light.extend(rect(x,y-47.25+10.5*j,68,10.5) for j in range(1,10,2))
        white.extend([frame(rect(x,y,68,105)),rect(x,y,68,.115),frame(stripe(x,y,9.15))])
        for s in (-1,1):white.extend([frame(rect(x,y+s*44.25,40.3,16.5)),frame(rect(x,y+s*49.75,18.3,5.5)),stripe(x,y+s*41.5,.28)])
    else:
        a,b,c,d=g.bounds
        if i==467733223:a=max(a,-380)
        if i==467546329:a+=3
        vol=kind=='volleyball';ten=kind=='tennis'
        nx=max(1,round((c-a)/(12 if vol else 16)));ny=max(1,round((d-b)/(21 if vol else 31)))
        mint.append(g)
        for j in range(nx):
            for k in range(ny):
                u,v=(c-a)/nx,(d-b)/ny
                x,y=a+u*(j+.5),b+v*(k+.5)
                W,H=min(11 if ten else 9 if vol else 15,u*.91),min(24 if ten else 18 if vol else 28,v*.92)
                if not g.covers(rect(x,y,W*.76,H*.76)):continue
                court=rect(x,y,W,H);white.extend([frame(court,.095),rect(x,y,W,.095)])
                if ten or vol:blue.append(court)
                if ten:white.extend([frame(rect(x,y,W*.75,H)),frame(rect(x,y,W*.75,H*.56)),rect(x,y,.08,H*.56)])
                elif vol:white.append(frame(rect(x,y,W,6)))
                else:
                    white.append(frame(stripe(x,y,1.8)))
                    for sign in [-1,1]:
                        key=rect(x,y+sign*(H/2-2.75),4.9,5.5)
                        clay.append(key);white.extend([frame(key),frame(stripe(x,y+sign*(H/2-5.5),1.8))])
# Water is a separate horizontal sheet. The narrowed neck extends under the actual bridge.
water=w.lake.union(box(-40.8,-55,20.1,-17.6)).buffer(2.15).buffer(-2.15).simplify(.045)
bank=water.buffer(1.18,quad_segs=5)
# Retain tiled aprons around buildings without enlarging the underlying footprints.
plazas=[w.piazza,box(-65,126,34,157),rect(-15.5,114,35,20),box(-28,245,-3,372),box(-47,391,17,498),box(65,102,120,141),box(153,531,209,555),box(95,674,133,719)]
for t,g in w.buildings.values():
    if 60<g.area<11000:plazas.append(g.buffer(2.35,join_style='mitre',mitre_limit=1.2))
paved=union_all(plazas).difference(water.buffer(1.4)).simplify(.08)
zones=[('Woodland',w.forest.simplify(.16)),('Quad',paved),('Sports_Green',filled(mint)),('Sports_Blue',filled(blue)),('Sports_Track',filled(clay)),('Sports_Pitch',filled(pitch)),('Sports_Bands',filled(light)),('Sports_Stripe',filled(white)),('Bank',bank),('Water_Surface',water)]
# Recover the V39 triangles by original lattice indices, including its rectangular cutouts.
i=np.arange(len(grid)).reshape(385,385)[:-1,:-1].ravel()
ix=(i[:,None,None]+np.array([[0,385,386],[0,386,1]])).reshape(-1,3)
ix=ix[grid[ix,2].max(1)>-4.99]
tri=grid[ix,:2];domain=sh.polygons(tri)
assert len(np.unique(np.sort(ix,axis=1),axis=0))==len(ix)
groups=['Terrain']+[k for k,g in zones]
split=sh.STRtree(domain)
edges=np.zeros(len(tri),bool)
for k,g in zones:
    edges[np.unique(split.query(sh.get_parts(g.boundary),predicate='intersects')[1])]=True
    sh.prepare(g)
def classify(xy):
    label=np.zeros(len(xy),int)
    for j,(k,g) in enumerate(zones,1):label[sh.contains_xy(g,*xy.T)]=j
    return label
# Cutting each border cell independently avoids adding any seams to uncut interiors.
print('source triangles',len(tri),'edges',edges.sum(),flush=True)
affected=domain[edges]
lines=[]
for _,g in zones:lines.extend(sh.get_parts(g.boundary))
border=sh.union_all([*sh.get_exterior_ring(affected),*lines],grid_size=.0005)
pieces=sh.get_parts(sh.polygonize(sh.get_parts(border)))
probe=sh.point_on_surface(pieces)
which=sh.STRtree(affected).query(probe,predicate='within')[0]
pieces=pieces[np.unique(which)]
labels=classify(sh.get_coordinates(sh.point_on_surface(pieces)))
out,t=sh.get_parts(sh.constrained_delaunay_triangles(pieces),return_index=True)
fine=sh.get_coordinates(out).reshape(-1,4,2)[:,:3]
pts=np.concatenate([tri[~edges],fine]);types=np.concatenate([classify(tri[~edges].mean(1)),labels[t]])
a,b,c=pts.transpose(1,0,2)
cross=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])
pts[cross<0]=pts[cross<0,::-1]
good=np.abs(cross)>1e-7
print('stitched area',np.abs(cross).sum()/2,'source',sh.area(domain).sum(),flush=True)
assert abs(np.abs(cross).sum()/2-sh.area(domain).sum())<3
data={}
for i,name in enumerate(groups):
    f=pts[(types==i)&good]
    xy,ind=np.unique(np.round(f.reshape(-1,2)*2000),axis=0,return_inverse=True)
    xy=xy/2000
    z=sample(grid,xy)
    if name=='Water_Surface':z[:]=-1.55
    # The landward rim matches original grade. The inner rim joins the water plane.
    if name=='Bank':
        dist=sh.distance(sh.points(xy),water)
        z=-1.55+np.clip(dist/1.179,0,1)*(np.maximum(z,-1.50)+1.55)
    if name=='Terrain':
        # Gentle, long scale variation is supplied with vertex colors, never with a land atlas.
        pass
    faces=ind.reshape(-1,3)
    xyz=np.column_stack([xy,z])
    a,b,c=xyz[faces].transpose(1,0,2)
    faces=faces[np.cross(b-a,c-a)[:,2]>1e-8]
    data[name]=xyz;data[name+'_ix']=faces
    print(name,len(xy),len(faces))
# Enforce one 3D elevation for every shared vertex on both edges of the shore.
height={}
for name in ['Bank','Water_Surface']:
    for x,y,z in data[name]:height[x,y]=z
for name in groups:
    for v in data[name]:v[2]=height.get((v[0],v[1]),v[2])
np.savez(D/'land.npz',**data)

