"""Perimeter geometry in local metres. Frontages follow the survey lines, gate detailing is interpreted."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter
from shapely import Point, LineString, Polygon, union_all
from shapely.ops import substring
from PIL import ImageDraw
import world as w,mesh
from mesh import bar,face
from cykit import Front,section,tube,pier
from precinct import tree,light,exclusions
from architecture import footprint,record,shadows
points={i:p for i,t,p in w.ways}
legs=[('Shanjian',points[92625463][3:23],14),
      ('Rihui',points[92189335],12),
      ('Lize',points[580287038][:23],14),
      ('Hongjing',points[423030543][22:40],9)]
ring=LineString([p for _,pts,width in legs for p in pts[:-1]]+[legs[0][1][0]])
assert all(p[-1]==legs[(j+1)%4][1][0] for j,(_,p,b) in enumerate(legs))
assert ring.is_ring
legs.extend([('HongjingIn',points[846823115][45:62],12),
             ('HongjingOut',points[329090105][2:20],12),
             ('ShanjianSouth',points[92625463][1:4],14),
             ('LizeSouth',points[580287038][22:25],14)])
roads=[(key,LineString(p),width) for key,p,width in legs]
asphalt=union_all([line.buffer(width/2,quad_segs=6) for key,line,width in roads])
# x/y at road intersection, facade rotation, clear half span, paired lanes
gates=[(271.93,-691.54,.47,17,True),(-456.92,-393.07,-.63,25,True),
       (-.36,870.93,2.69,10,False),(423.25,515.36,2.438,15,True),(648,-314.25,1.305,15,False)]
approach=[(LineString(points[i]),b) for i,b in [(467729318,5.5),(1001912114,9),(467840080,9),(551671147,6),
              (1001927654,6),(1001927655,6),(306209517,8)]]
portals=union_all([Point(x,y).buffer(d+8) for x,y,a,d,b in gates])
verges=union_all([asphalt.buffer(4.25),*[route.buffer(b/2+1.82) for route,b in approach]])
exclusions.extend([portals,asphalt.buffer(3.85),w.boundary.boundary.buffer(3.1)])
# Pull the railing back to the rear of both stone name walls, including at the sharp south corner.
def fit_fence():
    raw=w.boundary.exterior.difference(union_all([Point(x,y).buffer(r+14) for x,y,a,r,b in gates]))
    paths=[]
    ends=[]
    for piece in raw.geoms:
        pts=list(piece.coords)
        for i in (0,-1):
            p=pts[i]
            x,y,a,r,b=min(gates,key=lambda g:math.dist(p,g[:2]))
            if abs(math.dist(p,(x,y))-(r+14))>.3:continue
            f=Front(x,y,0,a)
            side=1 if (p[0]-x)*f.a+(p[1]-y)*f.b>0 else -1
            reach=r+(6.42 if side>0 else 12.34)
            q=f.pt(side*reach,1.49,0)[:2]
            v=(p[0]-x)*f.b-(p[1]-y)*f.a
            link=[q,f.pt(side*(reach+.59),1.49,0)[:2]]
            if v>4:link.append(f.pt(side*(reach+1.02),min(v,5.43),0)[:2])
            pts=link+pts if i==0 else pts+link[::-1]
            ends.append((x,side))
        paths.append(LineString(pts))
    assert len(set(ends))==10
    from shapely import MultiLineString
    return MultiLineString(paths)
fence=fit_fence()
mesh.palette.update(granite='a79b89',fence='41575b',lacquer='a33425',pearl='e2ded5',canopy='d3d9d9',
                    blueglass='466572',mortar='827969',gatewood='834730')

corridors=union_all([LineString([(x,y),(x+math.sin(a)*56,y-math.cos(a)*56)]).buffer(13)
                        for x,y,a,r,b in gates])
exclusions.append(corridors)

def grade():
    H=w.H
    support=verges.buffer(4)
    d=w.distance(support)
    H+=(np.maximum(-1.45,gaussian_filter(w.raw,2))-H)*(1-w.smooth(d/33))*w.smooth((w.rim-2)/28)
    H+=(gaussian_filter(H,.84)-H)*(1-w.smooth(d/17))
    for x,y,a,r,b in gates:
        H+=(w.ground(x,y)-H)*(1-w.smooth((np.hypot(w.X-x,w.Y-y)-r-3)/20))

def at(route,s,t=0):
    p=route.interpolate(max(0,s-.1))
    q=route.interpolate(min(route.length,s+.1))
    a=math.atan2(q.y-p.y,q.x-p.x)
    p=route.interpolate(s)
    return p.x-t*math.sin(a),p.y+t*math.cos(a),a

def ribbon(p,q,z1,z2,width,h,m,cap=False):
    # Low plinth follows the ground breakpoints, without a floating base on hills.
    a=math.atan2(q[1]-p[1],q[0]-p[0])
    u,v=width*.5*math.sin(a),-width*.5*math.cos(a)
    def ends(x,y,z):
        return [(x+u,y+v,z),(x-u,y-v,z),(x-u,y-v,z+h),(x+u,y+v,z+h)]
    l,r=ends(*p,z1),ends(*q,z2)
    for k in [1,2,3]:
        face(m,[l[k-1],l[k],r[k],r[k-1]])
    if cap:face(m,l);face(m,r[::-1])

def enclosure():
    for line in fence.geoms:
        if line.length<.1:continue
        pts=list(line.segmentize(5.35).coords)
        for j,(p,q) in enumerate(zip(pts,pts[1:])):
            z,t=w.ground(*p),w.ground(*q)
            length=math.dist(p,q)
            if length<.08:continue
            u,v=(q[0]-p[0])/length,(q[1]-p[1])/length
            ribbon(p,q,z-.29,t-.29,.37,.79,'granite')
            ribbon(p,q,z+.49,t+.49,.46,.085,'bone')
            for dh in (.7,1.86):
                face('fence',[(*p,z+dh),(*q,t+dh),(*q,t+dh+.09),(*p,z+dh+.09)])
            n=max(1,round(length/.29))
            for k in range(1,n):
                a,b=p[0]+u*length*k/n,p[1]+v*length*k/n
                h=z+(t-z)*k/n
                face('fence',[(a-u*.032,b-v*.032,h+.567),(a+u*.032,b+v*.032,h+.567),
                              (a+u*.032,b+v*.032,h+2.02),(a-u*.032,b-v*.032,h+2.02)])
            for loc,base in [(p,z)]+([(q,t)] if j==len(pts)-2 else []):
                bar(*loc,base-.21,.49,.53,2.46,'pearl',u,v,False)
                bar(*loc,base+2.25,.59,.63,.123,'mortar',u,v,False)
    for key,route,width in roads[:4]:
        for s in np.arange(16,route.length-8,39):
            x,y,a=at(route,s,width*.5+1.18)
            if corridors.contains(Point(x,y)) or portals.distance(Point(x,y))<7 or asphalt.distance(Point(x,y))<.2:continue
            light(x,y,a-math.pi/2,False,8.7)
        for s in np.arange(7,route.length-7,15):
            x,y,a=at(route,s,width*.5+4.06)
            if corridors.contains(Point(x,y)) or portals.distance(Point(x,y))<8 or asphalt.distance(Point(x,y))<2:continue
            tree(x,y,2.55,False)
    # Kerb sections stop at every actual entrance or merge into the side road.
    cuts=union_all([route.buffer(b/2+1.75) for route,b in approach])
    for contour in [asphalt.buffer(.32).boundary]:
        for piece in getattr(contour.difference(cuts),'geoms',[contour.difference(cuts)]):
            if piece.length<3:continue
            coords=list(piece.simplify(.48).segmentize(10).coords)
            for p,q in zip(coords,coords[1:]):
                ribbon(p,q,w.ground(*p)-.06,w.ground(*q)-.06,.34,.206,'concrete')

def gate(n,x,y,a,r,paired):
    z=w.ground(x,y)
    f=Front(x,y,z,a)
    wide=n in (1,2,4)
    # Two independent entrance pavilions with deeply overhanging horizontal fascias.
    for side in (-1,1):
        center=side*(r-3.14)
        width=5.5 if wide else 4
        if n==2:width=8.8;center=side*18.1
        f.beam(center,-.49,-.26,width+.53,6.95,.6,'mortar')
        f.beam(center,-.48,.34,width,6.62,.52,'pearl')
        f.beam(center,-.48,.86,width-.24,6.22,2.21,'blueglass')
        for s in (-1,1):
            f.beam(center+s*(width/2-.08),-.48,.8,.27,6.41,2.56,'pearl')
            for k in (-2.6,-1.25,0,1.28,2.58):
                f.beam(center+s*(width/2-.06),k-.48,.83,.34,.074,2.3,'steel')
        for k in range(1,6):
            f.beam(center+width*(k/6-.5),2.68,.83,.079,.145,2.27,'zinc')
        f.beam(center,-.48,3.07,width+.21,6.86,.44,'chalk')
        f.beam(center,-.35,3.51,width+2.2,8.36,.24,'steel')
        f.beam(center,-.3,3.75,width+3.06,8.94,.52,'canopy')
        f.beam(center,-.3,4.27,width+3.23,9.08,.086,'snow')
        f.sign(center,4.23,3.775,2.95,.44,'南京工程学院  '+str(n)+'号门','3b5367')
        if wide:
            for k in range(-4,5):
                f.beam(center+k*.53,-.42,4.356,.145,5.2,.24,'trim')
        foot=Polygon([f.pt(center+u*width,-.48+v*6.52,0)[:2] for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
        footprint(foot,4.32)
        for v in (-3.74,3.17):
            pier(*f.pt(center-side*(width/2+.74),v,0),z+3.51,.184)
        # Recessed granite name walls: gold lettering to the left, gate index to the right.
        length=13.4 if side<0 else 7.5
        mid=side*(r+length/2-.85)
        f.beam(mid,1.6,-.43,length+.42,1.36,.84,'mortar')
        f.beam(mid,1.6,.41,length,1.02,2.21,'granite')
        f.beam(mid,1.6,2.62,length+.17,1.23,.16,'pearl')
        f.beam(mid,2.131,.71,length-.29,.087,1.67,'gatewood' if n in (1,2) else 'dusk')
        if side<0:f.letters(mid,2.215,1.56,10.5,1.19,'南京工程学院','brass')
        else:f.sign(mid,2.21,1.1,5.85,.87,'第'+'一二三四五'[n-1]+'号门','394754')
        f.beam(mid,3.23,-.22,length,1.29,.56,'stone')
        f.beam(mid,3.23,.34,length-.21,1.14,.48,'hedge')
    for s in (-1,1):
        for u in (r+1.6,r+5.6):
            h=f.pt(s*u,4.31,0)
            tube((*h[:2],z-.13),(*h[:2],z+.76),.123,'steel',7)
            tube((*h[:2],z+.76),(*h[:2],z+.83),.123,'brass',7)
        for k in range(4):
            f.beam(s*(r-5.85),-2.56+k*1.43,.02,.36,.42,.94,'steel')
            f.beam(s*(r-5.85),-2.56+k*1.43,.97,.37,.43,.131,'zinc')
    if paired:
        f.beam(0,0,-.16,2.03,6,.4,'step')
        f.beam(0,-.54,.24,1.79,2.76,1.05,'trim')
        f.beam(0,-.54,1.29,1.7,2.63,1.48,'blueglass')
        f.beam(0,-.54,2.77,2.41,3.58,.4,'snow')
        for k in [-.77,0,.77]:f.beam(k,.79,1.29,.065,.18,1.48,'steel')
    if n in [1,2]:
        for s in [-1,1]:
            u=s*(r-9.76)
            f.beam(u,-.28,4.37,11 if n==2 else 8.4,5.3,.32,'pearl')
            for k in range(-4,5):f.beam(u+k*.83,-.28,4.69,.14,5.2,.24,'shade')
            for v in [-2.13,1.43]:pier(*f.pt(s*(r-7.6),v,0),z+4.37,.26)
    record('Gate '+str(n),1,4.93 if n<=2 else 4.6)

def build():
    with section('Boundary'):enclosure()
    for i,g in enumerate(gates,1):
        with section('Gate'+str(i)):gate(i,*g)
    return {1001912167,1001912169,1001912171,1001927656}

def pave(pic,shade):
    from landscape import fill,line
    fill(pic,verges.buffer(4.2),'#819657')
    fill(pic,verges,'#c0baad')
    draw=ImageDraw.Draw(pic)
    for route,b in approach:line(draw,route.coords,'#676b6e',b)
    for i,(x,y,a,r,paired) in enumerate(gates):
        f=Front(x,y,0,a)
        fill(pic,Polygon([f.pt(u,v,0)[:2] for u,v in [(-r,-4),(-r*.44,-17),(r*.44,-17),(r,-4),(r,5),(-r,5)]]),'#b0ada6')
        line(draw,[f.pt(0,v,0)[:2] for v in [-13,6]],'#676a6b',min(22,r*1.12))
    for k in [0,1,4]:
        x,y,a,r,b=gates[k]
        f=Front(x,y,0,a)
        g=LineString([f.pt(0,s,0)[:2] for s in [-5,15 if k!=1 else 38]])
        fill(pic,g.buffer(9 if k==1 else 6.6),'#686c6f')
    for x,y,a,r,paired in gates:
        f=Front(x,y,0,a)
        for s in (-1,1):
            line(draw,[f.pt(s*(1.51 if paired else .38),v,0)[:2] for v in (-10,-3)],'#ffdf88',.2)
        for u in np.arange(-r*.5,r*.5,.93):
            line(draw,[f.pt(u,v,0)[:2] for v in (-8.9,-6)],'#f6f2db',.48)
    fill(pic,asphalt,'#535b60')
    for key,road,width in roads:
        for off in [-width/2+.67,width/2-.67,0]:
            q=road.offset_curve(off)
            if q.geom_type=='LineString':line(draw,q.coords,'#d8bd78' if not off else '#d8d6c9',.23)
        if width>=12:
            for s in np.arange(4,road.length-6,8.25):
                for t in (-width*.235,width*.235):
                    line(draw,[at(road,s+j,t)[:2] for j in [0,3.64]],'#d1d1c7',.24)
    for x,y,a,r,paired in gates:
        _,q,b=min(roads[:4],key=lambda k:k[1].distance(Point(x,y)))
        s=q.project(Point(x,y))
        for sign in [-1,1]:
            for t in np.arange(-b/2+.75,b/2-.4,1.05):
                line(draw,[at(q,s+sign*(r*.62+i),t)[:2] for i in (0,3.75)],'#f5f0d8',.54)
    for route,b in approach:
        c=route.intersection(asphalt.buffer(1.2))
        if c.geom_type=='LineString' and not c.is_empty:line(draw,c.coords,'#535b60',b)

