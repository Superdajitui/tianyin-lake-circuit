"""Public teaching spine, laboratory spurs and lakeside academic courts."""
from nkit import *

def vertical(f,u,v,h,name,mat='charcoal',s=.89):
    for i,c in enumerate(name):f.letters(u,v,h-i*s*1.26,s,s,c,mat)
def portico(f,u,l,h,label):
    f.beam(u,1.1,.11,l,2.47,h,'reveal')
    glass(f,u,2.41,.21,l-.91,h-.51,round(l/1.76),round(h/2),'spandrel','post')
    for k in (-1,1):
        f.beam(u+k*l*.5,1.51,-.54,.71,4.22,h+1.13,'clad')
    f.beam(u,1.85,h,l+1,4.87,.81,'clad')
    f.beam(u,3.76,3.81,l-.29,3.21,.33,'clad')
    legend(f,u,5.42,4.05,l-.85,1.09,label,'ecebe6','223e71')
    glass(f,u,2.82,.14,6,3.37,5,1,'smoke','alum')
    paved(corners(f,u-l/2-.51,2,u+l/2+.51,10))

def academies():
    # Tall fin on the NE corner of the information building; asymmetric side cuts.
    g=w.polys[432338085].simplify(.45)
    z=.94
    envelope(g,z,4,3.94,'Class',4.03,blank=13)
    for f,l in along(g,z):
        if l<26:continue
        for j in range(1,round(l/4.16)):
            f.beam((j/round(l/4.16)-.5)*l,.48,4.27,.22,1.27,11.83,'clad')
    register(g,'Zhihao',4,16.7)
    # Orient the visible wall along the tree-lined eastern drive.
    f=front(-228,-257,-190,-201,z)
    portico(f,1,17.3,8.48,'计算机工程学院    人工智能学院')
    f.beam(24.84,1.11,-.91,13.95,3.15,18.36,'clad')
    glass(f,18,2.81,1.16,3.7,14.37,2,8,'spandrel','edge')
    vertical(f,22,2.75,14.45,'至浩苑信息楼')
    wing=front(-190,-201,-259,-155,z)
    wing.beam(-29.7,1.02,-.43,14.61,2.51,20.73,'clad')
    glass(wing,-21.57,2.44,1.27,5.17,17.54,3,8,'sea','edge')
    for i in range(8):wing.beam(-30,2.31,6.1+i*1.58,7.73,.17,.53,'reveal')
    face('clad',[wing.pt(-37.02,2.23,20),wing.pt(-22.5,2.23,20),wing.pt(-37.02,2.23,23.61)])
    front2=front(-307,-288,-231,-291,z)
    glass(front2,4.3,1.19,2.17,14.3,9.27,7,4,'mirror','eave')
    for k in (-1,1):front2.beam(4.3+k*7.5,1.18,1.95,.69,2.42,10.11,'clad')
    landing(front2,4.3,1.26,16.32,2.35,3.78,14)
    legend(front2,4.3,1.42,6,12,1.63,'至浩苑 · 信息楼')
    for i in (1001967267,1001967268):
        g=w.polys[i]
        for h in (4.45,8.39,12.33):
            block(g,z+h,z+h+.34,'clad','stone',True)
            wall(g,z+h+.34,z+h+3.77,'Atrium',1,3.56)
        cap(g,z+16.1,'roof')
        arch.footprint(g,16)
    for i,h in [(1001967269,7.9),(1001967270,3.53)]:
        g=w.polys[i]
        if i==1001967270:
            # Keep the centre of the south entrance free of the old step outline.
            g=g.difference(corners(front2,-5,0,15,15))
        wall(g,z-.72,z+h,'Atrium',2 if i==1001967269 else 1,5)
        cap(g,z+h,'roof')
        arch.footprint(g,h)

