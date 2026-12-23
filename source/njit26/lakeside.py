"""Yingtian Road in metres, station zero at the north end of way 306209516."""
import math,random
import numpy as np
from PIL import ImageDraw
from shapely import Point,LineString,Polygon,union_all
from shapely.ops import substring
import world as w
from mesh import bar,block
from cykit import section,tube
from precinct import tree,light,exclusions,crown
from perimeter import at,ribbon

# Use the *same* centre line up to and across the 20 m joint on the south shore.
ways={i:p for i,t,p in w.ways if 'highway' in t}
extension=LineString(ways[1001912114])
road=LineString(ways[306209516]+ways[1001912113][1:]+list(substring(extension,0,62).coords)[1:])
def station(s,t=0):return at(road,s,t)[:2]
def point(c,r,a):return c[0]+r*math.cos(a),c[1]+r*math.sin(a)
def arc(c,r,lo,hi,n=80):return [point(c,r,lo+(hi-lo)*j/n) for j in range(n+1)]
def strip(stations):
    return Polygon([station(i,-l) for i,l,r in stations]+[station(i,r) for i,l,r in reversed(stations)]).buffer(0)

# Register to the centre of the original west path and the east planted lobe.
# The east side extends to the old spiral, but stays attached to the causeway.
west=station(345,-44.5)
east=station(290,34)
fans=[(west,57.5),(east,41.7)]
neck=strip([(0,11,12),(83,25,27),(109,26,18),(125,24,15),(158,22,13),(204,20,12),(258,23,13),
            (281,24,14),(314,17,14),(369,15,12),(410,16,11),(447,14,11),(466,15,11),(481,20,11),(492,27,11),(502,35,10)])
banks=union_all([Point(*c).buffer(r,quad_segs=36) for c,r in fans]+[neck]).buffer(16).buffer(-16)
# Vary the reach of the cut to stay inside the lake and avoid the north shore and heron island.
cut=strip([(84,14,30),(103,22,35),(114,39,41),(125,41,42),(151,42,60),(193,55,75),(255,60,89),(287,110,93),
           (337,126,86),(385,117,57),(420,79,46),(447,66,39),(470,54,27),(493,43,17),(498,38,15)])
old_paths={468260966,468260967,1005835560,1005835567,1005835568,*range(468260962,468260966),
           *range(1005835569,1005835580)}
def grade():
    w.lake=w.lake.union(cut).difference(banks).difference(w.island)
    # Remove both the route ink and the buffer under it, not just the pier mesh.
    bad={LineString(ways[i]).wkb for i in old_paths}
    removed=0
    for width,paths in w.roads.items():
        if width>=5:continue
        removed+=sum(line.wkb in bad for line in paths)
        paths[:]=[line for line in paths if line.wkb not in bad]
    assert removed==len(old_paths)
    # Return the transition to a natural bank, raising the fan interiors clear of the lake.
    zone=union_all([cut,Point(*east).buffer(52),Point(*west).buffer(65)])
    surface=-1.55+1.64*w.smooth(w.distance(w.lake)/9.5)
    w.H+=(surface-w.H)*(1-w.smooth(w.distance(zone)/14))
    lane=substring(road,5,491)
    w.H+=(.115-w.H)*(1-w.smooth(w.distance(lane.buffer(6.8))/6.45))
    exclusions.extend([road.buffer(11.3),banks.buffer(1.2)])
    for s,t in [(178,-34),(182,29),(228,49),(380,36)]:
        assert w.lake.contains(Point(*station(s,t))), (s,t)
    for c,r in fans:
        assert not w.lake.intersects(Point(*c).buffer(r-1))
    assert Point(*west).distance(Point(-10,-450))<1
    assert Point(*east).distance(Point(55,-358))<24
    assert all(not w.lake.contains(Point(*station(s))) for s in range(0,513,2))

def terrace():
    # Open the rings toward the avenue. Radial joints separate the wide stone treads.
    for j in range(7):
        r=49.0-1.22*j
        q=Polygon(arc(west,r,1.205,5.98)+arc(west,r-1.22,1.205,5.98)[::-1])
        block(q,-.85,.164+.123*j,'shade','step' if j%2 else 'limestone')
    for j in range(2):
        r=37.7-4.76*j
        q=Polygon(arc(west,r,1.36,5.86)+arc(west,r-2.25,1.36,5.86)[::-1])
        block(q,-.48,1.22+j*.27,'stone','hedge')
        for a in np.linspace(1.39,5.83,82):
            x,y=point(west,r-1.12,a)
            crown(x,y,1.52+j*.34,1.44,.66,'sprouts' if j else 'hedge',6)
    for j in range(3):
        q=Polygon(arc(west,28.8-j,1.31,5.87)+arc(west,27.8-j,1.31,5.87)[::-1])
        block(q,-.34,.43-j*.108,'stone','limestone')
    for k,a in enumerate(np.linspace(1.35,5.84,11)):
        x,y=point(west,44.89,a)
        tube((x,y,-.14),(x,y,.88),1.48,'stone',14)
        tube((x,y,.88),(x,y,1.03),1.29,'hedge',14)
        tree(x,y,2.45,k%2==0,False,True)
    for a in np.linspace(1.58,5.6,10):
        for j in range(7):
            r=49.0-1.22*j
            z=.17+.123*j
            ribbon(point(west,r,a),point(west,r-1.22,a),z,z,.13,.026,'shade')

