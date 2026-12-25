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

def business(footprint=None):
    z=.12
    f=front(-392,-251,-302,-117,z)
    # Keep the original V33 court when rebuilding the archived model.
    # Lift the front coping clear of the two beams underneath it.
    coping = 1.13 if footprint is not None else 1.09
    if footprint is None:
        footprint=w.polys[467545635].simplify(.72).difference(corners(f,-15,-60,7,2))
    g=footprint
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
    f.beam(-4,-4.61,19.53,23.58,.93,coping,'clad')
    glass(f,-22,1.37,.29,12.6,18.72,6,8,'smoke','alum')
    for s in (-1,1):f.beam(-21.78+2.75*s,1.84,-.38,.41,1.12,4.35,'amber')
    f.beam(-21.78,1.86,3.88,5.93,1.12,.45,'amber')
    legend(f,-22,1.62,5.08,10.48,1.16,'至诚苑 · 经管楼','325181')
    paved(corners(f,-29,-32,10,9))
    for u in (-62,-47,-32,13,23,33,63):tree(*f.pt(u,7.66,0)[:2],3.43)
    register(g,'Zhicheng',4,20.62)

def humanities():
    import faculty32
    faculty32.wenli()
    # East glass gallery on the design building and south entrance wall lettering.
    a=Front(151,-.84,.79)
    a.beam(-20,0,-.67,20.41,1.18,2.15,'stone')
    legend(a,-20,.64,.21,15,1.06,'艺术与设计学院','9e9e95','f6f4e5')
    hedge(131,1,19.4,1.15)
    for j in range(5):tree(118+j*5.8,8,3.63)

def art_front():
    # u increases westwards, toward the corner in the road. The same frame
    # defines the finished stair nosings, court and basement terrain cut.
    return Front(98,95.39,1.72,pi+math.atan2(2.05,93.74))