def business():
    z=.12
    f=front(-392,-251,-302,-117,z)
    g=w.polys[467545635].simplify(.72)
    # Gate cut through the spine; galleries at levels 3 and 4 span its open court.
    g=g.difference(corners(f,-15,-60,7,2))
    envelope(g,z,4,4.13,'Study',3.83,blank=10)
    for edge,l in along(g,z):
        if l<20:continue
        for i in range(round(l/3.65)):
            edge.beam((i/round(l/3.65)-.5)*l,.47,4.21,.52,1.12,12.62,'clad')
    portico(f,49,16.9,16.57,'商学院')
    f.beam(36.9,.83,1.6,6.7,2.11,15.53,'clad')
    vertical(f,37,1.94,14.7,'至诚苑经管楼')
    for i in (-15,7):
        f.beam(i,-4.92,-.86,1.53,1.64,20.85,'clad')
        f.beam(i,-12.36,19.59,1.54,19.25,1.03,'clad')
    for h in (8.76,13.32):
        f.beam(-4,-17.12,h,23.43,4.14,.58,'clad')
        f.rail(-15,7,-15.16,h+.58,15)
    for i in range(9):f.beam(-4,-4.57-i*2.08,19.26,23.7,.43,.58,'clad')
    f.beam(-4,-4.61,19.53,23.58,.93,1.09,'clad')
    glass(f,-22,1.37,.29,12.6,18.72,6,8,'smoke','alum')
    for s in (-1,1):f.beam(-21.78+2.75*s,1.84,-.38,.41,1.12,4.35,'amber')
    f.beam(-21.78,1.86,3.88,5.93,1.12,.45,'amber')
    legend(f,-22,1.62,5.08,10.48,1.16,'至诚苑 · 经管楼','325181')
    paved(corners(f,-29,-32,10,9))
    for u in (-62,-47,-32,13,23,33,63):tree(*f.pt(u,7.66,0)[:2],3.43)
    register(g,'Zhicheng',4,20.62)

