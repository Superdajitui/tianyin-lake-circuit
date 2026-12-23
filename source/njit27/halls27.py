"""Dining halls, commercial arcades, clinic terrace and north service street."""
from nkit import *

def clinic():
    g=w.polys[432338095].simplify(.45)
    z=3.32
    arch.base(g,z,z+.2)
    wall(g,z+.2,z+4.13,'Atrium',1,3.85)
    upper=arch.grow(g,.65)
    wall(upper,z+4.13,z+8.27,'clad')
    cap(upper,z+4.13,'clad',True)
    arch.parapet(upper,z+8.27,'clad')
    for f,l in along(g,z):
        if l<8:continue
        for i in range(round(l/5)+1):
            f.beam((i/round(l/5)-.5)*(l-.6),.34,-.75,.46,.86,5,'clad')
        for i in range(round(l/2.54)):
            u=((i+.5)/round(l/2.54)-.5)*l
            if f.a>.95 and f.x+u<354:continue
            f.beam(u,.67,4.57,1.06,.18,3.17,'mirror')
            f.beam(u,.77,4.57,.06,.1,3.19,'clad')
            f.beam(u,.81,5.27,1.1,.15,.07,'clad')
            f.beam(u-.73,.81,4.27,.22,.51,3.86,'clad')
        f.rail(-l*.5,l*.5,.42,8.79,math.ceil(l/2))
    f=Front(346,139,z)
    for l,t in [(1.78,.56),(.56,1.78)]:f.beam(-.62,.79,6.12-t/2,l,.17,t,'redtype')
    legend(f,.1,.97,3.32,10.2,.86,'南京工程学院门诊部')
    glass(f,0,.61,.15,7.41,3.13,6,2,'sea','edge')
    landing(f,0,.46,9.14,.24,4.64,14,'stone',-1.98)
    f.beam(20,2.36,-2.82,30.8,5.8,3.04,'stone')
    f.beam(21.84,5.27,.22,27.12,.32,.19,'clad')
    for u in (8,14,20,26,32):
        f.beam(u,5.29,-1.92,.07,.04,2.14,'eave')
    f.rail(8.25,35,5.02,.39,16)
    planter(f,-8.5,2.2,7.12,5.76,.34)
    # Level turn beside the stair, followed by a fall to the east forecourt.
    f.beam(6.38,6.96,-2.22,3.55,3.38,2.445,'pavers')
    f.rail(4.63,8.12,8.54,.225,3)
    r=Front(354.15,132.04,z,pi/2)
    walk(r,0,0,24,3.28,.225,-1.96)
    paved(box(325,120,393,134),'#b5b5ad')
    for x in (324,394):
        for y in (124,137,150,163,176):tree(x,y,3.61)
    register(g,'Clinic terrace',2,9.73)