def build():
    rnd=random.Random(48)
    with section('WestGarden'):
        terrace()
        for a in np.linspace(0,math.tau,47,endpoint=False):
            x,y=point(west,rnd.uniform(51.4,54),a)
            if road.distance(Point(x,y))>11:tree(x,y,rnd.uniform(2.8,4.12),True,False,True)
        for a in np.linspace(1.1,6.15,17):
            x,y=point(west,rnd.uniform(15,21),a)
            tree(x,y,rnd.uniform(2.8,4.7),True,False,True)
    with section('EastGarden'):
        # More densely wooded than the west amphitheatre. The two paths stay on land.
        for r,count in ((37.1,32),(31,21),(18.4,14),(5,5)):
            for a in np.linspace(0,math.tau,count,endpoint=False):
                x,y=point(east,r+rnd.uniform(-1.8,1.8),a)
                if road.distance(Point(x,y))>10.3:tree(x,y,rnd.uniform(2.64,4.05),True,False,True)
        for a in np.linspace(-1.6,2.01,18):
            x,y=point(east,22.6,a)
            crown(x,y,.71,1.52,.79,'hedge',6)
    with section('Yingtian'):
        for i,s in enumerate(range(11,492,9)):
            for sign in [-1,1]:
                x,y=station(s,sign*7.98)
                if any(abs(s-l)<4.5 for l in (87,264,310,381)):continue
                tree(x,y,rnd.uniform(2.57,3.65),i%3!=0,True,True)
                a=at(road,s)[2]
                if i%3==0:light(*station(s+3.8,sign*6.26),a-sign*math.pi*.5,True,6)
                if i%7==0:
                    x,y=station(s+4,sign*6.93)
                    z=w.ground(x,y)
                    bar(x,y,z+.38,2.36,.57,.119,'timber',math.cos(a),math.sin(a))
                    for t in [-.82,.82]:
                        bar(x+math.cos(a)*t,y+math.sin(a)*t,z-.16,.21,.5,.54,'shade',math.cos(a),math.sin(a))
        for t in [-4.35,4.35]:
            for s in range(2,494,3):
                if t<0 and 76<s<93:continue
                p,q=station(s,t),station(s+3,t)
                ribbon(p,q,w.ground(*p)-.088,w.ground(*q)-.088,.26,.181,'ivory')
        for i in range(410,488,6):
            x,y=station(i,-11.73+rnd.uniform(-.88,.44))
            if w.lake.distance(Point(x,y))>1.3:tree(x,y,rnd.uniform(2.36,3.72),True,False,False)
        for i in range(125,265,7):
            x,y=station(i,-16.1+rnd.uniform(-1.4,1.4))
            if w.lake.distance(Point(x,y))>2:tree(x,y,rnd.uniform(2.28,3.42),False,False,True)
def pave(pic,shade):
    from landscape import fill,line
    draw=ImageDraw.Draw(pic)
    for c,r in fans:fill(pic,Point(*c).buffer(r-1.8),'#8da957' if c==west else '#759351')
    for r,col,b in [(49.6,'#bcac96',3.7),(35,'#d4c0a1',10.2),(25.8,'#bca994',3.9)]:
        line(draw,arc(west,r,1.19,6.02),col,b)
    for r in [11.6,25.2]:line(draw,arc(east,r,0,math.tau),'#ae9679',2.4)
    for c,r,angles in [(west,48,[1.21,5.98]),(east,25.2,[2.37,4.72])]:
        for a in angles:
            p=point(c,r,a)
            line(draw,[point(c,25 if c==west else 11.6,a),p,station(road.project(Point(*p)))],'#d0bba1',3.13)
    line(draw,[station(s,-12.3+1.27*math.sin(s/9)) for s in range(146,308)],'#bb9f77',1.92)
    for s in (153,194,235,276):line(draw,[station(s,-13),station(s,-5.5)],'#c8c3aa',2.4)
    # Taper continuously back to the standard cross-section beyond the south bend.
    def span(a):return 1-.34*max(0,(a-478)/(road.length-478))
    ss=list(range(0,516,2))+[road.length]
    def band(a,b):
        return Polygon([station(s,a*span(s)) for s in ss]+[station(s,b*span(s)) for s in reversed(ss)]).buffer(0)
    fill(pic,band(-6.92,6.92),'#d2c6b1')
    fill(pic,band(-4.28,4.28),'#64696d')
    for t in [-3.84,3.84]:line(draw,[station(s,t*span(s)) for s in ss],'#dfdbc5',.24)
    for s in range(2,int(road.length)-4,8):
        line(draw,[station(s,0),station(s+3.67,0)],'#f0e7cd',.26)
    line(draw,[station(85,-10),station(85,-1.3)],'#60676a',5.55)