def humanities():
    z=3.46
    # Splayed north and south wings with the eastern end of the court left open.
    wings=[Polygon([(184,153),(283,160),(282,142),(188,135)]),
           Polygon([(186,97),(269,84),(268,101),(190,114)])]
    for g in wings:
        envelope(g,z,5,3.63,'Coffee',4.38,blank=17)
        for edge,l in along(g,z):
            if l<40:continue
            for i in range(5):
                h=3.37+3.63*i
                for j in range(3):edge.beam(0,.64,h-.86+j*.23,l,.49,.122,'bark27')
            for u in [-l*.39,-l*.21,l*.21,l*.39]:edge.pipe(u,.42,18.5,.88)
        arch.footprint(g,19)
    c=box(188,111,211,137)
    block(c,z-.95,z+4.18,'smoke','clad')
    wall(c,z+4.18,z+18.39,'Atrium',4,3.2)
    arch.parapet(c,z+18.39)
    f=Front(211,124,z,pi/2)
    glass(f,0,.28,.22,20.46,17.63,11,9,'sea','steel')
    paved(box(209,108,268,138))
    # DSC 2629–34. The access is on the northern exterior, toward the
    # roadside trees. From the road the stairs are left of the basement.
    f=front(283,160,184,153,z)
    # The garage lies below the ground floor's narrow inset windows. The
    # wider windows above are split by concrete fins and short louvres.
    f.beam(25,1.34,.13,19.29,2.31,3.96,'clad')
    for col in range(8):
        u=16.69+col*2.37
        glass(f,u,2.54,.69,1.54,2.81,2,3,'smoke','post',.064)
        for h in (.72,.91,1.1):f.beam(u,2.7,h,1.55,.14,.102,'zinc')
        if col in (1,2,4,7):f.ac(u,.77,2.71)
    for j in range(5):
        u=17.51+4.32*j
        f.beam(u-2.16,1.12,3.94,.43,2.69,14.59,'clad')
        for i in range(4):
            h=4.01+3.63*i
            glass(f,u,1.31,h+.28,3.85,2.94,4,3,'mirror','post',.067)
            f.beam(u,1.62,h,4.31,1.95,.29,'clad')
            for k in range(4):
                f.beam(u,2.14,h+.31+.17*k,3.88,.26,.11,'bark27')
            if j in (1,3):
                f.ac(u-1.16,h+.4,2.22)
            if i==3 and j<3:
                for k in range(6):f.beam(u-1.79+k*.72,2.44,14.99,.14,3.36,.19,'post')
    f.beam(10,1.1,-1.11,10.8,2.72,19.69,'clad')
    f.beam(10,2.58,.43,9.64,.16,17.09,'reveal')
    for i in range(4):
        h=4.42+i*3.58
        glass(f,10,2.74,h,8.89,2.92,8,2,'smoke','post',.071)
        for j in (-2.86,0,2.86):
            f.beam(10+j,3.72,3.87+i*3.58,.86,.57,.12,'cream')
        f.beam(10,3.81,4.95+i*3.58,10.44,.073,.09,'zinc')
    for u in (4.94,15.06):f.beam(u,3.61,.13,.56,2.74,18.26,'clad')
    for i in range(4):
        f.beam(10,3.23,3.97+i*3.58,10.86,3.14,.33,'clad')
        f.rail(4.79,15.21,4.69,4.31+i*3.58,7)
    for j in range(8):f.beam(5.25+j*1.36,2,18.57,.31,6.78,.32,'clad')
    f.beam(10,5.41,18.44,10.24,.36,.57,'clad')
    f.beam(10,6.83,-2.43,8.4,9.23,3.06,'stone')
    glass(f,10,2.86,.64,6.48,3.19,6,2,'smoke','alum')
    landing(f,10,11.44,7.89,.63,.42,15)
    # Slotted white wall wrapping a planted terrace next to the stair.
    planter(f,-2.18,6.97,15.78,10.24,.66)
    f.beam(-2.18,12.39,-2.18,16,.66,1.09,'clad')
    f.beam(-2.18,12.39,.23,16,.66,.84,'clad')
    for u,l in [(-9.81,.74),(-1.15,5.1),(3.89,3.82)]:f.beam(u,12.39,-1.1,l,.66,1.35,'clad')
    for u,l in [(-6.56,4.86),(-.11,.77),(2.48,.37)]:
        f.beam(u,12.73,-1.14,l,.05,1.32,'smoke')
        for i in range(max(1,round(l*2))):crown(*f.pt(u-l*.32+i*.34,12.76,-.69),.27,.42,'leaf',6)
    legend(f,-1.29,12.78,.33,10.68,.68,'至和苑 · 文理楼')
    # Turn the retaining wall along the outside of the stair, as in DSC 2634.
    f.beam(5.74,15.12,-2.25,.46,5.5,3.38,'clad')
    for i in range(6):
        f.beam(5.745,12.64+i,-2.24,.48,.024,3.33,'lintel')
    for h in (-.7,.48):f.beam(5.753,15.29,h,.48,5.15,.021,'lintel')
    for i in range(12):
        crown(*f.pt(-9.18+i*1.26,11.96,1.44),.84,1.04,'leaf',7)
    for i in range(9):
        x,y,h=f.pt(-9+i*1.62,9.1,1.02)
        crown(x,y,h+1.05,1.45,1.32,'leaf',8)
    f.beam(16.72,6.81,-3.59,4.94,13.77,4.05,'stone')
    for i in range(9):
        crown(*f.pt(16.5,2+i*1.29,.68),1.41,.74,'olive',7)
    # Recess set into the cut, with cheek walls tapering toward the road.
    f.beam(25,1.12,-3.49,10.64,2.19,3.5,'dark')
    f.beam(25,2.41,-3.12,9.51,.44,2.84,'charcoal')
    for u in (19.87,30.13):
        f.beam(u,3,-3.58,.54,6.51,3.84,'concrete')
        face('stone',[f.pt(u,5.99,.24),f.pt(u,19,-1.46),f.pt(u,19,-3.68),f.pt(u,5.99,-3.68)])
        tube(f.pt(u,6,.24),f.pt(u,19,-1.46),.21,'concrete',6)
    # Return columns and a deep soffit frame the shadowed portal.
    for u in (20.39,29.61):
        f.beam(u,3.47,-3.03,.38,2.18,2.94,'ash')
    for k in range(4):f.beam(25,2.78,-.69+k*.17,9.56,.16,.079,'ash')
    for u in (21.75,25,28.25):f.beam(u,4.27,-.19,1.21,.33,.055,'cream')
    f.beam(25,2.83,-.15,10.97,5.76,.46,'stone')
    walk(f,25,2.55,18.95,9.92,-2.91,-1.81,'slate',False)
    for s in (-1,1):tube(f.pt(25+4.67*s,3,-2.84),f.pt(25+4.67*s,18.9,-1.74),.051,'flax',6)
    f.beam(32.41,3.06,-3.46,4.61,6.55,3.87,'concrete')
    planter(f,32.58,4.66,3.77,6.24,.37)
    paved(corners(f,-11,12.4,34,22))
    # Tall blade by the rear stair core.
    b=Front(242,157.61,z,pi)
    b.beam(0,.58,-1.46,4.22,4.12,26.94,'clad')
    b.beam(0,2.72,16.1,1.11,.21,7.48,'sea')
    punched(b,0,2.74,23.95,2,4)
    arch.footprint(c,19)
    arch.record('Zhihe',5,25.48)
    # East glass gallery on the design building and south entrance wall lettering.
    a=Front(151,-.84,.79)
    a.beam(-20,0,-.67,20.41,1.18,2.15,'stone')
    legend(a,-20,.64,.21,15,1.06,'艺术与设计学院','9e9e95','f6f4e5')
    hedge(131,1,19.4,1.15)
    for j in range(5):tree(118+j*5.8,8,3.63)