def art_access():
    f=art_front()
    mesh.palette.update(artstone='d5d3ca',laths='a37853',artglass='71838a',artjoint='96988f')
    # DSC 2630–34. The upper gallery occupies the middle of the projecting
    # bays. A fine glazed strip separates each bay from the next one.
    f.beam(6.2,.61,.05,39.74,1.59,15.47,'artstone')
    import faculty32
    faculty32.art(f)
    for col in range(4):
        u=9+(col-2)*7.93
        for i in range(3):
            h=4.16+i*3.75
            if col==3 and i==2:continue
            glass(f,u,1.53,h+.16,6.93,3.24,6,2,'smoke' if col==2 else 'artglass','alum',.067)
            f.beam(u,2.35,h-.17,7.42,2.34,.27,'artstone')
            if col==2:
                f.rail(u-3.56,u+3.56,3.39,h+.1,6)
                for x in (-2,0,2):f.beam(u+x,2.39,h+3.52,.67,.62,.055,'ivory')
            else:
                for j in range(5):f.beam(u,2.23,h+.2+j*.152,7.31,.23,.099,'laths')
                if i==1 or col==0:f.ac(u+2.43,h+.27,2.25)
        if col==2:
            f.beam(u,2.04,11.86,6.84,.29,3.34,'ivory')
        if col==3:
            for j in range(10):f.beam(u-3.51+.78*j,2.14,15.22,.155,3.8,.216,'artstone')
            f.beam(u,3.99,15.51,7.99,.34,.57,'artstone')
        else:f.beam(u,2.06,15.51,7.99,3.96,.57,'artstone')
        b=u-3.97
        f.beam(b,2.07,.01,.91,3.93,16.08,'artstone')
        glass(f,b,4.106,4.17,.65,11.14,3,37,'frost','clad',.041)
        for j in (-.57,.57):f.beam(b+j,2.17,0,.21,4.12,16.12,'artstone')
    # Recessed strip of solar fins across the upper right bays.
    for u in (16.93,23.01):
        width=7.2 if u<20 else 4.37
        for j in range(10):
            f.beam(u+(j/9-.5)*width,2.64,14.9,.131,3.54,.15,'ash')
        f.beam(u,4.28,14.88,width+.41,.18,.22,'artstone')
    f.beam(22.92,.92,.11,6.24,2.49,15.41,'artstone')
    for i in range(3):
        h=4.12+3.74*i
        glass(f,23.12,2.25,h+.17,5.21,3.26,5,3,'artglass','alum',.08)
        for j in range(5):f.beam(23.12,2.52,h+.16+.17*j,5.41,.23,.106,'laths')
    for u in (20.83,25.85):f.beam(u,2.08,.23,.49,3.56,15.69,'artstone')
    # Portal under narrow ground-storey windows, with condensers at the sills.
    f.beam(19.36,2.03,.09,13.55,2.8,3.89,'artstone')
    for col in range(6):
        u=14.01+col*2.12
        glass(f,u,3.53,.55,1.26,3.03,2,2,'smoke','post',.065)
        for h in (.56,.76,.96):f.beam(u,3.7,h,1.32,.165,.083,'zinc')
        if col in (0,1,3,5):f.ac(u,.26,3.72)
    f.beam(9,2,.59,7.19,1.1,3.48,'reveal')
    glass(f,9,2.66,.66,5.99,3.16,6,2,'spandrel','post')
    f.beam(9,4.99,-2.07,6.2,5.31,2.71,'step')
    # One open flight and a single outer handrail, with a planted cheek.
    stair(f,9,7.64,5.72,-1.84,2.48,15,'pavers',False)
    for i in range(16):
        f.beam(9,7.64+i*.38,.639-2.48*i/15,5.71,.063,.021,'artjoint')
        if not i%3:f.beam(11.73,7.64+i*.38,.54-2.48*i/15,.086,.086,1.16,'alum')
    for dh in (.34,.69,1.06):
        tube(f.pt(11.73,7.64,.64+dh),f.pt(11.73,13.34,-1.84+dh),.048,'alum',7)
    f.rail(11.69,11.78,3.56,.68,1)
    for v in (4.91,6.26):f.beam(11.73,v,.64,.084,.083,1.11,'alum')
    for dh in (.34,.69,1.06):
        f.beam(11.73,5.58,.64+dh,.086,4.12,.081,'alum')
    # A gently curving tiled retaining wall, with real recesses through the
    # return, square openings and long horizontal slot under the lettering.
    f.beam(-1.76,6.32,-2.13,15.36,8.17,2.98,'leaf')
    planter(f,-1.76,6.37,15.23,8.13,.84,False)
    def bend(u):return 10.9+.012*(u+8)**2
    def panel(a,b,low,top):
        p=[f.pt(u,bend(u)+d,0)[:2] for u,d in [(a,0),(b,0),(b,.43),(a,.43)]]
        block(Polygon(p),f.z+low,f.z+top,'artstone','clad',True)
    bays=[-9.5,-8.54,-6.78,-5.41,-4.97,-3.28,.25,3.42,4.49,5.01,5.76,6.12]
    for j,(a,b) in enumerate(zip(bays,bays[1:])):
        if j in (1,3,5,6,8):
            face('cypress',[f.pt(u,bend(u)-.24,h) for u,h in ((a,-1.37),(b,-1.37),(b,1),(a,1))])
        if j in (5,6):panel(a,b,-2.2,.374);panel(a,b,.82,1.72)
        elif j in (1,3,8):panel(a,b,-2.2,-.96);panel(a,b,.46 if j==1 else .72,1.72)
        else:panel(a,b,-2.2,1.72)
        f.beam(a,bend(a)+.435,-2.09,.024,.021,3.76,'artjoint')
        for h in (.89,1.61):
            tube(f.pt(a,bend(a)+.44,h),f.pt(b,bend(b)+.44,h),.014,'artjoint',5)
        crown(*f.pt(a,bend(a)-.49,1.61),1.19,1.01,'leaf',8)
    # Rotate signs to the chord of the curved face.
    plaque=Front(*f.pt(.07,bend(.07)+.586,0),pi+math.atan2(2.05,93.74)-math.atan(.194))
    legend(plaque,0,.041,1.136,6.46,.49,'藝術與設計學院','d5d3ca','423e38')
    legend(plaque,0,.04,.916,5.36,.204,'ART AND DESIGN INSTITUTE','d5d3ca','3e3c39')
    f.beam(5.96,8.29,-2.34,.357,10.56,4.06,'artstone')
    for i in range(14):
        crown(*f.pt(-8.52+i*1.06,9.46,2.09),1.39,1.84+(i%3)*.31,'leaf',8)
    for i in range(7):
        v=4.57+i*1.36
        crown(*f.pt(5.22,v,2.07),1.1,1.63,'leaf',8)
        f.beam(6.138,v,-2.12,.021,.039,3.85,'artjoint')
    # Sloping planted strip between the flight and garage.
    for i in range(12):
        h=.51-max(0,i-5)*.335
        f.beam(13.84,1.48+1.02*i,-3.63,3.81,1.02,h+3.63,'stone')
        f.beam(13.84,1.48+1.02*i,h,3.76,1.02,.18,'hedge')
        for j in range(3):crown(*f.pt(12.59+j*1.25,1.48+1.02*i,h+.32),.82,.65,'leaf' if j!=1 else 'lime',7)
    for i in range(4):crown(*f.pt(13.51,2.21+i*1.25,.69),1.67,.94,'olive',7)
    # Bright edge on the entry slab and a deep, shaded reveal.
    f.beam(19.75,.54,-3.63,8.25,1.46,3.67,'dark')
    f.beam(19.75,1.34,-3.18,7.7,.26,3.13,'charcoal')
    f.beam(19.75,2.35,-.12,9.01,4.82,.37,'step')
    for k in range(4):f.beam(19.75,1.72,-.89+k*.18,7.71,.15,.082,'reveal')
    for u in (15.74,23.76):
        f.beam(u,2.31,-3.67,.54,5.13,3.87,'concrete')
        f.beam(u,3.26,-3.49,.62,.73,3.52,'stone')
        # Close the exposed ends of the sloping retaining walls with
        # narrow stone caps returning flush with the outer apron.
        for v0,v1,h0,h1 in [(4.86,9.42,.2,-1.55),(9.42,13.04,-1.55,-1.81)]:
            for dx in (-.269,.269):
                face('stone',[f.pt(u+dx,v0,h0),f.pt(u+dx,v1,h1),
                              f.pt(u+dx,v1,-3.68),f.pt(u+dx,v0,-3.68)])
            face('concrete',[f.pt(u+sx*.269,v,h) for sx,v,h in [
                (-1,v0,h0),(1,v0,h0),(1,v1,h1),(-1,v1,h1)]])
        f.beam(u,13.04,-2.24,.54,.032,.43,'stone')
    f.beam(24.96,2.89,-3.53,2.19,5.84,3.94,'concrete')
    walk(f,19.75,1.41,9.42,7.78,-3.08,-1.794,'slate',False)
    for u in (16.08,23.42):tube(f.pt(u,1.54,-3.04),f.pt(u,9.39,-1.77),.044,'flax',6)
    # Return the apron to the same road grade across the full drive width.
    walk(f,19.75,9.42,13.04,7.78,-1.794,-1.82,'pavers',False)
    paved(corners(f,-10,10.46,26,14.25))
    for u,v in [(2,7.2),(13.32,6.42),(25.23,2.23)]:
        x,y,h=f.pt(u,v,.27)
        tube((x,y,h),(x,y,h+4.87),.19,'bark27',7)
        tube((x,y,h),(x,y,h+1.08),.202,'clad',7)
        crown(x,y,h+5.76,2.66,3.08,'leaf',9)
        for dx,dy in [(-1.37,-.83),(1.27,-.33),(-.37,1.23)]:
            crown(x+dx,y+dy,h+5.34+dy*.72,1.77,2.08,'fern',8)
    arch.footprint(corners(f,-10,.1,26,4),16)

