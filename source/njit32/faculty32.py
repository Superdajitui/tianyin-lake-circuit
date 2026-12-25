"""Surveyed west entrance of Wenli and north facade of the design school."""
from detail30 import *

def wenli():
    mesh.palette.update(wnTile='d4d4d0',wnJoint='b5b5ac',wnLouvre='b7916c',wnLight='93a7af',
                        wnBlue='245075',wnBlade='deded8',wnCanopy='646f73',wnStone='afada3')
    z=3.46
    from wenli32 import wings
    wings(z)
    # Glass hall is behind, rather than coplanar with, the single elevated crossing.
    hall=box(196.35,111.62,212.4,136.15)
    wall(hall,z-1.21,z+15.1,'reveal')
    arch.parapet(hall,z+15.1,'clad')
    b=Front(212.4,123.8,z,pi/2)
    glass(b,0,.23,.12,22.85,14.52,16,8,'mist30','alum')
    paved(box(210.5,110.9,268,136),'#91a367')
    paved(box(210.5,111.3,221,136),'#b6b19f')
    f=Front(188,124.5,z,-pi/2)
    glass(f,0,-8.02,.17,21.72,14.11,15,7,'bay30','jamb30',.108)
    doors(f,0,-7.46,.34,11.02,8,3.56)
    f.beam(0,-7.24,3.87,12.17,1.99,.37,'silver30')
    for s in (-1,1):
        f.beam(s*5.31,.28,-.61,.76,.92,10.19,'wnTile')
        f.beam(s*5.31,-3.95,8.71,.55,9.86,.59,'wnCanopy')
    f.beam(0,-1.73,9.19,23.96,7.74,.49,'wnTile')
    f.beam(0,-1.73,13.34,23.98,7.74,.72,'wnTile')
    f.beam(0,-1.68,9.68,23.61,7.32,3.66,'bay30')
    glass(f,0,2.11,9.73,23.19,3.55,17,3,'wnLight','gunmetal30',.077)
    f.beam(0,2.15,9.43,23.97,.17,.26,'silver30')
    f.beam(0,2.15,13.13,23.97,.21,.22,'silver30')
    f.beam(0,-2.39,-.68,20.87,11.88,1.02,'wnStone')
    stair(f,0,3.54,20.81,-.274,.614,5,'wnStone',False)
    register(hall,'Zhihe · Wenli court',5,15.8)
    # The north end has a mostly solid wall interrupted by three loggias.
    b=Front(183.12,144.31,z,-pi/2)
    b.beam(0,.09,-1.12,18.67,.53,20.48,'wnTile')
    for j in range(5):
        h=.37+3.67*j
        b.beam(0,.37,h,18.64,.033,.032,'wnJoint')
        if j>2:continue
        b.beam(3.48,.49,h,11.21,.27,3.33,'reveal')
        glass(b,3.48,.72,h+.37,10.43,2.88,8,2,'mist30','alum',.073)
        b.beam(3.48,1.2,h-.25,11.19,2.42,.34,'wnTile')
        b.rail(-2,8.95,2.26,h+.09,9)
        for u in (-2.2,9.1):b.beam(u,1.24,h-.11,.36,2.44,3.84,'wnTile')
        if j<2:b.beam(3.48,2.31,h+.06,11.27,.28,.79,'wnTile')
    b.beam(3.48,1.31,11.25,11.54,2.32,.58,'wnTile')
    for u in range(-8,10,3):b.beam(u,.369,11.84,.021,.029,7.48,'wnJoint')
    # Vertical marker, with an L-shaped glazed head and a narrow side slit.
    u=12.39
    f.beam(u-.44,.23,-1.16,5.96,6.72,31.78,'wnBlade')
    f.beam(u+2.99,-.47,-1.13,1.08,8.19,32.93,'wnBlade')
    f.beam(u-.43,3.75,-.79,5.98,.39,7.2,'wnBlade')
    for i in range(4):
        h=6.41+i*3.82
        lattice(f,u-.43,3.75,h,5.98,3.819,4,.366,.839,'wnBlade',.39)
    f.beam(u-.43,3.75,21.69,5.98,.39,5.7,'wnBlade')
    glass(f,u-.23,4,27.39,6.41,3.28,4,3,'mist30','gunmetal30',.085)
    glass(f,u-2.61,4.01,23.22,1.64,4.17,1,4,'mist30','gunmetal30',.08)
    for i in range(8):
        f.beam(u+2.94,3.698,1.36+i*3.33,.69,.27,2.55,'smoke')
        f.beam(u+2.94,3.84,2.61+i*3.33,.72,.062,.07,'zinc')
    f.beam(u+.03,.47,30.62,6.71,7.28,.27,'jamb30')
    for j,label in enumerate(('5F    外国语学院','4F    环境工程学院   马克思主义学院','3F    数理学院')):
        legend(f,u-.54,4.08,5.48-.59*j,5.01,.59,label,'eaebe8','334858')
    arch.footprint(corners(f,u-3.54,-4.61,u+3.55,4.16),31.8)
    f.beam(-18.98,5.12,-1.02,18.55,1.94,1.28,'wnTile')
    # Utility end, grilles above paired sashes and external condensers.
    b=Front(186.38,104.18,z,-pi/2)
    b.beam(0,.35,-1.37,15.69,.86,20.83,'wnTile')
    for j in range(5):
        h=1.44+j*3.49
        b.beam(0,.802,h-.43,15.72,.028,.042,'wnJoint')
        for i in range(3):
            x=-5.03+i*3.53
            glass(b,x,.91,h,1.68,1.62,2,2,'mist30','alum',.064)
            if j==4:
                for k in range(9):b.beam(x,1.04,h+.13+.18*k,1.78,.18,.076,'trim')
            elif j%2==0 and i==1:b.ac(x+.66,h-.69,.9)
    # Shallow sweep to the civil engineering portal, viewed from the parking aisle.
    c=Front(175.46,96.1,3.17,pi)
    def curve(i):return c.pt(-10.44+i*1.04,6.49*(1-i/10)**2,0)
    for i in range(10):
        a,p=curve(i),curve(i+1)
        high=13.63-8.96*(i/10)**.76
        end=13.63-8.96*((i+1)/10)**.76
        for off in (-.42,0):
            face('wnTile',[(x,y+off,z+h) for (x,y,z),h in [(a,-.83),(p,-.83),(p,end),(a,high)]])
        face('clad',[(x,y+off,z+h) for (x,y,z),h,off in [(a,high,0),(p,end,0),(p,end,-.42),(a,high,-.42)]])
        tube((a[0],a[1],a[2]+high),(p[0],p[1],p[2]+end),.068,'silver30',6)
    c.beam(4.18,-.23,-.92,14.84,2.52,5.39,'wnTile')
    doors(c,4.14,1.26,.453,11.67,8,3.54)
    c.beam(4.18,2.08,3.99,15.24,5.43,.62,'wnCanopy')
    c.letters(4.18,4.89,5.06,9.12,.87,'建筑工程学院','wnBlue')
    c.beam(4.18,2.13,-.81,14.77,4.06,1.27,'wnStone')
    stair(c,4.18,4.14,14.66,0,.46,3,'concrete',False)
    # Parking markings share the deck. Leave the axis and the crossing clear.
    paved(Polygon([(155,104),(162,96),(185,96),(198,114),(198,136),(184,154),(157,153)]),'#bdb6a5')
    for x in (161.78,176.38):
        for start,n in [(104.6,4),(133.31,6)]:
            for i in range(n):
                y=start+i*2.83
                strip([(x,y),(x+5.23,y)],.092,.03,'edge',0)
            strip([(x,start),(x,start+(n-1)*2.83)],.087,.03,'edge',0)
    for y in (113.21,132.57,141.7,150.11):
        tree(156.24,y,3.91)
    for y in (140.1,149.76):tree(172.5,y,3.67)
    for y in (137.3,144.2):
        for x in (165.51,168.24):bar(x,y,w.ground(x,y)-.14,.099,.12,2.65,'steel')
    bar(166.88,140.76,5.74,3.61,9.83,.13,'wnCanopy')
    for j in range(12):bar(166.88,136.26+.82*j,5.87,3.53,.075,.065,'alum')
    arch.record('Wenli entrance marker',5,31.8)


