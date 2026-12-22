"""Causeway: the two fan-shaped gardens, cut stone benches and avenue trees."""
import math,random
import numpy as np
from PIL import ImageDraw
from shapely import Point,LineString,Polygon,union_all,box
import world as w,mesh
from mesh import face,bar,block
from cykit import section,tube
from precinct import tree,light,exclusions,crown
from perimeter import at
road=w.causeway
west=at(road,178,-34)[:2]
east=at(road,182,29)[:2]
fans=[(west,45.7),(east,36.9)]
banks=union_all([Point(*c).buffer(r,quad_segs=32) for c,r in fans]+[road.buffer(10.1)])
def station(s,t):return at(road,s,t)[:2]
def point(c,r,a):return c[0]+r*math.cos(a),c[1]+r*math.sin(a)
def arc(c,r,lo,hi,n=80):return [point(c,r,lo+(hi-lo)*j/n) for j in range(n+1)]
def grade():
    # Re-cut the older blockout shoreline only in the area covered by the aerial view.
    swath=LineString([station(i,0) for i in range(109,249,5)]).buffer(48)
    w.lake=w.lake.union(swath).difference(banks)
    d=w.distance(banks)
    near=w.distance(swath)
    pad=w.mask(w.lake)
    surface=np.where(pad,-1.55,-.99+1.065*w.smooth(w.distance(w.lake)/8.1))
    w.H+=(surface-w.H)*(1-w.smooth(near/15))
    w.H+=(-.12-w.H)*(1-w.smooth((d-1.5)/4.4))*w.smooth((w.distance(road.buffer(5.7)))/6.4)
    w.H+=(.115-w.H)*(1-w.smooth(w.distance(road.buffer(6.6))/5.85))
    exclusions.extend([road.buffer(11.2),banks.buffer(2)])
def build():
    rnd=random.Random(48)
    with section('Yingtian'):
        # Concentric steps and two curved raised hedges cover only the outer part of the fan.
        for j in range(7):
            r=39.6-1.07*j
            lo,hi=1.22,6.009
            q=Polygon(arc(west,r,lo,hi)+arc(west,r-1.08,lo,hi)[::-1])
            block(q,-.99,.161+.132*j,'shade','step' if j%2 else 'limestone')
        for j in range(2):
            r=31.45-4.17*j
            q=Polygon(arc(west,r,1.36,5.96)+arc(west,r-1.96,1.36,5.96)[::-1])
            block(q,-1.24,1.31+j*.38,'stone','hedge')
            for a in np.linspace(1.4,5.88,72):
                x,y=point(west,r-.98,a)
                crown(x,y,1.61+j*.41,1.34,.57,'sprouts' if j else 'hedge',6)
        for j in range(3):
            q=Polygon(arc(west,23.45-j,1.26,5.944)+arc(west,22.39-j,1.26,5.944)[::-1])
            block(q,-.63,.36-j*.09,'stone','limestone')
        for k,a in enumerate(np.linspace(1.366,5.84,10)):
            x,y=point(west,35.93,a)
            tube((x,y,-.33),(x,y,1.02),1.32,'stone',14)
            tube((x,y,1.02),(x,y,1.17),1.12,'hedge',14)
            tree(x,y,2.39,k%2==0,False,True)
        for c,r in fans:
            for ring,count in ((r-2.76,37),(r*.381,12)):
                for a in np.linspace(0,6.22,count):
                    x,y=point(c,ring+rnd.uniform(-1.63,1.63),a)
                    if road.distance(Point(x,y))<10:continue
                    tree(x,y,rnd.uniform(2.23,4.13),True,False,True)
        for i,s in enumerate(range(11,int(road.length)-3,9)):
            for sign in [-1,1]:
                x,y=station(s,sign*7.55)
                tree(x,y,rnd.uniform(2.55,3.79),i%3!=0,True,True)
                if i%3==0:
                    a=at(road,s)[2]
                    light(*station(s+3.8,sign*5.9),a-sign*math.pi*.5,True,6)
                if i%7==0:
                    a=at(road,s)[2]
                    x,y=station(s+4,sign*6.91)
                    z=w.ground(x,y)
                    bar(x,y,z+.38,2.36,.57,.119,'timber',math.cos(a),math.sin(a))
                    for t in [-.82,.82]:
                        bar(x+math.cos(a)*t,y+math.sin(a)*t,z-.16,.21,.5,.54,'shade',math.cos(a),math.sin(a))
        # Flush stone edging and gaps for the transverse garden paths.
        from perimeter import ribbon
        for t in [-4.35,4.35]:
            for s in range(3,int(road.length)-6,5):
                p,q=station(s,t),station(s+5,t)
                ribbon(p,q,w.ground(*p)-.052,w.ground(*q)-.052,.27,.159,'ivory')

def pave(pic,shade):
    from landscape import fill,line
    draw=ImageDraw.Draw(pic)
    # Keep the deep-water gradient continuous across the restored banks.
    for c,r in fans:
        fill(pic,Point(*c).buffer(r-.5),'#8caa54')
    for r,col,b in [(41,'#bcac96',2.83),(29.4,'#d4c0a1',7.17),(20,'#ae9b82',2.37)]:
        line(draw,arc(west,r,1.21,6.02),col,b)
    for r in [10,21.2]:
        line(draw,arc(east,r,0,math.tau),'#af967b',2)
    line(draw,arc(east,29.9,-.81,1.68),'#d7bea0',1.74)
    for a in [1.17,5.99]:
        p=point(west,37.2,a)
        line(draw,[p,road.interpolate(road.project(Point(*p))).coords[0]],'#d0bba1',3.09)
    for t in [-5.48,5.48]:
        line(draw,road.offset_curve(t).coords,'#cfc3b0',2.61)
    line(draw,road.coords,'#64696d',8.49)
    for t in [-3.82,3.82]:line(draw,road.offset_curve(t).coords,'#dfdbc5',.21)
    for s in range(2,int(road.length)-4,8):
        line(draw,[station(s,0),station(s+3.67,0)],'#f0e7cd',.23)