def laboratories():
    z=2.95
    for i,(y0,y1,x0,x1) in enumerate([(179,198,-266,-180),(226,246,-277,-175),(275,296,-278,-176),(323,344,-278,-181)]):
        g=box(x0,y0,x1,y1)
        envelope(g,z,4,3.94,'Lab',4.42,blank=24)
        for side,x in [(1,x1),(-1,x0)]:
            f=Front(x,(y0+y1)/2,z,pi/2*side)
            for k in range(4):
                f.beam(3.27,.14,1.53+k*3.94,8.97,.31,1.12,'mirror')
                for u in (.3,3.3,6.3):f.beam(u,.32,1.54+k*3.94,.09,.12,1.1,'clad')
            glass(f,-4.31,.69,.26,4.1,16.84,3,8,'mirror','alum')
            legend(f,3.42,.39,10.83,8.84,1.22,'至真苑 · 基础实验中心')
            f.rail(-8.6,8.6,0,16.72,9)
        for k in range(10):
            b=Front(x0+7.67+k*8.56,y0,z)
            b.beam(0,.64,.01,.35,1.22,16.38,'clad')
            if k%3==1:b.ac(.97,8.18,.56)
        if i:
            for x,l in [(-249,9.1),(-184,4.69)]:
                g2=box(x-l/2,previous,x+l/2,y0)
                block(g2,z+4.61,z+5.11,'clad','stone',True)
                wall(g2,z+5.11,z+8.13,'Study',1,16)
                block(arch.grow(g2,.19),z+8.13,z+8.53,'salt','roof',True)
                for y in (previous+1.52,y0-1.52):bar(x,y,z-1.78,l-.36,.54,6.42,'clad')
                arch.footprint(g2,8.54)
            hedge(-213,previous+5.13,37,1.75)
        register(g,'Lab '+str(i+1),4,16.8)
        previous=y1
    f=Front(-220,179,z)
    paved(corners(f,-8.37,0,8.37,17.2),'#c3c1b8')
    for s in (-1,1):
        planter(f,s*23,5.14,29.12,7.12,.25)
        for k in range(4):tree(-220+s*(14.7+6.5*k),165,3.53)
    for y in range(187,352,12):tree(-155,y,3.96)


