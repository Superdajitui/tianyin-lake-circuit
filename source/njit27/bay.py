"""Xuehai Bay, south elevation, looking north across water. Local datum at the centre of the landing."""
import math,random
from shapely import Polygon,box,Point,LineString
from PIL import ImageDraw
import world as w,architecture as a,mesh
from mesh import face,bar,block,cap,wall
from cykit import section,tube,Front
from precinct import tree,light,exclusions,crown,shades
CX=-15.5
mesh.palette.update(lotus='57984b',reed='85aa5e',frond='749143',bark='544435',bayblue='3d5966',
                    portico='e4e6e2',glint='7f9b9e',cornice='c8c9bc',shadowglass='30414a')
def rim(x):return 165.15-.00526*x*x
def outline(u,s,depth=0):
    t=math.atan(.01052*u)
    return CX+s*(u+depth*math.sin(t)),rim(u)+depth*math.cos(t)
def lineband(s,l,r,d,h,b,t,m):
    p,q=outline(l,s,d),outline(r,s,d)
    length=math.dist(p,q)
    bar((p[0]+q[0])/2,(p[1]+q[1])/2,h,length+.019,b,t,m,(q[0]-p[0])/length,(q[1]-p[1])/length)

def building():
    from landmarks import glass
    # Two curved bands of classrooms opening onto a transparent, five-bay loggia.
    for s in (-1,1):
        u=[11.4+41.2*j/22 for j in range(23)]
        wing=Polygon([outline(k,s,0) for k in u]+[outline(k,s,22.2) for k in u[::-1]])
        a.base(wing,1.36,4.07)
        wall(wing,4.07,16.76,'Atrium',3,3.89)
        a.parapet(wing,16.76,'portico',.46,.64)
        a.footprint(wing,16.85)
        for j,(k,q) in enumerate(zip(u,u[1:])):
            for depth,h,th,t,mat in [(-.5,3.9,1.14,.36,'portico'),(-.43,6.84,.21,.28,'edge'),
                                     (-.31,10.49,.4,.38,'steel'),(-.31,14.26,.4,.39,'steel'),
                                     (-.77,15.94,1.77,1.27,'portico'),(-.44,17.23,1.14,.22,'dark'),
                                     (-.32,19.11,.62,.47,'cornice')]:
                lineband(s,k,q,depth,h,th,t,mat)
            for h,t,col in [(4.28,2.46,'glint' if j%3 else 'smoke'),(7.15,3.31,'bayblue'),
                            (10.9,3.31,'spandrel'),(14.67,1.26,'shadowglass')]:
                lineband(s,k,q,-.14,h,.18,t,col)
                for v in [k,(k+q)/2]:
                    x,y=outline(v,s,-.32)
                    bar(x,y,h,.056,.094,t,'trim')
            x,y=outline(k,s,-.63)
            bar(x,y,4.18,.127,.29,11.87,'zinc')
            if j%3==0:bar(x,y,17.23,.36,.38,2.03,'portico')
            if j in (4,10,15,18):
                lineband(s,k+.16,q-.16,-.83,4.12,.52,2.67,'ivory')
                lineband(s,k+.24,q-.24,-1.11,4.14,.07,2.42,'sea')
        # End frames rise clear of the curtain wall with a full-depth slot below.
        x,y=outline(52.4,s)
        for dx in (0,s*5.17):bar(x+dx,y,1.09,1.01,2.6,18.23,'ivory')
        for h in (6.64,11.57,15.64,19.05):bar(x+s*2.56,y,h,6.19,2.56,.69,'cornice')
        # Set-back stair heads visible above the glazed central crown.
        bar(CX+s*34,175.96,17.32,21.3,9.35,3.74,'ivory')
        bar(CX+s*34,171.18,18.29,19.64,.28,2.18,'shadowglass')
        for j in range(13):
            bar(CX+s*34+1.51*(j-6),171,18.1,.16,.26,2.55,'trim')
        bar(CX+s*40,178,21.06,9.46,6.67,1.4,'slate')
        bar(CX+s*40,178,22.46,10.04,7.12,.4,'cornice')
        # The flights taper with the shoreline and meet the doors at +4.1 m.
        for k in range(16):
            dist=1.39+(15-k)*.851
            for j in range(6):
                lineband(s,11.3+j*6.9,11.3+(j+1)*6.9,-dist,-.48,.859,2.14+.154*(k+1),
                         'stone' if k%4 else 'step')
        for k in (12,30,50):
            p,q=outline(k,s,-.81),outline(k,s,-14.33)
            tube((*p,5.04),(*q,2.47),.047,'steel')
            for j in range(7):
                t=j/6
                bar(p[0]*(1-t)+q[0]*t,p[1]*(1-t)+q[1]*t,3.89-t*2.53,.068,.068,1.14,'steel')
    f=Front(CX,164.6,0)
    for s in [-1,1]:
        f.beam(s*10.87,.21,.98,3.98,4.51,18.66,'portico')
        for j in range(4):
            for k in range(4):
                f.beam(s*10.87+(j-1.5)*.622,2.49,14.74+k*.729,.257,.099,.33,'dark')
        if s<0:
            f.letters(-10.88,2.55,10.17,2.33,.48,'学海苑','dusk')
            f.letters(-10.88,2.55,9.48,3.65,.419,'公共教学组团','dusk')
        for x in (4.5,8.31):
            f.beam(s*x,-1.75,1.17,.76,1.44,14.1,'ivory')
            f.beam(s*x,-16.72,1.17,.69,1.29,14.1,'ivory')
    for u in (-6.9,-2.3,2.3,6.9):
        f.beam(u,-10.01,14.62,.25,22.01,.52,'portico')
    for v in range(0,21,4):f.beam(0,-v,14.76,18.1,.26,.37,'portico')
    for s in (-1,1):
        tube(f.pt(s*3.98,.17,4.09),f.pt(s*3.98,.17,15.32),.437,'ivory',14)
    f.beam(0,-11.11,15.13,27.64,24.7,1.36,'ivory')
    f.beam(0,-11.64,16.49,28.46,22.22,8.68,'bayblue')
    glass(f,0,-.38,16.51,28.51,8.66,22,5,'bayblue','alum',.064)
    f.beam(0,-11.55,25.18,28.92,23.44,.41,'steel')
    a.footprint(box(CX-14,164,CX+14,188),25.34)
    for j in range(16):
        d=1.31+(15-j)*.851
        f.beam(0,d,-.25,18.63,.859,1.89+.154*(j+1),'concrete')
        for u in (-6.94,6.94):
            f.beam(u,d,1.64+.154*(j+1)+.003,1.37,.84,.014,'shade')
    f.beam(0,-10.7,1.05,18.56,23.15,3.061,'stone')
    for i in (1001912160,1001912161,1001912162):
        g=w.polys[i]
        block(g,5.61,6.24,'porcelain',bottom=True)
        wall(g,6.24,9.46,'Atrium',1,4)
        cap(g,9.46,'zinc')
        a.footprint(g,9.46)
    a.record('South pavilion and curved wings',3,25.59)

