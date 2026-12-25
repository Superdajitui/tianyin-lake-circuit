"""Xuehai teaching group. X east, Y north. All heights relative to local courts."""
from detail30 import *
from axis32 import CX as C,LOW,HIGH,COURTS,SOUTH_LEVEL
Z=2.51
ROWS=(275.5,312.6,351)
def wings():
    for s in (-1,1):
        for i,y in enumerate(ROWS):
            # Set the middle wing back to leave room for the double-height loggia.
            a,b=sorted([C+s*30.21,C+s*(82.7 if i==1 else 98.3)])
            g=box(a,y-6.85,b,y+6.85)
            arch.base(g,Z,Z+.49)
            wall(g,Z+.49,Z+16.94,'Seminar',4,4.28)
            arch.facade_relief(g,Z+.49,Z+16.94,'Seminar',4)
            # A single return wraps the wall. Give the metal cap its own outward
            # drip edge, with no shared top surface against the roof membrane.
            h=Z+16.94
            inner=arch.grow(g,-.38)
            wall(g,h,h+.61,'porcelain')
            wall(inner,h,h+.61,'steel')
            cap(inner,h,'roof')
            lip=arch.grow(g,.073).difference(arch.grow(inner,-.063))
            block(lip,h+.61,h+.723,'silver30','portland30',True)
            for end in (-1,1):
                # Clear the stair towers and the full height links at both ends.
                for dx in (6.2,16.4):
                    x=a+dx if s==1 else b-dx
                    bar(x,y+end*6.1,h,.66,.42,.051,'steel')
                    for j in range(5):
                        bar(x+.113*(j-2),y+end*6.1,h+.051,.047,.413,.023,'silver30')
            arch.equipment(g,Z+16.94)
            arch.footprint(g,17.663)
    arch.record('East & west teaching halls',4,22.6)

DECK=4.90