def dining(x,y,l,d,z,label,north,run=True):
    g=box(x-l/2,y-d/2,x+l/2,y+d/2)
    arch.base(g,z,z+.28)
    wall(g,z+.28,z+4.48,'Alley',1,15)
    wall(g,z+4.48,z+13.28,'Class',2,16)
    arch.parapet(g,z+13.28,'clad')
    for edge,length in along(g,z):
        nb=round(length/4.6)
        for k in range(nb+1):
            u=(k/nb-.5)*(length-.48)
            edge.beam(u,.214,.05,.45,.66,13.65,'clad')
            if run:edge.beam(u,.85,12.41,.14,2.17,.23,'post')
        for h in [4.37,8.74,13.16]:
            edge.beam(0,.22,h,length,.69,.26,'clad')
            if run:
                for j in range(3):edge.beam(0,.68,h+.39+.205*j,length,.3,.104,'lintel')
            else:edge.beam(0,.57,h-.24,length,.44,.24,'claret')
        if run:
            edge.beam(0,1.21,12.61,length,1.47,.15,'post')
            edge.beam(0,.64,14.47,length,.4,.81,'clad')
            edge.rail(-length/2,length/2,.66,13.49,nb*2)
    for p in (-1,1):
        for i in range(9):bar(x+i*2.21-9,y+p*d*.306,z+13.3,1.63,2.21,.91,'grille')
    f=Front(x,y+d/2*(1 if north else -1),z,pi if north else 0)
    # Glazed vertical core and a punched ochre entrance frame.
    u=l/2-8 if run else .5
    if run:
        for s in (-1,1):
            f.beam(u+5.2*s,1.51,-1.36,1.26,4.82,18.12,'clay')
            f.beam(u+5.2*s,3.86,3.9,1.27,.22,12.91,'flax')
        for h in (6.17,9.28,12.3,14.8,16.4):f.beam(u,3.68,h,11.63,.69,.58,'flax')
        for p in (-1,1):f.beam(u+1.95*p,3.67,6.19,.47,.73,10.66,'flax')
        f.beam(u+5.13,-1.43,4.61,1.05,7.57,11.53,'clay')
        glass(f,-l*.21,2.26,.36,8.35,14.66,4,6,'sea','eave',.18)
        f.beam(-l*.21,1.27,14.88,9,2.63,.55,'clad')
        for s in (-1,1):f.beam(-l*.21+4.27*s,1.2,.05,.41,2.43,15.1,'eave')
    else:
        for v in [-18,18]:
            f.beam(v,1,-1.48,6.38,3.44,17.19,'clay')
            for h in (3.48,7.69,12.23):punched(f,v,2.73,h,4,5)
            f.pipe(v-3.58,.1,14.1,1.15)
            f.beam(v,1,15.63,6.69,3.71,.31,'bone')
    glass(f,u,1.2,.27,9.1,4.31,6,2,'spandrel','edge')
    f.beam(u,3.66,4.73,13.8,6.57,.18,'sea' if run else 'redtype')
    for j in range(-5,6):f.beam(u+j*1.33,3.66,4.53,.139,6.73,.22,'steel')
    for i in range(5):f.beam(u,1+i*1.48,4.91,13.85,.1,.1,'edge')
    legend(f,u,4.13,5.31,11.3,1.44,label,'853b36','fff6dd')
    landing(f,u,1,14.34,.33,4.31,10 if run else 7)
    for i in range(3):planter(f,-l*.41+11*i,3.86,9.45,2.79,.1)
    for s in [-1,1]:light(*f.pt(u+s*8.95,9.04,0)[:2],pi/2)
    core=corners(f,-l*.39,-d*.68,l*.27,-d*.26)
    block(core,z+13.28,z+14.15,'eave','salt')
    for i in range(12):f.beam(-l*.36+l*.055*i,-d*.47,14.14,.17,d*.42,.16,'alum')
    register(g,label,3,16.98)