def rear_laboratory(south,north,z):
    """A full four-storey block on the west side of each court."""
    from detail30 import doors
    x=-249
    width=9.1
    lot=box(x-width/2,south,x+width/2,north)
    # Match the long wings, including window pitch, floor bands and parapet.
    roof=envelope(lot,z,4,3.94,'Lab',4.42,blank=24)
    assert not lot.intersects(w.street), (lot.bounds,lot.intersection(w.street).area)
    register(lot,'West lab block '+str(south),4,roof+.57)
    exclusions.append(lot.buffer(3))
    # The lane ends in front of the laboratory, at a short paved entry.
    y={198:214.12,246:260.57,296:310.29}[south]
    f=Front(x+width/2,y,z,pi/2)
    paved(corners(f,-4.86,0,4.86,5.47),'#beb9af')
    f.beam(0,.34,-.18,5.06,.67,3.73,'clad')
    doors(f,0,.76,.38,4.22,4,2.88)
    f.beam(0,.97,3.37,5.26,2.26,.23,'clad')
    for j in range(3):
        f.beam(0,.84+.37*j,-.37,5.1,.39,.75-.132*j,'step')
    for k in (-1,1):
        f.beam(k*2.31,.89,.38,.31,.56,3.01,'clad')
    # Exposed outer corners cast shadows on the window ribbon.
    for k in (-1,1):
        g=Front(x+k*width/2,(south+north)/2,z,k*pi/2)
        for j in (-1,1):
            g.beam(j*((north-south)/2-.72),.31,.18,.35,.75,roof-.17,'clad')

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
            rear_laboratory(previous,y0,z)
            x,l=-184,4.69
            # Open ground passage. A single roof spans each driveway.
            # Keep the slab clear of both carriageways and the footpath.
            mid=(previous+y0)/2
            length=y0-previous
            f=Front(x,mid,z,pi/2)
            mesh.palette.update(labroof32='7a8083',labtrim32='dcdcd5',labpost32='e4e3dc')
            f.beam(0,0,4.42,length,l+.38,.41,'labtrim32')
            f.beam(0,0,4.83,length,l+.21,.095,'labroof32')
            for k in (-1,1):
                f.beam(0,k*(l/2+.16),4.25,length,.31,.91,'labtrim32')
                f.beam(0,k*(l/2+.16),5.16,length,.34,.075,'silver30')
                for j in range(1,6):
                    f.beam((j/6-.5)*length,k*(l/2+.321),4.43,.018,.023,.63,'trim')
            for r in (-1,1):
                yy=mid+r*length*.38
                for k in (-1,1):
                    xx=x+k*(l/2-.48)
                    foot=w.ground(xx,yy)-.26
                    bar(xx,yy,foot,.54,.62,z+4.43-foot,'labpost32')
                f.beam(yy-mid,0,4.16,.66,l,.27,'labtrim32')
            for r in (-1,1):
                f.beam(r*length*.225,0,4.35,.32,1.28,.079,'ivory')
            f.letters(0,l/2+.36,4.69,7.86,.605,'工程训练中心','wine')
            arch.footprint(box(x-l/2,previous,x+l/2,y0),5.24)
            hedge(-213,previous+5.13,37,1.75)
        register(g,'Lab '+str(i+1),4,16.8)
        previous=y1
    f=Front(-220,179,z)
    paved(corners(f,-8.37,0,8.37,17.2),'#c3c1b8')
    for s in (-1,1):
        planter(f,s*23,5.14,29.12,7.12,.25)
        for k in range(4):tree(-220+s*(14.7+6.5*k),165,3.53)
    for y in range(187,352,12):
        if w.street.distance(Point(-155,y))>1.9:tree(-155,y,3.96)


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