def stair_tower(s,i,y):
    """DSC 2604/05 and 2617/18 show the red planes across the axis.
    The narrow pierced elevations look into the avenue. The bays behind
    them project beyond the long classroom ribbon on both ends.
    """
    mesh.palette.update(oxide32='c57760',cut32='934f40',stone32='dedbd3',
                        hallpane32='78888c',slit32='515d62',shade32='aaa89f')
    x=C+s*LOW
    inward=Front(x,y,Z,-s*pi/2)
    inward.beam(0,-.55,-.41,8.04,8.05,18.56,'stone32')
    inward.beam(0,3.89,1.46,8.28,1.98,16.76,'stone32')
    # Low recess, vertical ribbon and white end screens. Mirror the group
    # across the avenue, keeping the pierced cheeks on the approach.
    pier_sign=1 if i!=1 else -1
    for k in (-1,1):
        off=k*s*pier_sign
        if k==1:
            for j in range(4):
                lattice(inward,off*2.18,4.98,1.51+j*4.13,3.82,4.13,3,.385,.89,'stone32',.24)
        else:
            inward.beam(off*2.46,4.98,1.51,3.18,.24,16.52,'stone32')
            for h in (4.7,8.75,12.89,16.89):
                inward.beam(off*2.46,5.105,h,3.15,.018,.025,'shade32')
    glass(inward,-.312*s*pier_sign,5.02,1.55,1.18,16.75,1,14,'slit32','jamb30',.059)
    inward.beam(0,4.94,17.94,8.24,.38,.56,'stone32')
    inward.beam(0,4.2,.03,8.32,1.76,.21,'stone')
    inward.beam(0,3.55,.24,8.33,.2,1.23,'shade32')
    for k in (-1,1):
        facing=Front(x,y,Z,pi if k>0 else 0)
        a=s*k       # positive u toward the centre on the east tower's north face
        glass(facing,0,4.26,.2,9.68,17.91,8,14,'hallpane32','jamb30',.074)
        facing.beam(-a*.79,4.52,-.43,7.36,.291,11.85,'oxide32')
        lattice(facing,-a*.79,4.52,11.42,7.36,4.07,4,.394,.91,'oxide32',.291)
        for h in (2.9,6,9,10.71,11.4,15.48):
            facing.beam(-a*.79,4.673,h,7.36,.024,.026,'cut32')
        if k>0 and i==2 and s<0:
            facing.letters(-a*.76,4.691,9.88,3.02,.62,'学海苑','gunmetal30')
            facing.letters(-a*.76,4.69,9.09,4.48,.53,'公共教学组团','gunmetal30')
        facing.beam(0,4.36,18.04,10.11,.57,.42,'stone32')
        for u in (4.96*a,-4.96*a):
            facing.beam(u,4.26,1.4,.36,.65,20.25,'stone32')
        facing.beam(-a*1.07,4.24,18.45,.44,.49,3.06,'stone32')
        facing.beam(0,4.31,21.4,10.95,.6,.55,'stone32')
        # Projecting white return beside each stair. On the side seen from
        # the bell the ends of the galleries have open rails and deep reveals.
        ret=Front(C+s*33.77,y,Z,pi if k>0 else 0)
        if i==0 and k==-1:
            for j in range(4):
                h=.34+4.17*j
                ret.beam(0,7.96,h,6.11,2.72,.32,'stone32')
                ret.rail(-2.87,2.87,9.19,h+.32,5)
            ret.beam(0,7.96,16.92,6.12,2.76,.52,'clad')
            for u in (-2.96,2.96):ret.beam(u,8.04,.03,.27,2.63,17.15,'clad')
        else:
            ret.beam(0,7.15,2.76,6.73,1.42,14.68,'stone32')
            for h in (3.09,9.91,10.36,15.77,16.23):
                ret.beam(0,7.869,h,6.68,.025,.027,'shade32')
            glass(ret,0,7.58,.19,6.71,2.54,5,2,'hallpane32','jamb30',.064)
            ret.beam(0,7.47,17.44,6.96,1.07,.19,'clad')
            g=Front(C+s*30.4,y+k*6.27,Z,-s*pi/2)
            g.beam(0,.01,2.74,3.13,.19,14.71,'stone32')
            glass(g,0,.136,.19,3.08,2.54,2,2,'hallpane32','jamb30',.064)
        # Two levels of projecting vertical sunshades in DSC 2610/11.
        length=42.0 if i==1 else 57.6
        ribbon=Front(C+s*(37.33+length/2),y,Z,pi if k>0 else 0)
        for h in (4.34,8.49,12.62):
            ribbon.beam(0,7.23,h,length,.88,.19,'stone32')
        n=round(length/1.47)
        for j in range(n+1):
            ribbon.beam(length*(j/n-.5),7.65,4.25,.089,.165,8.72,'clad')
            if j%7==1:ribbon.ac(length*((j+.46)/n-.5),8.72 if j%2 else 4.58,7.03)
    # Deep roof opening with a band of slats set in a solid cantilever.
    inward.beam(0,0,18.12,8.83,10.16,.26,'shade32')
    for k in (-1,1):
        inward.beam(0,4.91*k,21.4,8.42,.56,.55,'stone32')
        inward.beam(-s*pier_sign*.93,k*4.9,18.42,6.46,.39,2.99,'stone32')
        inward.beam(k*3.56,0,21.47,1.39,9.36,.39,'stone32')
    for j in range(12):
        inward.beam(0,(j-5.5)*.788,21.58,5.81,.213,.21,'silver30')
    arch.footprint(box(x-5.13,y-4.66,x+5.13,y+4.66),21.95)