def art(f):
    # Projecting blue-grey volume, vertical glass block ribs and continuous
    # louvres continue around the adjacent teaching bays.
    mesh.palette.update(artBlue='637e8d',artEdge='87979e',artBlock='a6bbbe',artCap='dbdbd4')
    for i in range(7):
        u=-14.79-7.93*i
        f.beam(u,1.31,.06,7.93,2.84,15.51,'artstone')
        for j in range(4):
            h=.47+3.78*j
            glass(f,u,2.86,h+.08,7.07,3.18,6,3,'wnLight' if j==3 else 'mist30','alum',.07)
            f.beam(u,3.13,h-.17,7.65,1.74,.27,'clad')
            for k in range(5):f.beam(u,3.42,h+.16+k*.183,7.52,.156,.116,'laths')
            if j>0 and i>2:f.ac(u-2.45,h+.32,3.54)
        x=u-3.97
        f.beam(x,1.86,0,.91,4.16,15.95,'artstone')
        glass(f,x,4.02,4.11,.71,11.28,3,34,'artBlock','artCap',.036)
        for dx in (-.59,.59):f.beam(x+dx,2.23,.08,.241,3.89,16.01,'artCap')
        f.beam(u,2.02,15.51,7.97,4.02,.57,'artstone')
    f.beam(-22.86,3.51,-2.07,23.84,4.02,2.46,'wnJoint')
    f.beam(-22.86,3.51,.38,23.84,4.28,10.54,'artEdge')
    glass(f,-22.86,5.72,.48,23.72,10.29,16,7,'artBlue','gunmetal30',.077)
    for j in range(3):f.beam(-22.87,5.87,.45+3.41*j,23.88,.28,.29,'jamb30')
    ang=math.atan2(f.b,f.a)
    for s in (-1,1):
        g=Front(*f.pt(-22.86+s*11.95,4.48,0),ang+s*pi/2)
        glass(g,0,.056,.45,2.69,10.33,2,7,'artBlue','jamb30',.068)
    f.beam(-22.85,4.18,10.91,24.15,3.61,.19,'silver30')
    # The rightmost roof bays have an open row of short overhead blades.
    for u,length in [(-27.32,80.19),(19.38,13.24)]:
        f.beam(u,3.95,15.91,length,.35,.41,'artCap')
        for j in range(round(length/1.11)):
            f.beam(u-length/2+.61+j*1.11,3.94,16.28,.095,.15,.4,'alum')
        f.beam(u,3.95,16.64,length,.17,.15,'artCap')
    for i in (0,1,2,3):
        u=9+(i-2)*7.93-3.97
        for j in (4.13,7.91,11.69,15.47):f.beam(u,4.24,j,1.41,.19,.14,'artstone')
    for h in (4.41,8.16):
        f.beam(9,1.81,h,6.74,.31,2.86,'gunmetal30')
        for i in range(5):f.beam(6.11+i*1.45,2.01,h,.07,.14,2.72,'shade')
        f.beam(9,2.56,h+2.79,6.84,2.17,.22,'bone')
        for x in (6.92,9,11.08):f.beam(x,2.89,h+2.73,.44,.51,.078,'ivory')
    exclusions.append(box(88,116,116,150))
    # A low planted corner and the apron adjoining the curving roadway.
    paved(corners(f,-10,10.81,26,23.4),'#b6b4aa')
    strip([(69.21,115.1),(80.1,118.26),(94,121.93),(100.61,126.11),(106,132.6)],.28,.139)
    strip([(73,106.71),(73.47,107.71),(75,108.56),(78.19,109.52),(80.1,109.96)],.22,.127)
    for i in range(6):
        x=111.55+i*5.21
        y=108.34+.42*(i%2)
        tree(x,y,3.07)
    for i in range(4):tree(62.45+7.53*i,121.68+2.3*i,3.42)
    # Badge fixed tangent to the curve in the retaining wall.
    p=Front(*f.pt(-4.14,11.70,0),ang-.09)
    for r,d,m in [(.427,0,'wnBlue'),(.344,.03,'clad'),(.26,.062,'wnBlue')]:
        tube(p.pt(0,d,1.12),p.pt(0,d+.037,1.12),r,m,20)
    p.letters(0,.107,1.13,.35,.33,'艺','clad')
