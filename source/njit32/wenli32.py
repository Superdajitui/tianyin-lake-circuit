"""Wenli. Matching the splay in the north-up plan to the two opposing drone views."""
from detail30 import *
mesh.palette.update(wall31='c9c9c2',wnRib='d7d6cd',wnInner='4d5c64',wnBand='939088',
                    wnOxide='ab7b55',wnCement='cbccc7',wnGutter='696b69',wnFin='e8e6dd',
                    wnSign='98493d',wnSmoke='627580',wnBlue31='657e96',wnBrick='9faeaf')
def utility(f,u,v,h,n=3):
    # Paired ducts with a dark joint and individual square cowls.
    f.beam(u,v,h,n*1.06+.39,1.86,.29,'wnBand')
    for j in range(n):
        a=u+(j-(n-1)/2)*1.06
        t=1.54+(.61 if j==0 else .094*(j%2))
        f.beam(a,v,h+.29,.86,1.16,t,'wnFin')
        f.beam(a,v,h+t+.29,.72,1.08,.21,'wnGutter')
        f.beam(a,v,h+t+.5,.97,1.25,.094,'wnFin')

def vert(f,u,v,h,n,width=5.9):
    f.beam(u,v,-2,width,.64,h+2,'wnCement')
    f.beam(u,v+.27,h-.19,width+.15,.31,.27,'wnRib')
    for j in range(n):
        for k in range(5):
            x=u+(k-2)*(width/6)
            f.beam(x,v+.34,1.15+j*3.67,.463,.07,2.29,'wnInner')
            f.beam(x,v+.44,1.19+j*3.67,.34,.14,2.21,'mist30')
            f.beam(x,v+.51,2.78+j*3.67,.41,.058,.049,'silver30')
            f.beam(x,v+.47,1.13+j*3.67,.58,.44,.092,'wnGutter')

def clerestory(f,length,n,storeys,deep=False):
    bay=length/n
    for j in range(storeys):
        h=.38+3.67*j
        f.beam(0,.38,h+.1,length,.82,.38,'wnRib')
        f.beam(0,.74,h+.49,length,.135,.071,'wnBand')
        for i in range(n):
            u=bay*(i+.5-n/2)
            glass(f,u,.44,h+.64,bay-.38,2.79,6,3,'wnSmoke' if (i+j)%3 else 'mist30','jamb30',.068)
            if j and (i+2*j)%4<2:
                f.ac(u+bay*.26,h+.29,.87)
                f.beam(u+bay*.26,.89,h+.21,1.21,.99,.087,'wnRib')
            if not j:continue
            if deep:
                for k in range(4):f.beam(u,.89,h+.55+.19*k,bay-.59,.28,.104,'wnOxide')
            else:
                f.beam(u,.85,h+.47,bay-.58,.28,.197,'wnBand')
                f.rail(u-bay*.5+.27,u+bay*.5-.27,1.023,h+.37,6)
        f.beam(0,.47,h+3.51,length,.95,.17,'wnCement')
    for j in range(n+1):
        u=(j-n/2)*bay
        f.beam(u,.61,-1.37,.46,1.51,storeys*3.67+2.1,'wnRib')
        if j%3==1:f.pipe(u,-.21,storeys*3.67+.49,1.46)
        if deep and j%2==1:
            for k in range(storeys-1):
                v=.38+3.67*k
                glass(f,u,1.52,v+.44,.92,2.97,4,12,'wnBrick','wnCement',.031)
    f.beam(0,.31,storeys*3.67+.31,length+.43,1.85,.64,'wnRib')