def cores():
    for s in (-1,1):
        for i,y in enumerate(ROWS):
            stair_tower(s,i,y)
            u=C+s*15.95
            bar(u,y,Z-.26,3.54,11.77,.57,'stone')
            hedge(u,y,3.16,11.71,1.05)
            light(C+s*11.85,y+.8,0,True,5.6)
        for j,(beg,end) in enumerate(COURTS):
            y=(beg+end)/2
            # The paved promenade is the second floor of this entrance.
            # Narrow, bright entrance pavilion between A/B and B/C.
            f=Front(C+s*28.6,y,Z,-s*pi/2)
            width=end-beg-.52
            f.beam(0,3.03,-.16,width,10.9,.67,'stone')
            f.beam(0,2.87,4.42,width,10.15,.397,'clad')
            for k in (-1,1):
                f.beam(k*(width/2-.5),2.25,.43,.88,8.73,4.08,'clad')
                f.beam(k*5.24,3.42,.39,.63,10.12,4.18,'clad')
                glass(f,k*(width/4+2.44),5.28,.54,width/2-5.39,3.86,4,3,'hallpane32','alum')
                planter(f,k*7.32,7.38,3.23,2.16,.49)
            # Open centre. Double glazing on either side of the walk-through.
            for k in (-1,1):
                doors(f,k*3.54,5.54,.52,2.61,2,3.82)
                f.beam(k*2.19,5.54,.51,.128,.19,3.87,'silver30')
            glass(f,0,5.54,3.39,4.36,.97,4,1,'mist30','alum')
            f.beam(0,5.19,4.08,12.87,7.61,.61,'portland30')
            f.beam(0,8.31,4.69,12.88,1.37,.22,'clad')
            label=('西馆' if s<0 else '东馆')
            i= j if s<0 else 1-j
            legend(f,0,5.78,3.56,6.84,.62,'←  '+label+('A' if i==0 else 'B')+'      '+label+('B' if i==0 else 'C')+'  →','e2e4e3','203f66')
            stair(f,0,8.48,9.78,0,.51,3,'step',False)
            walk(f,-5.94,8.5,14.88,1.74,.515,.019,'concrete',True)
            for k in (-1,1):
                hedge(*f.pt(k*10.26,11.33,0)[:2],1.88,2.66,.82)
            paved(corners(f,-width/2,-14,width/2,15))
            arch.footprint(corners(f,-width/2,-2,width/2,9),5.94)
            # Paving ends at the lawns, well short of the outdoor steps.
            for jx in (46,61,69):tree(C+s*jx,y+(-5 if jx%2 else 5),3.63)


