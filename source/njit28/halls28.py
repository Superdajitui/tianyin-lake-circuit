"""Photographic entrances for three dining halls and the raised west clinic."""
from nkit import *

def clinic():
    g=w.polys[432338095].simplify(.45)
    z=3.32
    f=Front(335.63,164.25,z,-pi/2)
    arch.base(g,z,z+.2)
    wall(g,z+.2,z+4.13,'Atrium',1,3.85)
    upper=arch.grow(g,.65)
    wall(upper,z+4.13,z+8.27,'clad')
    cap(upper,z+4.13,'clad',True)
    arch.parapet(upper,z+8.27,'clad')
    for edge,l in along(g,z):
        if l<8:continue
        edge.rail(-l*.5,l*.5,.42,8.81,math.ceil(l/2))
        if edge.b<-.95 and edge.x<338:continue
        for i in range(round(l/5)+1):
            edge.beam((i/round(l/5)-.5)*(l-.6),.34,-1.98,.46,.86,6.23,'clad')
        for i in range(round(l/2.93)):
            u=((i+.5)/round(l/2.93)-.5)*l
            glass(edge,u,.82,4.57,1.21,3.17,2,3,'mirror','post',.064)
    # Continuous raised stone frontage, parking below. Deep porch under a
    # white parapet, slots on the left and a recessed balcony to the right.
    f.beam(2,3.07,-2.51,46.6,6.42,2.72,'concrete')
    f.beam(2,3.11,.21,46.85,6.57,.085,'pavers')
    for k in range(6):
        f.beam(11.23,6.305,-1.87+.39*k,28.01,.08,.036,'ash')
    for u in range(-2,26,2):f.beam(u,6.302,-1.88,.031,.083,2.04,'ash')
    f.beam(-1.3,2.07,4.02,17.46,4.29,5.44,'clad')
    f.beam(-1.3,2.23,9.46,17.51,4.39,.13,'bone')
    for h in (9.6,9.85,10.1,10.35,10.6):f.beam(-1.36,4.08,h,17.43,.072,.087,'eave')
    for j in range(10):f.beam(-10+j*1.927,4.08,9.51,.062,.09,1.14,'eave')
    for u in (-20.81,-17.05,-13.36,-9.69,-6.88,3.01,6.88,10.07,17.34,24.6):
        f.beam(u,3.81,.27,.58,.78,3.76,'clad')
    for u in (-19,-15.24,-11.54,8.55):
        glass(f,u,1.07,4.41,1.55,3.27,2,3,'smoke','zinc')
        for s in [-1,1]:f.beam(u+1.76*s,2.43,4,.42,3.64,4.79,'clad')
        f.rail(u-1.62,u+1.62,3.87,4.1,3)
    f.beam(-15.13,2.31,8.17,11.58,4.08,.72,'clad')
    f.beam(-15.13,2.2,3.88,11.61,4.1,.41,'clad')
    f.beam(17.48,2.15,3.94,15.5,4.81,4.97,'clad')
    for i in range(6):
        glass(f,11.81+i*2.25,4.64,4.6,1.23,3.37,2,4,'mirror','post',.081)
    f.rail(9.79,25,4.16,8.93,8)
    f.rail(4.7,24.73,4.92,.3,11)
    glass(f,-1.69,.47,.32,8.43,3.37,8,2,'smoke','alum')
    for u in (-4.76,-1.67,1.42):f.beam(u,1.89,3.92,.82,.84,.12,'ivory')
    legend(f,-1.67,.76,3.12,7.41,.61,'南京工程学院门诊部','39566c','fefdfb')
    # Diamond backing and red enamel cross centred on the open portico.
    for size,d,material in [(1.06,4.241,'post'),(.98,4.268,'railwhite')]:
        face(material,[f.pt(-1.63+a,d,6.66+b) for a,b in [(0,-size),(size,0),(0,size),(-size,0)]])
    for l,t in [(1.28,.42),(.42,1.28)]:f.beam(-1.63,4.326,6.66-t/2,l,.085,t,'redtype')
    for u in (-4.72,2.55):
        f.beam(u,.49,1.33,.54,.16,.76,'post')
        f.beam(u,.59,1.42,.43,.07,.54,'cream')
    for u in (8.51,11.55,16.43,21.44):
        glass(f,u,.93,.88,2.15,2.81,3,3,'smoke','ash',.061)
    # Sloping pedestrian approach along the north planted bank.
    f.beam(-4.95,8.05,-2.55,5.22,3.89,2.845,'pavers')
    r=Front(327.57,171.81,z,pi)
    walk(r,0,0,16.25,3.68,.295,-1.952,'pavers',False)
    for s in (-1,1):
        tube(r.pt(s*1.77,0,.38),r.pt(s*1.77,16.25,-1.875),.087,'stone',6)
    planter(f,-14.76,5.05,13.91,2.25,.36)
    f.beam(-14.33,11.05,-2.6,21.04,2.05,1.29,'concrete')
    hedge(324.57,178.55,1.85,20,.92)
    for u in (-18.9,-13.2,-9.84):crown(*f.pt(u,5.52,1.83),1.51,1.35,'leaf',9)
    paved(box(310,132,333,190),'#b3b2ac')
    paved(box(324,119,390,139),'#b5b5ad')
    for y in range(138,166,3):
        bar(323.1,y,1.354,4.97,.079,.015,'clad')
    for y in (124,140,178,190):tree(310,y,3.28)
    register(g,'Clinic west terrace',2,10.63)