def wings(z):
    north=Polygon([(183.12,153.42),(284.42,160.32),(280.75,145.69),(266.04,145.28),
                    (264.82,139.99),(211,135.51),(187.62,134.7),(183.12,135.1)])
    upper=Polygon([(183.12,153.42),(196.54,154.334),(197.06,149.99),(265.35,154.64),
                   (264.82,139.99),(211,135.51),(187.62,134.7),(183.12,135.1)])
    south=Polygon([(186.39,96.85),(269.31,84.24),(268.9,99.3),(257.46,100.52),
                   (257.05,105.81),(214.17,111.1),(186.39,113.68)])
    roof=envelope(north,z,4,3.67,'Class',3.96,blank=22)
    wall(upper,z+roof,z+18.73,'Faculty',1,4.1)
    arch.parapet(upper,z+18.73,'wnRib',.37,.81)
    arch.footprint(north,15.82)
    arch.footprint(upper,19.54)
    # Recessed bay band below the setback fifth storey, seen from the tree-lined north road.
    a=front(264.1,158.938,196.69,154.345,z)
    clerestory(a,67.57,9,4)
    a.beam(0,-1.97,15.17,67.11,3.66,.064,'wnBand')
    for i in range(10):
        u=(i-4.5)*6.63
        a.beam(u,-3.76,15.33,6.6,1.17,.44,'wnCement')
        a.beam(u,-3.87,18.12,6.64,1.12,.64,'wall31')
        glass(a,u,-3.94,15.96,5.23,2.09,5,2,'wnSmoke','jamb30',.067)
        a.beam(u+2.94,-3.85,15.26,.62,.97,3.21,'wnRib')
        a.beam(u,-3.41,18.62,6.65,.25,.36,'wnBand')
        if i%3:a.ac(u+1.72,15.43,-3.38)
    for u in (-31.55,31.55,-12.47,9.21):
        a.beam(u,-1.93,15.27,.119,3.66,.104,'wnGutter')
    vert(a,38.19,.05,19.4,5,8.27)
    vert(a,-36.24,.17,15.78,4,6.67)
    # Projecting low end at the east, visible from the east drive and the far side of the court.
    e=front(280.75,145.69,284.42,160.32,z)
    e.beam(0,.19,-1.4,15.26,.39,17.11,'wnCement')
    vert(e,.66,.32,15.68,4,9.82)
    f=front(266.04,145.28,280.75,145.69,z)
    f.beam(0,.12,-1.36,14.68,.56,5.33,'wnInner')
    glass(f,0,.62,4.01,14.69,11.23,12,6,'wnLight','alum',.083)
    for i in range(5):
        u=(i-2)*3.54
        f.beam(u,.79,.09,.53,1.06,15.44,'wnRib')
        if i in (1,2):f.beam(u+.89,.83,5.22,.39,.29,8.03,'wnSign')
    for h in (3.68,7.42,11.19,15.05):f.beam(0,.62,h,14.93,1.32,.31,'wnRib')
    f.beam(0,-.22,15.37,15.38,2.76,.29,'wnGutter')
    f=front(211,135.51,264.82,139.99,z)
    clerestory(f,53.64,7,5)
    # The south block has a largely closed end wall, with just the recessed vertical return.
    envelope(south,z,5,3.67,'Class',4.19,blank=23)
    arch.footprint(south,19.41)
    e=front(269.31,84.24,268.9,99.3,z)
    e.beam(0,.12,-1.83,15.12,.52,21.34,'wnCement')
    glass(e,2.34,.51,.17,1.29,18.71,1,10,'wnInner','jamb30',.064)
    for s in (-1,1):
        e.beam(2.37+1.11*s,.7,-.43,.91,1.35,19.88,'wnRib')
    e.beam(0,.68,18.96,15.29,1.61,.59,'wnRib')
    e.beam(-2.94,.48,16.11,1.58,.43,1.08,'wnBand')
    e=front(186.39,96.85,269.31,84.24,z)
    clerestory(e,82.49,10,5,True)
    e=front(257.05,105.81,214.17,111.1,z)
    clerestory(e,42.97,6,5,True)
    # Inter-wing open galleries run just east of the glazed lobby.
    for h in (4.15,7.83,11.5):
        f=Front(215.13,123.3,z,pi/2+.047)
        f.beam(0,0,h-.54,25.46,4.82,.54,'wnRib')
        f.beam(0,.04,h,25.33,4.73,.06,'wnBand')
        for k in (-1,1):
            f.rail(-12.43,12.43,2.31*k,h,19)
            for u in (-12.16,0,12.16):f.beam(u,1.97*k,h-.48,.51,.48,3.58,'wnCement')
    f.beam(0,0,14.93,25.49,5.1,.46,'wnFin')
    f.beam(0,0,15.39,25.17,4.69,.084,'wnGutter')
    for k in (-1,1):f.beam(0,1.97*k,-.92,.59,.57,4.56,'wnCement')
    # Rear face of the west marker, stair overrun and individual roof stacks.
    bar(194.55,110.15,z+14.82,9.66,7.54,7.71,'wnRib')
    bar(194.55,110.15,z+22.53,10.11,7.84,.32,'wnGutter')
    r=Front(191.17,112.29,z,pi/2)
    r.beam(0,.21,20.11,6.29,.72,10.51,'wnCement')
    glass(r,-.63,.71,22.98,4.81,7.39,4,5,'wnSmoke','jamb30',.12)
    r.beam(2.29,.81,20.45,1.41,1.84,10.99,'wnFin')
    r.beam(-.62,1.42,30.23,5.2,1.87,.48,'wnGutter')
    r.beam(0,1.24,22.54,6.61,2.29,.54,'wnRib')
    roofn=Front(229.06,145.17,z,.069)
    roofs=Front(226.86,98.24,z,-.144)
    for a,dx,dy,n in [(roofn,-27,1.1,2),(roofn,31,-3.49,3),(roofn,31.21,3.21,3),
                      (roofs,-23,1.21,2),(roofs,-17,2.12,2)]:
        utility(a,dx,dy,18.73,n)
    for a,L in [(roofn,52.4),(roofs,66.8)]:
        a.beam(0,0,18.77,L,.32,.11,'wnRib')
        for j in range(9):a.beam(L*(j/8-.5),0,18.73,.42,.79,.22,'wnBand')
    roofs.beam(-27.7,1.36,18.73,9.46,6.25,3.72,'wnCement')
    roofs.beam(-27.7,1.36,22.45,9.81,6.47,.28,'wnGutter')
    roofs.beam(24.3,-3.35,18.73,8.44,3.21,.51,'wnRib')
    roofn.beam(26.44,-.22,18.73,6.16,4.69,2.71,'wnRib')
    roofn.beam(26.44,-.22,21.44,6.31,4.91,.24,'wnBlue31')
    for i in range(8):roofn.beam(26.44+(i-3.5)*.786,-.21,21.68,.078,4.87,.085,'silver30')
    # Recessed vents and slotted windows on both ends of the high stair overrun.
    r=Front(187.7,115.54,z,pi)
    r.beam(0,.08,19.61,6.55,.42,11.03,'wnCement')
    glass(r,-2.02,.51,23.12,2.31,7.05,3,5,'wnSmoke','silver30',.082)
    for k in (0,1):
        r.beam(.52+k*.88,.41,20.27,.42,.4,8.81,'wnInner')
        for j in range(4):r.beam(.52+k*.88,.63,22.19+1.99*j,.43,.04,.07,'wnRib')
    # The belt of trees here is set back from the facade, toward the curved road.
    exclusions.append(box(182,156,282,175))
    for i in range(15):
        x=187.8+6.47*i
        y=164+(x-196)*.071+1.52*math.cos(i*2.31)
        if w.street.distance(Point(x,y))>2.1:tree(x,y,4.77+.59*math.cos(i*1.83),True)
    for i in range(8):
        x=200+9.74*i
        y=171.33+(x-196)*.057
        if w.street.distance(Point(x,y))>1.92:tree(x,y,3.74-.35*math.cos(i*1.47),True)
    # Canopy clusters frame, but do not cover, the two aerial sight-lines.
    for x,y,r in [(226,119,4),(232,128,4.9),(252,114,4.1),(264,118,5.6),
                  (269,130,4.7),(247,123,4.14),(278,109,4.46),(256,131,3.59),
                  (281,81,3.54),(240,81,3.41)]:
        if w.street.distance(Point(x,y))>1.02:tree(x,y,r)