def outer():
    # The street portico remains two storeys deep in front of the four-storey spine.
    for s in (-1,1):
        f=Front(C+s*82.7,312.6,Z,s*pi/2)
        # Keep approach sight lines open all the way to the transverse road.
        exclusions.append(corners(f,-9,12,9,35))
        paved(corners(f,-31,8.1,31,26.7),'#b9b7ad')
        paved(corners(f,-15,0,15,11.1))
        f.beam(0,.72,-.57,27.39,2.22,19.08,'portland30')
        for k in (-1,1):
            u=k*9.96
            for j in range(4):
                lattice(f,u,2.08,1.19+4.29*j,6.95,4.29,3,.47,1.07,'portland30',.38)
            glass(f,k*5.74,2.23,2.24,1.12,13.88,1,10,'mist30','jamb30',.069)
            f.beam(k*9.87,1.25,18.49,6.87,2.59,.62,'clad')
            f.rail(k*5.1-1.62,k*5.1+1.62,2.18,18.48,3)
            doors(f,k*7.8,2.68,.93,5.65,4,3.99)
        f.beam(0,1.49,-.72,8.35,4.43,24.32,'clad')
        # Deep slit and continuous projecting shaft up to the roof vent.
        glass(f,0,3.83,6.61,1.45,13.45,1,11,'mist30','jamb30',.08)
        f.beam(0,3.76,20.31,1.51,.2,2.59,'reveal')
        for j in range(5):f.beam(0,3.99,20.37+j*.51,1.56,.41,.144,'alum')
        for j in (9.24,13.35,17.56,21.55,22.79):f.beam(0,3.723,j,8.35,.03,.027,'trim')
        f.beam(0,3.89,2.28,8.3,1,4.31,'portland30')
        f.beam(0,3.8,1,8.23,.31,1.28,'concrete')
        for k in (-1,1):
            # Recessed return by body of front wing and exposed corner glazing.
            u=k*(22.36+s*k*.32)
            f.beam(u,4.43,-.68,17.82,2.28,10.87,'clad')
            for i in range(4):
                b=u+(i-1.5)*4.34
                f.beam(b-2.14,5.74,-.4,.36,.58,10.57,'portland30')
                for j in range(2):
                    glass(f,b,5.67,1.77+j*4.23,3.89,2.95,3,4,'bay30' if (j+i)%2 else 'mirror','alum',.069)
                    if i in (0,3):f.ac(b+1.17,.77+j*4.23,5.84)
            f.pipe(u-2.19,.05,10.1,6.12)
            f.beam(u,5.57,9.02,17.85,1.12,1.18,'clad')
        # Two-level white portico. Independent structure, no facade across the void.
        f.beam(0,5.39,9.18,37.4,8.45,.47,'clad')
        f.beam(0,9.31,9.08,37.47,.84,1.28,'portland30')
        f.beam(0,5.39,9.65,37.42,8.41,.09,'stone')
        for k in (-1,1):
            for u in (4.49,11.44,17.32):
                f.beam(k*u,9.47,-.31,.74,.91,10.93,'clad')
                f.beam(k*u,5.41,8.74,.51,7.54,.51,'portland30')
            f.pipe(k*11.4,.82,10.54,9.99)
            stair(f,k*7.92,10.05,6.57,.013,.91,6,'step',False)
            f.beam(k*11.42,11.15,-.18,.4,2.18,1.116,'pebble30')
            for i in range(6):f.beam(k*7.92,10.411+.38*i,.915-i*.91/6,6.56,.032,.024,'grout30')
        f.beam(0,5.9,-.57,37.46,8.31,1.50,'concrete')
        paved_band(f,0,6.43,36.95,7.24,.932,'landing30')
        toe=19.64 if s<0 else 21.65
        walk(f,0,10.05,toe,8.62,.932,.021,'landing30',False)
        for k in (-1,1):
            walk(f,k*4.35,10.05,toe,.21,1.027,.094,'clad',False)
        for i in range(1,13):
            f.beam(0,10.05+(toe-10.05)*i/13,.935-.911*i/13,8.49,.029,.011,'grout30')
        for i,y in enumerate((275.5,351)):
            e=Front(C+s*98.3,y,Z,s*pi/2)
            e.beam(0,.11,-1.12,13.73,.74,18.61,'clad')
            glass(e,-3.41,.59,.52,3.41,16.49,2,12,'mirror','silver30')
            for j in range(4):lattice(e,2.87,.66,1.1+j*4,5.73,3.98,3,.46,1.12)
            e.beam(-3.16,1.28,3.51,5.36,2.71,.49,'portland30')
            doors(e,-3.28,.91,.21,3.95,4,3.26)
            e.beam(-3.19,1.46,-.7,5.58,2.51,.91,'step')
            paved(corners(e,-7,.3,7,8.1))
        for k in (-1,1):
            for i in range(3):
                p=f.pt(k*(14.47+i*6.15),15.24,0)
                tree(*p[:2],4.12)
                tree(*f.pt(k*(13.86+i*6.34),24.46,0)[:2],3.67)
            light(*f.pt(k*9.26,17.81,0)[:2],0,False,5.16)
        register(corners(f,-30.2,-2,30.2,10),('East' if s==1 else 'West')+' loggia',4,23.6)