def willows(x,y,r,seed):
    h=w.ground(x,y)
    rng=random.Random(seed)
    tube((x,y,h-.31),(x+.36,y,h+4),.32,'bark',8,.196)
    for i in range(8):
        a=i*math.tau/8
        k=r*rng.uniform(.38,.75)
        p,q=x+k*math.cos(a),y+k*math.sin(a)
        z=h+r*rng.uniform(1.34,1.97)
        m=rng.choice(['linden','fern','olive','frond'])
        tube((x+.22,y,h+2.32),(p,q,z),.14,'bark',6,.081)
        crown(p,q,z,r*.63,r*.54,m,7)
        for k in range(4):
            b=a+k*1.57
            crown(p+math.sin(b)*r*.368,q+math.cos(b)*r*.375,z-.36,r*.392,r*.47,
                  rng.choice(['linden','olive','frond','fern']),7)
        for j in range(10):
            ang=a+j*.21-.98
            u,v=math.cos(ang),math.sin(ang)
            s=r*rng.uniform(.33,.65)
            px,py=p+s*u,q+s*v
            t=max(h+.77,z-r*rng.uniform(.48,1.45))
            for dx,dy in [(.56*u,.56*v),(-.56*v,.56*u)]:
                face(m,[(px-dx,py-dy,z+.35),(px+dx,py+dy,z+.35),(px+.16*u,py+.16*v,t)])
    shades.append((x,y,1.88*r,r*1.19))