def pavilion_frame(f):
    # Centred 10.2 m square crown. Kerfs, alternating fluting and the pale
    # underside are modelled separately from the four full-height shafts.
    mesh.palette.update(basalt29='262631',vein29='65626a',recess29='383641',
                        bronze29='765238',edgeLED='bc9768',cream29='d7d4c8')
    # Keep the four stone piers exposed through the deck.
    f.beam(0,0,4.12,10.2,7.84,.73,'clad')
    for s in (-1,1):
        f.beam(0,4.51*s,4.12,7.84,1.18,.73,'clad')
        if s==1:
            f.beam(0,5.08,4.08,7.84,.22,1.61,'ivory')
            for i in range(-3,4):f.beam(i*1.266,5.03,5.65,.081,.073,.48,'iron29')
            for h in (5.84,6.06):f.beam(0,5.03,h,7.83,.077,.058,'iron29')
        for k in (-1,1):
            # The two north pier shoulders open directly onto the wide stair.
            # The south shoulders still guard the drop beside the crossbar.
            if k==1:
                f.beam(4.978*s,3.43,4.18,.223,.97,1.46,'ivory')
                f.beam(4.978*s,3.81,5.64,.081,.073,.48,'iron29')
                for h in (5.84,6.06):
                    f.beam(4.978*s,3.43,h,.077,.97,.058,'iron29')
            x,y=f.pt(s*4.51,k*4.51,0)[:2]
            assert w.street.distance(Point(x,y))>.71,(x,y)
            ground=w.ground(x,y)-f.z
            f.beam(s*4.51,k*4.51,ground-.41,1.18,1.18,13.57-ground,'basalt29')
    mesh.palette.update(roofglass30='90b4bc',bell30='45665c')
    for side in (-1,1):
        f.beam(side*2.81,0,13.15,4.58,10.2,1.37,'darkstone')
        f.beam(side*2.22,0,13.07,3.41,7.91,.085,'cream29')
        f.beam(side*.52,0,14.46,.067,10.2,.093,'alum')
    f.beam(0,0,14.22,1.04,10.17,.088,'roofglass30')
    for i in range(-4,5):f.beam(0,i*1.13,14.31,1.05,.058,.11,'steel')
    # Divided lintel and outline lights. The W/E kerf also continues
    # across the roof, without changing its square footprint.
    for side in range(4):
        g=Front(f.x,f.y,f.z,side*pi*.5)
        gap=.52 if side%2==0 else 0
        for k in (-1,1):
            for v,h,l,d,t,mat in [(5.111,13.14,5.1,.03,1.38,'basalt29'),(5.157,14.439,5.1,.032,.072,'edgeLED'),
                                   (5.149,13.145,3.97,.032,.074,'edgeLED')]:
                g.beam(k*(l+gap)/2,v,h,l-gap,d,t,mat)
        for j in range(-4,5):
            if j or not gap:g.beam(j*1.1,5.136,13.15,.021,.022,1.36,'vein29')
        for s in (-1,1):
            u=4.51*s
            for i in range(12):
                h=.07+i*1.089
                g.beam(u,5.105,h,1.18,.019,.023,'vein29')
                if i in (4,5):continue
                if i in (7,9,11):
                    # Relief medallion and short fluted panels.
                    def p(t,r):
                        a=t*pi/8
                        return g.pt(u+r*math.cos(a),5.122,h+.54+r*math.sin(a))
                    for a in range(16):
                        r=.45 if a%2 else .34
                        face('vein29',[p(a,.192),p(a,.44),p(a+1,r),p(a+1,.192)])
                else:
                    for j in range(-3,4):
                        a,b=(.139*j,.46) if (i+side)%2 else (.5,.127*j)
                        c,d=(.139*j,-.46) if (i+side)%2 else (-.5,.127*j)
                        tube(g.pt(u+a,5.115,h+.54+b),g.pt(u+c,5.115,h+.54+d),.013,'vein29',4)
            for k in (-1,1):
                g.beam(u+k*.559,5.143,5.61,.062,.042,7.59,'edgeLED')
    # The axial underside and hanging bell are visible in DSC 2613/17/18.
    f.beam(0,0,12.89,3.29,.37,.19,'alum')
    # Thin suspension and a near-cylindrical flared lip, as seen from the court.
    tube(f.pt(0,0,13.02),f.pt(0,0,12.84),1.71,'cream29',32)
    tube(f.pt(0,0,12.862),f.pt(0,0,12.815),1.27,'bronze29',28)
    tube(f.pt(0,0,12.83),f.pt(0,0,10.69),.045,'steel',8)
    for a,b,r,t,m in [(10.77,10.66,.34,.61,'bronze29'),(10.66,9.76,.61,.645,'bell30'),
                      (9.76,9.64,.645,.69,'bell30'),(9.64,9.58,.69,.69,'bronze29')]:
        tube(f.pt(0,0,a),f.pt(0,0,b),r,m,20,t)
    for h in (10.53,9.78):tube(f.pt(0,0,h),f.pt(0,0,h-.03),.628 if h>10 else .661,'bronze29',20)
    tube(f.pt(0,0,9.58),f.pt(0,0,9.565),.647,'reveal',20)
    tube(f.pt(0,0,9.59),f.pt(0,0,9.45),.083,'bronze29',10,.047)