def south():
    z=1.58
    f=Front(C,229.45,z,pi)
    g=box(-68.1,211.25,37.1,229.45)
    arch.base(g,z,z+.45)
    wall(g,z+.45,z+19.5,'Seminar',5,4.2)
    arch.parapet(g,z+19.5,'ivory')
    # Recessed multi-storey hall: each floor has its own spandrel, narrow
    # window heads, projected sill and dark setback.
    f.beam(0,.4,.16,22.44,1.03,20.46,'reveal')
    for j in range(5):
        h=1.78+3.73*j
        glass(f,0,1.1,h,14.26,3.24,10,3,'mist30' if j else 'smoke','jamb30',.078)
        f.beam(0,1.5,h+3.03,14.7,1.31,.33,'gunmetal30')
        f.beam(0,2.18,h+3.27,14.63,.116,.19,'silver30')
        if j:f.rail(-7.1,7.1,1.72,h,12)
    f.beam(0,1.16,20.27,20.31,2.48,.66,'gunmetal30')
    doors(f,0,2.07,1.86,11.77,8,3.04)
    f.beam(0,2.22,4.96,14.12,2.66,.33,'sand30')
    f.beam(0,2.05,-.52,14.69,4.61,2.38,'landing30')
    stair(f,0,4.34,14.76,0,1.86,12,'tread30',False)
    for j in range(12):f.beam(0,4.7+.38*j,1.847-.155*j,14.81,.046,.029,'stone')
    for s in (-1,1):
        u=s*9.78
        f.beam(u,1.455,-.62,5.21,3.5,24.19,'clad')
        glass(f,u,3.36,9.72,.83,12.08,1,6,'smoke','alum')
        lattice(f,u,3.41,2.66,1.09,7.08,1,.556,1.65,'clad',.24,4)
        f.beam(u,2.86,21.35,3.92,4.43,.47,'gunmetal30')
        f.beam(u,2.83,21.89,3.69,4.1,4.91,'ice30')
        glass(f,u,4.94,21.75,3.87,5.31,3,5,'ice30','jamb30',.11)
        for k in (-1,1):
            side=Front(*f.pt(u+1.9*k,2.88,0),-k*pi/2)
            glass(side,0,.085,21.73,4.19,5.34,4,5,'ice30','jamb30',.105)
        f.beam(u,2.83,27,4.17,4.55,.18,'silver30')
        for k in (-1,1):f.beam(u+k*.65,2.86,27.18,.086,4.53,.072,'jamb30')
        f.beam(s*32.58,.45,-.69,40.18,1.01,4.6,'brick30')
        f.beam(s*32.58,.66,3.86,40.21,1.68,.5,'sand30')
        for j in range(10):
            x=s*(14.48+j*4)
            for k in range(5):
                h=.71+3.84*k
                glass(f,x,.98,h,3.77,2.97,3,2,'mist30' if (j+k)%4 else 'bay30','silver30',.069)
                if k>0 and (j+k)%3==1:f.ac(x+s*1.07,h-.42,1.13)
                if k:f.beam(x,.77,h+2.92,4.02,1.59,.27,'portland30')
            for dx in (-1.89,-.65,.65):f.beam(x+s*dx,1.22,4.19,.169,1.63,15.64,'clad')
            if j in (0,4,8):f.pipe(x+s*1.72,.1,19.7,1.73)
        for k in (-1,1):f.beam(s*LOW+k*2.41,1.97,.03,.65,3.64,9.52,'clad')
        f.beam(s*LOW,1.97,9.53,5.55,3.64,.69,'clad')
        # Centre the lintel, portal and sill on the same line as the inner walks.
        f.beam(s*LOW,1.79,SOUTH_LEVEL-z-.07,4.23,.62,3.88,'reveal')
        doors(f,s*LOW,2.18,SOUTH_LEVEL-z,4.18,4,3.68)
        planter(f,s*15.76,3.71,6.26,2.47,.34)
        for j in range(3):tree(*f.pt(s*(30+8*j),7.22,0)[:2],3.66)
    register(g,'Xuehai central hall',5,27.18)