def shell(x,y,l,d,z,label,entry,run=True):
    g=box(x-l/2,y-d/2,x+l/2,y+d/2)
    # A recess cut into the west elevation in each case. The two Runyuan
    # stair towers occupy opposite corners of their respective footprints.
    f=Front(x-l/2,entry,z,-pi/2)
    bay=corners(f,-4.49,-3.42,4.49,1)
    base=g.difference(bay)
    arch.base(base,z,z+.28)
    wall(base,z+.28,z+4.48,'Alley',1,15)
    wall(base if label=='润园一食堂' else g,z+4.48,z+8.86,'Class',1,16)
    wall(g,z+8.86,z+13.28,'Class',1,16)
    arch.parapet(g,z+13.28,'clad')
    for edge,length in along(g,z):
        nb=round(length/4.6)
        west=edge.b<-.95
        for k in range(nb+1):
            u=(k/nb-.5)*(length-.48)
            door=west and abs(edge.pt(u,0,0)[1]-entry)<5.1
            h0=8.91 if door else .05
            edge.beam(u,.214,h0,.45,.66,13.7-h0,'clad')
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
    block(box(x-l*.33,y-d*.13,x+l*.33,y+d*.29),z+13.28,z+14.15,'eave','salt')
    for i in range(12):bar(x-l*.3025+l*.055*i,y+d*.08,z+14.14,.17,d*.42,.16,'alum')
    f.beam(0,-1.47,-.72,9,4.15,1.024,'pavers')
    glass(f,0,-3.21,.3,8.26,3.76,8,2,'smoke','zinc')
    for v in (-2.54,-.92,1.23):
        for u in (-3,0,3):f.beam(u,v,4.22,.71,.56,.13,'cream')
    register(g,label,3,16.98)
    paved(corners(f,-8,-2,8,14),'#bdbdb7')
    return f