def workshops():
    # The western workshops step east as the campus narrows in the south.
    for index in range(1,11):
        key=467733224+index
        tags,g=w.buildings[key]
        g=g.simplify(.77)
        x0,y0,x1,y1=g.bounds
        z=w.ground(*g.centroid.coords[0])
        n=2 if index in (1,2,3,5,7,8,9,10) else 4
        h=envelope(g,z,n,4.49,'Study',5.76,blank=11)
        register(g,'Workshop %02d'%index,n,h+.57)
        f,l=max([(edge,l) for edge,l in along(g,z) if edge.b>.9],key=lambda e:e[1])
        u=min(24,l*.83)
        # Deep reveal, broad cantilever and open columns in front of nos. 1–5.
        if index<=5:
            depth=5.8 if index==5 else 3.19
            f.beam(0,depth*.5,h-.51,u+1.31,depth+1.32,1.07,'clad')
            f.beam(0,depth*.48,4.15,u+.75,depth+.82,.64,'clad')
            for j in range(5):
                f.beam((j/4-.5)*u,depth-.21,-1.45,.67,.88,5.62,'clad')
            f.rail(-u/2,u/2,depth+.28,4.78,12)
            glass(f,0,.61,4.76,u-.64,h-5.38,max(3,round(u/1.8)),2)
            f.beam(-u*.25,depth+.12,4.66,u*.5,.5,4.57,'clad')
            legend(f,-u*.25,depth+.47,5.72,u*.45,1.56,'工程实践中心')
            f.letters(-u*.25,depth+.48,8.08,2.17,.98,'%02d'%index,'charcoal')
            paved(corners(f,-u/2-1,0,u/2+1,depth+4.7))
        else:
            f.beam(0,1,.08,13.6,2.63,8.84,'clad')
            glass(f,0,2.39,.33,11.21,4.21,6,2,'smoke','edge')
            legend(f,0,2.45,5.09,11.12,1.71,'至行苑  %02d'%index)
            f.beam(0,3.11,4.55,13,3.59,.37,'clad')
        # Sawtooth roof lights and their glazed northern slopes.
        for x in range(math.ceil(x0)+6,math.floor(x1)-5,9):
            for y in range(math.ceil(y0)+4,math.floor(y1)-3,18):
                if not g.contains(box(x-3.6,y-3,x+3.6,y+3)):continue
                def roof(k,d,t):return (x+k*3.16,y+d,z+h+t)
                for k in (-1,1):face('eave',[roof(k,-2,0),roof(k,1.1,1.38),roof(k,1.6,0)])
                face('eave',[roof(-1,-2,0),roof(1,-2,0),roof(1,1.1,1.38),roof(-1,1.1,1.38)])
                face('mirror',[roof(-1,1.1,1.38),roof(1,1.1,1.38),roof(1,1.6,0),roof(-1,1.6,0)])
    for y in range(-261,-81,11):
        x=-472-.485*(y+261)
        if not w.street.contains(Point(x,y)):tree(x,y,3.12)

def administration():
    z=.38
    g=Polygon([(-355,-410),(-353,-390),(-316,-390),(-315,-399),(-285,-399),
               (-285,-391),(-269,-384),(-249,-392),(-249,-424),(-284,-423),(-285,-416),(-321,-416),(-321,-411)])
    envelope(g,z,5,3.85,'Office',3.86)
    register(g,'Zhiqin',5,20.35)
    for f,l in along(g,z):
        if l>=18:
            for j in range(round(l/4)):
                f.beam((j/round(l/4)-.5)*(l-.53),.42,.43,.29,.98,19.32,'lintel')
    f=Front(-301,-399,z,pi)
    portico(f,0,25.61,10.61,'至勤苑 · 行政中心')
    landing(f,0,2.85,16.74,.34,6.15,7)
    for s in (-1,1):
        for j in range(3):planter(f,16*s,6+6*j,3.41,4.81,.09)
        for j in range(4):tree(-301+24*s,-379+j*8,3.67)
    for k in range(3):
        x=-307+k*3.82
        tube((x,-372,-1.03),(x,-372,14.87+(k%2)*1.34),.116,'zinc',9,.069)
    paved(box(-334,-391,-273,-364))
    # The lakeside gallery follows a shallow arc, with three detached cross-links.
    def edge(i,d=0):
        t=i/24
        return -384+117*t,-420-31*t-12.8*math.sin(pi*t)+d
    arc=Polygon([edge(i) for i in range(25)]+[edge(i,14) for i in range(24,-1,-1)])
    block(arc,-1.62,.36,'slate','stone')
    wall(arc,.36,10.77,'Atrium',3,3.12)
    arch.parapet(arc,10.77,'clad')
    for i in range(24):
        a,b=edge(i),edge(i+1)
        f=front(*a,*b,0)
        for h in (.24,3.83,7.24,10.66):f.beam(0,.53,h,math.dist(a,b)+.07,1.33,.36,'clad')
        f.beam(-2.37,.27,.32,.18,.73,10.34,'alum')
    for i,y in [(7,-407),(14,-408),(20,-413)]:
        x,b=edge(i,11)
        link=box(x-2,b,x+2,y)
        block(link,4.21,4.65,'stone','clad',True)
        wall(link,4.65,7.78,'Atrium',1,2.74)
        cap(link,7.78,'clad')
        arch.footprint(link,7.78)
    arch.footprint(arc,11.36)