def landscape():
    rng=random.Random(25024)
    exclusions.append(box(-84,3,56,166))
    # Water is at -1.55. The thin terrace is nearly flush with the shore.
    # Concentric arc steps, not a rectangular pier. Centre line aligns to the
    # monument and the hall. Each tread overlaps its riser at the inner edge.
    def lip(x,j):
        return 107.42+.0172*x*x+1.49*j
    for j in range(5):
        high=-.56+.202*j
        points=[(CX+k/2,lip(k/2,j)) for k in range(-46,47)]
        terr=Polygon(points+[(CX+23,123.71),(CX-23,123.71)])
        block(terr,high-.211 if j else -2.06,high,'slate','stone' if j%2 else 'concrete')
        for i in range(-22,23,2):
            bar(CX+i,lip(i,j)+.72,high+.006,.029,1.43,.014,'slate')
        if j==4:
            for i in range(-22,22,2):
                u,v=lip(i,j)+.29,lip(i+2,j)+.29
                a=math.atan2(v-u,2)
                bar(CX+i+1,(u+v)/2,high+.01,math.hypot(2,v-u),.47,.24,'stone',math.cos(a),math.sin(a))
    for s in (-1,1):
        x=CX+s*1.88
        bar(x,115.3,.21,.83,1.08,13.38,'mortar')
        bar(x,114.73,.25,.49,.115,13.29,'limestone')
        bar(x,115.31,13.58,.917,1.15,.17,'darkstone')
        for j in range(14):
            u=CX+s*(25.53+j*1.47)
            y=112.88+5.6*(j/14)**2
            tube((u,y,-1.71),(u,y,-.52+rng.random()*.36),.86,'stone',6,.69)
        for k,(d,y,r) in enumerate([(27,137,4.52),(38.73,132,4.35),(51.92,122,5.32),
                                   (41.74,97,5),(48,73,5.81),(42.12,45,4.66),(37,23,5.21)]):
            x=CX+s*(d+1.72*rng.random())
            if k in (0,2,3,5):willows(x,y,r,round(x+150))
            else:tree(x,y,r)
        for i in range(11):
            x=CX+s*(52.25+rng.uniform(0,12.51))
            y=32+i*10
            tree(x,y,rng.uniform(3.1,5.22),True,False)
        for k in range(5):
            x=CX+s*(41-k*1.97)
            y=88+k*5
            if w.lake.contains(Point(x,y)):continue
            crown(x,y,w.ground(x,y)+.55,1.74,.91,'hedge')
        for u,y in [(47,28),(36,14),(35,47),(54,77),(41,115),(54,130)]:
            x=CX+s*(u+rng.uniform(-.37,2.5))
            tree(x,y,rng.uniform(2.43,4.69),True,False)
    for i in range(128):
        x=rng.uniform(2.15,20.22)
        y=rng.uniform(94,111)
        if not w.lake.contains(Point(x,y)):continue
        z=-1.43+rng.random()*.25
        tube((x,y,-1.67),(x,y,z),.029,'olive',4)
        p=[(x+.56*math.cos(j*math.pi/3),y+.49*math.sin(j*math.pi/3),z+rng.uniform(0,.19)) for j in range(6)]
        for j in range(6):face(rng.choice(['reed','lotus']),[p[j-1],p[j],(x,y,z-.08)])
def build():
    with section('Bay'):
        building()
        landscape()

def pave(pic,shade):
    from landscape import fill,line
    d=ImageDraw.Draw(pic)
    fill(pic,Polygon([(-65,129),(-40,119),(8,119),(36,129),(32,153),(-65,153)]),'#bfb9ab')
    for y in range(124,147,3):line(d,[(-40,y),(9,y)],'#abada7',.27)
    for s in [-1,1]:
        for k in range(5):
            line(d,[(CX+s*(6+k*3),120),(CX+s*(7+k*6),148)],'#a7a596',.33)