def runone():
    # DSC 2534/2641. Flat western forecourt, projecting blue lift to the
    # right of stacked recessed entrances. The KFC end is to the east.
    f=shell(410,-46,75,50.01,2.57,'润园一食堂',-32.02)
    for u in (-4.4,4.4):
        f.beam(u,.83,-.53,.71,2.95,14.93,'clad')
    f.beam(0,-.26,4.09,9.27,5.63,.47,'clad')
    glass(f,0,-3.23,4.56,8.28,3.92,8,2,'smoke','alum')
    f.beam(0,2.36,3.58,9.65,.61,1.79,'clad')
    f.rail(-4.52,4.52,2.37,5.37,7)
    legend(f,.03,2.82,3.65,8.42,1.63,'润园美食广场','c34432','fdf1d9')
    legend(f,0,1.45,7.81,8.49,1.68,'润一（二）楼餐厅欢迎您','542730','f1fbff')
    legend(f,0,-1.69,2.81,7.07,.77,'润园一食堂','25282b','f4f3ee')
    f.beam(7.19,1.03,-.35,5.03,3.4,15.44,'eave')
    glass(f,7.19,2.86,.1,4.85,14.73,4,7,'mirror','post',.132)
    for j in range(8):f.beam(7.19,2.97,.1+2.104*j,4.96,.21,.138,'post')
    for j in (-1,0,1):f.beam(7.19+2.46*j,2.98,.11,.156,.25,14.93,'post')
    for s in [-1,1]:
        a=Front(*f.pt(7.19+s*2.56,1.66,0),-pi/2+s*pi/2)
        glass(a,0,.055,.13,2.23,14.68,2,7,'mirror','post',.14)
    # Wider upper dining windows, divided transoms and the roof frame.
    for j in (-7.61,.14):
        glass(f,j,.82,9.48,7.33,2.92,10,3,'mirror','zinc',.064)
        for c in range(5):f.beam(j+(c-2)*1.48,1.05,11.74,.15,.14,.076,'ivory')
    for u in (-11.44,-3.56,4.01):f.beam(u,.85,9.19,.51,.75,4.48,'clad')
    f.beam(-3.05,.34,12.92,16.74,1.18,1.61,'clad')
    for j in range(15):
        for h,t in [(13.01,1.46),(16.74,.72)]:
            f.beam(-11.13+j*1.14,.945 if h<15 else .922,h,.032,.04,t,'lintel')
    for u in (-11.14,-3.53,4.81):f.beam(u,.53,14.38,.64,.76,2.47,'clad')
    f.beam(-3.11,.49,16.69,16.72,.84,.83,'clad')
    f.beam(-11.06,-9.33,16.69,.81,19.57,.83,'clad')
    for v in (-8.9,-18.79):f.beam(-11.06,v,14,.63,.66,2.83,'clad')
    walk(f,0,.58,4.91,9.53,.304,.024,'pavers',False)
    for k in (16.52,28.66):planter(f,k,2.36,10.53,3.05,.11)
    # Eastern return seen beside the commercial street.
    e=Front(443.4,-21.01,f.z,pi)
    for u in (-4,4):e.beam(u,1,-.63,1.13,2.46,16.48,'clay')
    glass(e,0,1.3,.36,6.84,15.07,4,7,'smoke','zinc')
    for h in (4.46,9,13.62,15.69):e.beam(0,1.93,h,9.1,.61,.76,'clay')
    legend(e,0,2.34,8.08,9,1.08,'润一（二）楼餐厅欢迎您','552935','f3f2e9')
    paved(box(347,-55,372.57,-15))

def runtwo():
    # DSC 2536–38. Turn the ochre openwork screen west, with the terracotta
    # stair tower, vertical characters and long window band facing south.
    f=shell(364.5,82,76.1,53.6,2.83,'润园二食堂',62.46)
    s=Front(329.24,55.2,f.z)
    s.beam(1.08,.97,-1.34,6.28,3.71,17.45,'clay')
    glass(s,-3.26,2.36,.29,2.34,14.53,2,9,'mirror','post')
    for j in range(4):s.beam(-1.19+j*1.44,2.88,13.74,.58,.13,.65,'reveal')
    for j,k in enumerate('润园饮食中心'):s.letters(.43,2.92,12.36-j*1.46,1.15,1.09,k,'ivory')
    # The ochre screen wraps into the side stair enclosure. Its lowest
    # openings look into a shaded landing instead of the white facade grid.
    f.beam(3.54,.96,4.88,3.57,.54,8.67,'clay')
    f.beam(6.23,.27,-1.26,2.02,2.56,16.58,'clay')
    f.beam(7.61,.28,-1.26,1.79,2.53,16.58,'clay')
    f.beam(8.86,.32,-1.26,1.12,2.56,16.57,'clay')
    glass(f,7.89,1.62,.46,2.14,14.04,2,10,'mirror','post',.096)
    f.beam(8.05,.19,14.56,2.91,2.96,.89,'clay')
    for h in (4.87,7.84,10.89):
        f.beam(3.55,1.97,h,3.63,2.15,.45,'flax')
    for u in (-5.17,5.17):f.beam(u,1.71,-1.22,.81,4.98,6.15,'clay')
    for u in (-5.17,-1.83,1.81,5.17):f.beam(u,3.31,4.87,.67,.82,12.33,'flax')
    for h in (4.83,7.83,10.87,13.64):
        f.beam(0,3.31,h,10.78,.81,.86,'flax')
        f.beam(5.2,1.13,h,.63,4.24,.81,'flax')
    f.beam(0,3.32,14.47,11,.83,3.46,'flax')
    f.beam(0,2.73,5.55,3.41,.32,8.55,'flax')
    for h in (7.86,10.9,13.66,16.98):
        f.beam(5.19,-.33,h,.67,1.48,.68,'flax')
    f.beam(5.19,-.51,4.85,.79,.62,12.84,'clay')
    f.beam(5.19,1.54,16.98,.66,3.37,.68,'flax')
    f.beam(3.37,.51,.21,3.11,.56,4.4,'clay')
    legend(f,3.39,.84,.43,2.69,2.17,'美食广场','325f85','f6f2dd')
    legend(f,3.39,.84,2.67,2.68,1.33,'二楼餐厅 ↑','972e28','fff1ce')
    f.beam(-1.21,.42,3.79,5.52,1.83,.52,'reveal')
    for u in (-3.21,-1.2,.8):f.beam(u,.77,3.74,.52,.38,.069,'cream')
    glass(f,-3.47,2.57,5.41,3.14,8.6,2,6,'smoke','post')
    f.letters(.07,3.84,11.32,8.51,.76,'恒好餐厅 2F','wine')
    f.beam(0,4.07,4.63,12.01,7.47,.14,'frost')
    f.beam(0,7.83,4.41,12.16,.16,.34,'post')
    for u in (-5.13,-3.7,-2.21,-.72,.73,2.21,3.68,5.13):
        f.beam(u,4.11,4.77,.066,7.39,.047,'steel')
    for i in range(9):f.beam(-5.83+i*1.455,4.09,4.39,.164,7.64,.27,'steel')
    for i in range(5):f.beam(0,1.22+i*1.63,4.76,12.08,.11,.1,'post')
    legend(f,-.41,-1.19,3.11,7.37,.82,'润园二食堂','90302b','fff6e2')
    # Ten mitred stone treads continue around the exposed corner.
    f.beam(0,2.6,-1.74,13.21,4.77,2.05,'concrete')
    for k in range(10):
        width=13.21+.82*(10-k)
        d=4.99+.41*(10-k)
        h=-1.49+.18*(k+1)
        f.beam(0,d-.205,-1.9,width,.41,h+1.9,'concrete',False)
        f.beam(0,d+.011,h-.046,width,.032,.036,'post')
        for side in (-1,1):
            f.beam(side*(width/2-.205),(d-.41)/2,-1.9,.41,d-.41,h+1.9,'concrete',False)
    for v in (-6.18,6.18):
        for dh in (.48,.99):tube(f.pt(v,4.97,.31+dh),f.pt(v,9.04,-1.47+dh),.049,'zinc',6)
        for k in range(5):f.beam(v,4.97+1.02*k,.29-.44*k,.064,.067,1.04,'zinc')
    for u in (-18.54,-31.26):planter(f,u,2.21,11.42,3.83,.38)
    paved(box(308,48,326.77,109))
    # A second, plainer service entrance looking towards the clinic.
    e=Front(345,108.8,f.z,pi)
    glass(e,0,.78,.27,8.32,3.99,6,2,'smoke','post')
    e.beam(0,1.87,4.32,9.85,3.84,.24,'post')
    for u in (-5.26,5.26):e.beam(u,.8,.04,1.19,1.72,14.34,'clad')
    paved(box(325,109,386,126))