def academic():
    # The transverse bridge has two connected courtyards. Each branch reaches
    # the facade at one end and an opening in the gallery rail at the other.
    paved(box(-91,229,60,268),'#bbb9b1')
    z=1.58
    mesh.palette['terrace27']='dbc6ab'
    f=Front(-15.5,251,z)
    f.beam(0,0,4.27,150,5.94,.58,'bone')
    for sy in (-1,1):
        openings=[]
        for s in (-1,1):
            for offset in ([23,69] if sy==1 else [17,45]):
                dx=s*offset
                openings.append((dx-2.08,dx+2.08))
                # Link to the outer wings in the north, and central hall in the south.
                length=14.84 if sy==1 else 18.81
                a=Front(-15.5+dx,251+sy*2.97,z,pi if sy>0 else 0)
                a.beam(0,length/2,4.26,4.18,length,.59,'clad')
                for side in (-1,1):
                    e=Front(*a.pt(side*2.02,length/2,0),side*pi*.5)
                    e.beam(0,0,4.23,length,.23,1.41,'terrace27')
                    e.rail(-length/2,length/2,0,5.59,9)
                a.beam(0,length*.63,-1.44,.83,3.16,5.7,'clad')
                glass(a,0,length-.44,4.89,3.57,2.87,4,2,'inkglass','edge')
                a.beam(0,length-1.06,7.77,4.23,2.11,.17,'clad')
        left=-75
        for right,end in sorted(openings)+[(75,76)]:
            f.rail(left,right,-sy*2.83,5.59,max(1,round((right-left)/2)))
            f.beam((left+right)/2,-sy*2.89,4.21,right-left,.21,1.43,'terrace27')
            left=end
    for i in range(-9,10):
        if i==0:continue
        f.beam(i*8,0,-1.62,.87,4.79,5.9,'clad')
    # One suspended bell at the academic axis, spanning the open middle bay.
    f=Front(-15.5,251,z,pi)
    for u in (-7.55,7.55):
        for t in (-2.64,2.64):
            f.beam(u,t,-1.25,1.18,1.14,14.68,'darkstone')
            for k in range(1,10):f.beam(u,t,k*1.32,1.2,1.16,.035,'eave')
    f.beam(0,0,13.39,16.41,6.41,1.04,'darkstone')
    f.beam(0,0,13.34,13.75,5.23,.05,'clad')
    tube(f.pt(0,0,13.39),f.pt(0,0,10.37),.05,'steel',8)
    tube(f.pt(0,0,10.49),f.pt(0,0,9.81),.62,'darkstone',16,.78)
    tube(f.pt(0,0,9.81),f.pt(0,0,9.71),.83,'zinc',16)
    arch.footprint(box(-90.5,248,59.5,254),5.17)
    for s in (-1,1):
        for y in (275.5,312.6,351):
            e=Front(-15.5+s*98.3,y,2.51,s*pi/2)
            e.beam(0,.16,-1.61,13.73,.74,19.12,'bone')
            glass(e,-3.43,.63,.56,3.41,17.87,2,8,'mirror','zinc')
            for h in (2,8,14):punched(e,2.36,.56,h,4,4,.57)

def build():
    for key,make in [('Business',business),('Information',academies),('Wenli',humanities),
                  ('Labs',laboratories),('WestLabs',workshops),('Admin',administration),('Skywalk',academic)]:
        with section(key):make()
    return {467545635,432338085,467545633,467733236,1001927666,1001927667,
            *range(1001967267,1001967271),*range(467545616,467545620),*range(467733225,467733235)}