def academic():
    from detail30 import strip
    from axis32 import CX,BELL,START,END,SOUTH_RAIL,NORTH_RAIL,LANDING,TOE,LOW
    paved(box(-91,229,60,268),'#bbb9b1')
    C=CX
    z=2.45
    mesh.palette.update(terrace27='dbc6ab',iron29='25252d',span30='e1dcca',
                        pier30='deddd6',stair30='a49d93',deck30='c1b7a9')
    f=Front(C,BELL,z)
    pavilion_frame(f)
    # The new gallery is an H. Exactly two full-length, straight runs.
    # End the crossbar flush with their inner edges, leaving three-way
    # openings with no parapets, double surfaces or posts across the deck.
    def parapet(g,left,right,v):
        length=right-left
        g.beam((left+right)/2,v,4.24,length,.225,1.4,'terrace27')
        g.beam((left+right)/2,v,5.64,length,.254,.061,'clad')
        n=max(1,round(length/1.61))
        for i in range(n+1):
            g.beam(left+length*i/n,v,5.67,.076,.073,.46,'iron29')
        for h in (5.87,6.09):g.beam((left+right)/2,v,h,length+.052,.077,.054,'iron29')
    # Share the tower centreline with both second-storey teaching galleries.
    inner=LOW-2.09
    arm=inner-5.10
    for s in (-1,1):
        x=C+s*LOW
        a=Front(x,BELL,z,pi/2)
        mid=(START+END)/2-BELL
        a.beam(mid,0,4.24,END-START,4.18,.61,'span30')
        a.beam(mid,0,4.85,END-START,3.9,.028,'deck30')
        parapet(a,SOUTH_RAIL-BELL,NORTH_RAIL-BELL,s*1.98)
        for lo,hi in [(SOUTH_RAIL-BELL,-2.87),(2.87,NORTH_RAIL-BELL)]:parapet(a,lo,hi,-s*1.98)
        for i in range(1,27):
            a.beam(i*(END-START)/27+START-BELL,0,4.878,.021,3.81,.007,'pebble30')
        for i in range(1,13):
            f.beam(s*(5.10+i*arm/13),0,4.878,.019,5.51,.007,'pebble30')
        f.beam(s*(5.10+arm/2),0,4.24,arm,5.94,.61,'span30')
        # The wearing surface runs right up to the longitudinal paving.
        f.beam(s*(5.10+(arm+.14)/2),0,4.85,arm+.14,5.64,.028,'deck30')
        for k in (-1,1):
            parapet(f,*sorted([s*(8.27 if k<0 else 5.1),s*(LOW-1.98)]),2.86*k)
        # The north edges of the landing were exposed between the cross bar
        # and the first stair cheek. Continue the same cap and both steel rails.
        landing_edge=Front(C+s*8.27,BELL,z,pi/2)
        parapet(landing_edge,2.86,LANDING-BELL+.19,0)
        for xx,yy in [(x,234.8),(x,241.1),(x,254.51),(x,BELL),(C+s*15.1,BELL)]:
            assert w.street.distance(Point(xx,yy))>.97,(xx,yy,w.street.distance(Point(xx,yy)))
            h=w.ground(xx,yy)-.38
            bar(xx,yy,h,.81,1.06,z+4.25-h,'pier30')
            bar(xx,yy,z+3.91,3.77,1.08,.34,'pier30')
        # Straight approach to the door on the south face of each red tower.
        b=Front(x,END,z)
        b.beam(0,-.96,4.24,4.18,1.92,.61,'span30')
        b.beam(0,-.96,4.85,3.9,1.92,.028,'deck30')
        for k in (-1,1):
            b.beam(1.98*k,-.71,4.24,.225,2.44,1.4,'terrace27')
            b.beam(1.98*k,-.71,5.66,.077,2.44,.065,'iron29')
        from detail30 import doors
        for k in (-1,1):
            b.beam(k*1.91,-1.814,4.84,.17,.34,3.27,'clad')
        doors(b,0,-1.77,4.878,3.58,4,3.09)
        b.beam(0,-1.24,8.05,4.52,1.56,.29,'clad')
        arch.footprint(box(x-2.09,START,x+2.09,END),5.17)
    arch.footprint(corners(f,-inner,-2.97,inner,2.97),5.17)
    # Free passage through the four bell piers. Recess the lights into the
    # underside and keep the only retaining wall behind the north stair.
    for u in (-2.54,2.54):
        for v in (-2.63,2.63):
            f.beam(u,v,4.051,.62,.22,.071,'cream29')
    b=Front(C,LANDING,2.51,pi)
    rise=z+4.85-b.z
    n=35
    run=.396
    width=16.18
    for s in (-1,1):
        b.beam(6.595*s,-1.065,rise-.61,2.99,2.13,.61,'landing30')
        # From x=3.92 to 5.10 the pavilion floor already meets the pier.
    for i in range(n):
        h=rise*(1-i/n)
        v=(i+.5)*run
        b.beam(0,v,-1,width,run,1+h,'stair30',False)
        b.beam(0,v+run*.45,h-.034,width,.052,.044,'stone')
        for s in (-1,1):
            b.beam(s*8.28,v,-1.28,.39,run,h+1.58,'portland30')
            b.beam(s*8.28,v,h+.301,.424,run,.068,'concrete')
    for s in (-1,1):
        side=Front(C+s*8.29,LANDING-1.49,b.z,s*pi/2)
        # The stair cheek and its low windows start beyond the clear passage.
        side.beam(4.99*s,.226,-.79,6.7,.16,1.32,'clad')
        glass(side,4.36*s,.334,.51,5.27,1.33,6,1,'mist30','alum',.073)
        # Handrails beside the rising footways follow the actual bank.
        for i in range(20):
            y=BELL-9.78+i*(TOE-BELL+9.78)/19
            p=C+s*9.03,y,w.ground(C+s*9.03,y)
            tube(p,(*p[:2],p[2]+1.06),.046,'steel',6)
            if i:
                for h in (.35,.71,1.06):tube((*p[:2],p[2]+h),(*last[:2],last[2]+h),.042,'steel',6)
            last=p
        strip([(C+s*19.66,243.46),(C+s*7.2,243.46)],.19,.11)
    paved(box(C-10,BELL-6,C+10,TOE+4),'#b9afa2')
    # Shallow joints delineate the landing. Keep the foot of the stair free of curbs.
    for side in (-1,1):
        strip([(C+side*9.48,BELL-10.8),(C+side*9.48,TOE)],.18,.12)
        for i in range(1,6):
            f.beam(side*1.31*i,-4.53,4.853,.023,1.11,.013,'grout30')
    assert abs(w.ground(C,TOE)-b.z)<.025
    assert max(w.ground(C+s*LOW,y) for s in (-1,1) for y in (243.4,246.25,249))<z+4.24-4.6

def build():
    import teaching32,site32,colleges32
    colleges32.all_blocks()
    with section('SouthHall'):teaching32.south()
    with section('ClassEntry'):teaching32.outer()
    for side,label in [(-1,'WestLinks'),(1,'EastLinks')]:
        with section(label):teaching32.cross_links(side)
    with section('GateBank'):site32.outdoors()
    for key,make in [('Business',business),('Information',academies),('Wenli',humanities),('ArtEntry',art_access),
                  ('Labs',laboratories),('Admin',administration),('Skywalk',academic)]:
        with section(key):make()
    return {467545635,432338085,467545633,467733236,1001927666,1001927667,
            *range(1001967267,1001967271),*range(467545616,467545620),*range(467733225,467733235)}