def cuidining():
    f=shell(-165,434,49.7,35.72,1.48,'萃园二食堂',423.33,False)
    f.beam(5.59,.83,-1.2,3.21,2.66,16.59,'clay')
    for h in (5.35,10.06):
        punched(f,5.67,2.17,h,3,3,.75)
    f.beam(0,2.48,4.15,9.61,5.26,.24,'redtype')
    for u in (-4.62,4.62):f.beam(u,2.31,-.28,.47,4.54,4.55,'clad')
    legend(f,.05,2.58,4.48,8.96,1.37,'萃园二食堂','b32e21','ffdfab')
    legend(f,.12,1.04,9.26,8.65,1.06,'萃园二食堂','c54a38','fff1d5')
    landing(f,0,.56,9.05,.304,4.45,6)
    for u in (-11.69,-19.5):planter(f,u,2.34,6.94,3.19,.22)
    # The south elevation is continuous below the classroom windows.
    s=Front(-165,416.14,f.z)
    for u in (-22.19,19.73):
        s.beam(u,.78,-1.48,5.18,2.81,16.62,'clay')
        for h in (3.48,7.69,12.23):punched(s,u,2.21,h,3,4)
        s.beam(u,.8,15.14,5.51,2.89,.32,'bone')
    paved(box(-201,411,-189,452))
    light(-199,416,pi/2)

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
    with section('CuiDining'):cuidining()
    with section('RunDining'):runone()
    with section('RunTwo'):runtwo()
    with section('RunSquare'):
        paved(box(320,43,411,55))
        paved(box(373,-21,449,-5))
        for k in range(9):
            if k not in (4,5,6):tree(340+k*13,21,3.78)
            if k not in (0,1,2):tree(345+k*13,32,3.11)
    with section('PondStreet'):runstreet()
    with section('NStreet'):northstreet()
    return {432338095,432338103,432338100,432338101,432338105}