def runstreet():
    z=3.05
    # North side of the street looks towards the pond. A brick screen turns the corner.
    g=Polygon([(457,-14),(478,-14),(480,-9),(507,-9),(509,-15),(512,-19),
               (518,-23),(526,-25),(549,-25),(549,-41),(510,-41),(492,-33),(457,-33)])
    envelope(g,z,2,4.12,'Alley',15)
    for i,(x,y,u,v) in enumerate([(457,-14,478,-14),(480,-9,507,-9),(526,-25,549,-25)]):
        f=front(u,v,x,y,z)
        size=u-x
        for k in range(round(size/4)+1):f.beam(k*size/round(size/4)-size/2,.45,-.37,.31,1,9.71,'clad')
        f.beam(0,1.81,3.52,size+.62,3.75,.3,'clad')
        for j in range(5):f.beam(0,.48,7.88+j*.22,size,.47,.108,'post')
        legend(f,0,2.75,3.83,size-.13,1.22,['校园生活服务','润园小吃街','校园服务'][i],['347766','276d54','214584'][i])
        if i!=2:
            landing(f,0,.97,9.15,.33,3,11)
            for s in (-1,1):planter(f,s*(size+9)/4,2.44,(size-10)/2,3.44,.47)
    for (x,y),(u,v) in zip(list(g.exterior.coords)[3:8],list(g.exterior.coords)[4:9]):
        f=front(u,v,x,y,z)
        l=math.hypot(x-u,y-v)
        f.beam(0,.33,4.16,l+.03,1.06,5.62,'clay')
        f.beam(0,1.17,3.88,l+.73,2.51,.44,'clad')
        for k in (-1,1):f.beam(k*l*.23,.9,5.65,1.29,.18,2.45,'smoke')
        f.beam(0,1,-2,l+.31,2.23,2.52,'stone')
    # Walk follows the bank, with a lower planting strip and white steel rails.
    pts=[(451,4.5),(474,5.6),(490,5.1),(511,2.6),(533,.2),(550,-3),(562,-10)]
    paved(LineString(pts).buffer(5.23),'#777874')
    for p,q in zip(pts,pts[1:]):
        n=math.ceil(math.dist(p,q)/2.48)
        def at(i,h,offset):
            x=p[0]+(q[0]-p[0])*i/n
            y=p[1]+(q[1]-p[1])*i/n+offset
            return x,y,w.ground(x,y)+h
        for j in range(n):
            bar(*at(j,-.21,5),.115,.115,1.45,'clad')
            for h in (.23,.52,.83,1.14):tube(at(j,h,5),at(j+1,h,5),.049,'railwhite',5)
            if j%5==0:
                x,y,_=at(j,0,-6.4)
                tree(x,y,2.67)
    register(g,'Pond arcade',2,9.8)

def northstreet():
    # The photographed north facade has a two-storey colonnade. The passage
    # is on axis with the pedestrian square and opens one level above the street.
    f=Front(-16,532,2,pi)
    for a,b in [(-68,-9.5),(9.5,73)]:
        mid=(a+b)/2
        f.beam(mid,1.95,-2.5,b-a,4.05,2.94,'pavers')
        f.beam(mid,2.22,7.04,b-a,4.52,.34,'clad')
        for j in range(12):pier(*f.pt(a+.4+j*(b-a-.8)/11,3.73,.41),9.1,.294)
        for h in (7.45,11.59,15.41):f.beam(mid,.39,h,b-a,.57,.29,'clad')
        for k in range(9):
            u=a+3.37+k*(b-a-6.74)/8
            f.ac(u,7.65,.31)
            if k%2==0:f.ac(u,11.93,.31)
        for j,name in enumerate(['校园超市','文印','生活服务','小吃']):
            u=a+(j+.5)*(b-a)/4
            legend(f,u,1.12,3.24,(b-a)/4-.19,1.27,name,['1d4685','3e6352','8a3029','604334'][j])
            if j%2==0:planter(f,u,4.86,11.92,1.68,.43)
            else:landing(f,u,3.99,8.86,.44,.08,11)
    # Recessed landing and central stair between paired planters.
    f.beam(0,.98,-1.97,18.97,2.03,1.994,'pavers')
    landing(f,0,1.95,15,.024,.73,10)
    for s in (-1,1):planter(f,s*8.51,3.63,1.84,6.62,.05)
    paved(box(-90,538,53,546),'#777870')
    for x in range(-86,51,9):
        if not -31<x<6:tree(x,547,3.05)

def build():
    with section('Clinic'):clinic()
    with section('CuiDining'):dining(-165,434,49.7,35.72,1.48,'萃园二食堂',False,False)
    with section('RunDining'):
        dining(364.5,82,76.1,53.6,2.83,'润园二食堂',False)
        dining(410,-46,75,50.01,2.57,'润园一食堂',True)
        paved(box(320,43,411,55))
        paved(box(373,-21,449,-5))
        for k in range(9):
            if k not in (4,5,6):tree(340+k*13,21,3.78)
            if k not in (0,1,2):tree(345+k*13,32,3.11)
    with section('PondStreet'):runstreet()
    with section('NStreet'):northstreet()
    return {432338095,432338103,432338100,432338101,432338105}