def cross_links(s):
    """East hall has the open walk at its west end. Reflect about the axis for West."""
    mesh.palette.update(walk31='d3c5b0', coping31='eeede8', bridge31='e2e1dc',
                        seam31='a89e8e', tar31='777f85', hand31='394550', shadow31='455864')
    for start,stop in COURTS:
        length=stop-start
        mid=(start+stop)/2
        x=C+s*LOW
        f=Front(x,mid,Z,s*pi/2)
        # Carry the second-floor slab to the stair faces rather than leaving
        # an upper deck or a second glazed storey above the entrance.
        lo,hi=start-6.85+4.67,stop+6.85-4.67
        span=hi-lo
        top=DECK
        f.beam(0,0,4.39,span,5.78,.45,'bridge31')
        f.beam(0,0,4.84,span,5.77,top-4.84,'walk31')
        for j in range(1,19):
            f.beam((j/19-.5)*span,0,top,.023,5.64,.008,'seam31')
        for k in (-1,1):
            f.beam(0,k*2.79,top,span,.19,.19,'coping31')
            f.beam(0,k*2.79,top+.19,span,.094,.042,'hand31')
            f.beam(0,k*2.58,top,span,.091,.013,'seam31')
            for j in range(18):
                f.beam((j/17-.5)*(span-.44),k*2.79,top+.21,.065,.065,.94,'hand31')
            for dh in (.57,.87,1.14):
                f.beam(0,k*2.79,top+dh,span,.082,.071,'hand31')
            # Short parapet on the wider entrance canopy, below the main rail.
            f.beam(0,k*4.83-.02,4.81,length-.59,.21,.22,'bridge31')
            g=Front(x,lo if k>0 else hi,Z,pi if k>0 else 0)
            g.beam(0,.005,top-.04,5.55,.39,3.36,'bridge31')
            g.beam(0,.24,top,4.77,.18,3.03,'shadow31')
            doors(g,0,.36,top,4.23,4,2.88)
            g.beam(0,.62,top+3.2,5.83,1.58,.27,'coping31')
            for a in (-1,1):g.beam(a*2.57,.58,top,.19,1.15,3.25,'bridge31')
        arch.footprint(box(x-2.9,lo,x+2.9,hi),top)

        # Continuous full-height return against the outer lobby. The ground-level
        # door and upstairs galleries are recessed behind four structural rings.
        x=C+s*HIGH
        g=box(x-4.3,start,x+4.3,stop)
        arch.base(g,Z,Z+.49)
        block(g,Z+.49,Z+16.91,'shadow31','tar31')
        f=Front(x,mid,Z,s*pi/2)
        for floor in range(4):
            h=.49+floor*4.105
            for k in (-1,1):
                faceframe=Front(x,mid,Z,k*s*pi/2)
                # The short portico in front of the building hides the lower two outer bays.
                if k>0 and floor<2:continue
                glass(faceframe,0,4.36,h+.35,length-.38,3.31,18,3,
                      'bay30' if floor%2 else 'mist30','silver30',.076)
                faceframe.beam(0,4.51,h-.055,length,.56,.51,'bridge31')
                faceframe.beam(0,4.51,h+3.61,length,.56,.43,'bridge31')
                for i in range(7):
                    faceframe.beam((i/6-.5)*(length-.39),4.58,h,.28,.71,4.105,'bridge31')
                if floor==0:doors(faceframe,0,4.71,h,5.92,4,3.55)
            f.beam(0,0,h-.08,length,8.83,.19,'bridge31')
        f.beam(0,0,16.91,length,9.16,.21,'bridge31')
        f.beam(0,0,17.12,length,8.88,.079,'tar31')
        for k in (-1,1):
            f.beam(0,k*4.44,17.12,length,.26,.54,'bridge31')
            f.beam(0,k*4.45,17.66,length,.33,.081,'coping31')
            f.beam(k*(length/2-.15),0,17.12,.3,8.64,.54,'bridge31')
            f.beam(0,k*4.08,17.2,length,.124,.02,'hand31')
            f.pipe(k*(length/2-1),.1,17.03,-4.96)
        for j in range(1,8):
            f.beam((j/8-.5)*length,0,17.199,.032,8.2,.014,'zinc')
        arch.footprint(g,17.74)
    arch.record('East halls' if s>0 else 'West halls',4,17.74)

