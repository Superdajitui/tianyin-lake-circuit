"""Four photographed elevations of the library, in walk order DSC 2688–2723."""
from nkit import *

ANGLE=math.radians(-33.25)
CX,CY=-181,4
# Side, clear stair width, offset from centre, depth of the top landing,
# going, width of intermediate landing. These are estimates from the photos.
FLIGHTS={'LibSW':(0,26,-1,7.1,.54,2.25),
         'LibNE':(2,18,0,5.92,.431,1.68),
         'LibNW':(3,14,-3,5.65,.397,1.83)}

def axis(j):
    return Front(CX,CY,w.ground(CX,CY),ANGLE+pi*.5*j)
def grade(bench):
    # Each forecourt is part of the height field, shared with the web orbit.
    for j,width,u,landing_depth,going,rest in FLIGHTS.values():
        f=axis(j)
        d=53 if j==3 else 48
        reach=d+landing_depth+going*32+rest
        bench(corners(f,u-width/2-3,d,u+width/2+3,reach+4),1.126,9)
    f=axis(1)
    bench(corners(f,-16,49,16,65),1.126,7)
    bench(corners(f,-17,69,17,85),.53,9)

def core():
    f=axis(0)
    z=f.z
    def rect(x,y,l,b):return corners(f,x-l/2,y-b/2,x+l/2,y+b/2)
    outer=rect(0,0,106,96)
    court=rect(-1,0,43,40)
    ring=outer.difference(court)
    arch.base(ring,z,z+.19)
    wall(ring,z+.19,z+5.16,'Atrium',1,4.2)
    block(arch.grow(ring,.87),z+5.16,z+5.51,'basalt',bottom=True)
    wall(ring,z+5.51,z+18.6,'Stacks',3,4.5)
    block(arch.grow(ring,.7),z+18.6,z+19.04,'graphite',bottom=True)
    upper=arch.grow(ring,-1.15)
    wall(upper,z+19.04,z+22.68,'Stacks',1,3.1)
    arch.parapet(upper,z+22.68,'graphite',.68,.96)
    for i in range(3):
        h=7.2+4.6*i
        f.beam(-1,0,h,43.04,5.5,.42,'zinc')
        wall(rect(-1,0,42.88,5.34),z+h+.44,z+h+3.59,'Atrium',1,4)
        f.beam(-1,0,h+3.6,43.1,5.62,.24,'steel')
    for s in (-1,1):
        for x in (-17,0,17):
            f.beam(x,s*32.5,22.72,13.6,5.95,.41,'basalt')
            f.beam(x,s*32.5,23.14,13.04,5.46,.32,'skylight')
            for k in range(-2,3):f.beam(x+k*2.4,s*32.5,23.49,.14,5.5,.13,'zinc')
        room=rect(s*38,0,11,19)
        wall(room,z+22.74,z+25.67,'Louvers',1,3)
        block(arch.grow(room,.39),z+25.67,z+26,'zinc')
        for k in range(4):
            f.beam(s*30,7.5-k*5,22.71,2.84,3.66,.9,'concrete')
            cap(rect(s*30,7.5-k*5,2.12,2.86),z+23.66,'steel')
    arch.footprint(ring,23.64)
    arch.record('Library courtyard',5,33.68)

def stairway(f,d,width,u,apron,going,rest):
    # Both flights have real horizontal treads, shadow lines on the risers,
    # and stepped granite cheeks. Nothing projects through the entry glazing.
    z=5.55
    toe=d+apron+32*going+rest
    f.beam(u,d+apron/2-.13,z-.55,width,apron+.26,.55,'graphite')
    f.beam(u,d+apron/2,z-.076,width-.4,apron,.08,'stone')
    for side in (-1,1):
        f.beam(u+side*(width/2-1.29),d+apron*.43,-.28,1.3,apron*.74,z-.26,'graphite')
        f.beam(u+side*(width/2+.47),d+apron/2,-.44,.99,apron,6.96,'graphite')
    for k in range(32):
        v=toe-k*going-(rest if k>=16 else 0)
        h=z*(k+1)/32
        f.beam(u,v-going/2,-.44,width,going,h+.44,'concrete',False)
        f.beam(u,v+.007,h-.058,width,.025,.036,'zinc')
        if k==15:f.beam(u,v-going-rest/2,-.44,width,rest,h+.44,'concrete')
        if k%4:continue
        for s in (-1,1):
            span=going*4+(rest if k==12 else 0)
            a=u+s*(width/2+.47)
            t=h+1.19
            f.beam(a,v-span/2,-.51,.97,span,t+.51,'graphite')
            f.beam(a,v-span/2,t,1.02,span,.07,'basalt')
            f.beam(a-.493*s,v-span*.5,t-.55,.04,.38,.15,'cream')
    for du in (-.48,0,.48):
        zz=w.ground(*f.pt(u+du*width,toe,0)[:2])
        assert abs(zz-f.z)<.085,(u,d,zz)
    paved(corners(f,u-width/2-2,d,u+width/2+2,toe+12),'#a9a8a3')
    paved(corners(f,u-width*.99,toe,u+width*.99,toe+6.1),'#b8b8ae')
    for s in [-1,1]:
        for v in (d+apron+.6,toe+1.3):lamp(f,u+s*(width/2+3.63),v)
        for i in range(8):
            x,y,_=f.pt(u+s*(width/2+6.45),d+5+i*(toe-d-4)/8,0)
            bar(x,y,w.ground(x,y)-.17,3,(toe-d-3)/8,1.2,'hedge',f.a,f.b)
        for i in range(3):
            tree(*f.pt(u+s*(width/2+10.2),d+7+i*6.6,0)[:2],3.1)
    arch.footprint(corners(f,u-width/2-1,d,u+width/2+1,toe),5.55)

def lamp(f,u,v):
    x,y,_=f.pt(u,v,0)
    h=w.ground(x,y)-f.z
    tube(f.pt(u,v,h-.1),f.pt(u,v,h+4.2),.11,'dark',7,.075)
    f.beam(u,v,h+.04,.54,.56,.28,'stone')
    for s in [-1,1]:
        t=u+.87*s
        tube(f.pt(u,v,h+3.82),f.pt(t,v,h+3.82),.07,'graphite',6)
        tube(f.pt(t,v,h+3.81),f.pt(t,v,h+4.54),.1,'cream',8,.39)
        tube(f.pt(t,v,h+4.54),f.pt(t,v,h+4.63),.48,'dark',10,.34)


def screenbox(f,u,d,h,width,height,depth,open_left=0):
    # Dark frame with a deep soffit, copper lattice and mullions.
    e=d+depth
    f.beam(u,d+depth/2,h,width,depth,height,'graphite')
    f.beam(u,e+.09,h+.73,width-1.28,.22,height-1.46,'reveal')
    if open_left:
        glass(f,u-width*.5+1+open_left*.5,e+.23,h+.83,open_left,height-1.68,3,4,'smoke','graphite')
    f.panel(u+open_left*.5,e+.25,h+.85,width-2-open_left,height-1.71,'screen')
    for k in range(9):
        f.beam(u+open_left*.5+(k/8-.5)*(width-2-open_left),e+.29,h+.84,.11,.21,height-1.66,'copper')
    for s in (-1,1):
        f.beam(u+s*(width/2-.41),e+.39,h,.82,1.18,height,'graphite')
    for ht in (h,h+height-.73):
        f.beam(u,e+.36,ht,width+.03,1.2,.73,'graphite')
    for i in (-2,-1,0,1,2):f.beam(u+i*width/6,e-1.53,h-.03,.2,.2,.045,'cream')

def glazed_entry(f,d,u,wid,level,red=False):
    glass(f,u,d+1.24,level,wid,4.45,14,6,'smoke','ash')
    for k in range(-2,3):
        a=u+k*wid*.179
        glass(f,a,d+1.68,level,wid*.173,3.21,2,1,'spandrel' if not red or k else 'claret','alum')
        f.beam(a,d+1.87,level+1.04,wid*.175,.1,.095,'copper')
        for s in (-1,1):f.beam(a+.15*s,d+1.91,level+.72,.048,.08,.69,'zinc')
    for i in (-1,1):
        f.beam(u+i*(wid/2+.64),d+1.81,level,1.21,3.73,5.74,'graphite')
    f.beam(u,d+2.44,level+4.52,wid+3.4,5.23,.53,'graphite')
    for k in range(-3,4):f.beam(u+k*wid/8,d+4.17,level+4.46,.35,.35,.07,'cream')

def exterior():
    mesh.palette.update(libstone='494d4e')
    for key,(j,width,u,depth,going,rest) in FLIGHTS.items():
        with section(key):
            f=axis(j)
            d=53 if j==3 else 48
            stairway(f,d,width,u,depth,going,rest)
            glazed_entry(f,d,u,min(width-1.6,21.51),5.55,j==2)
    with section('LibSE'):
        f=axis(1)
        # A low entrance under a tall curtain wall, then a shallow stepped
        # square on the lake side, not a fourth flight up to the stacks.
        glazed_entry(f,53,0,15.41,.16,True)
        f.beam(0,58.95,-.63,23.5,11.99,.79,'stone')
        for i in range(5):
            v=65.45+i
            f.beam(0,v,-1.34,23.5,1,1.36-.14*i,'concrete')
            f.beam(0,v+.507,-.054-.14*i,23.52,.03,.04,'zinc')
        for side in (-1,1):
            u=side*7.54
            f.beam(u,61.23,.157,.36,7.3,.02,'graphite')
            for i in range(5):f.beam(side*11.29,65.45+i,.033-.14*i,.49,1.02,.47,'graphite')
            for v in (62,76):
                lamp(f,side*12.72,v)
                tree(*f.pt(side*18.55,v,0)[:2],3.85)
        for v in (72.4,83.2):lamp(f,0,v)
        paved(corners(f,-14,53,14,97),'#aaa99f')
        for u in (-7,7):paved(corners(f,u-.34,70,u+.34,96),'#797976')
    with section('LibFronts'):
        for j in range(4):
            f=axis(j)
            r,d=(53,48) if j%2==0 else (48,53)
            f.beam(0,d+1.18,16.55,2*r+2,3.88,6.37,'libstone')
            for k in range(8):f.beam(0,d+3.14,16.59+.782*k,2*r+2,.057,.029,'dark')
            for k in range(-15,16):f.beam(k*3,d+3.146,16.56,.023,.059,6.32,'dark')
            f.rail(-r+.5,r-.5,d+2.66,22.91,round(r))
            if j in (0,2):
                # Both opposite facades show the hanging copper box on the
                # viewer's left. Fenestration differs above the two entries.
                screenbox(f,-39,d,15.88,24,8.05,8.2,3.75)
                # Narrow vertical lights in the stone return, under the deep soffit.
                f.beam(-47.64,d+2.1,5.21,8.51,1.67,10.5,'libstone')
                for h in (6.13,11.13):
                    glass(f,-47.7,d+2.99,h,.89,3.62,1,3,'smoke','graphite')
                f.beam(-37,d+2.19,15.3,29.6,1.46,.41,'libstone')
                f.rail(-51,-22.5,d+2.71,15.7,18)
                glass(f,-36,d+1.78,5.53,28.41,9.92,14,6,'smoke','ash')
                for ht in (5.38,10.21,14.71):f.beam(-36,d+1.9,ht,28.59,1.46,.61,'graphite')
                glass(f,0,d+1.13,10.62,29,5.93,15,4,'smoke','ash')
                for s in (-1,1):
                    f.beam(s*15,d+1.73,.08,2.39,3.76,16.55,'graphite')
                    f.beam(s*9.18,d+2.1,10.57,.89,4.28,6.05,'graphite')
                f.beam(37,d+1.33,4.94,29.99,2.75,12.07,'graphite')
                for ht in (5.68,10.41):glass(f,37,d+2.77,ht,26.81,3.92,13,3,'mirror','steel')
                if j==2:
                    for k in range(10):f.beam(37+(k-4.5)*2.4,d+3.79,10.39,.46,2.44,5.75,'graphite')
                if j==0:
                    # DSC 2690–92: the projecting reading room continues right of
                    # the slotted pier. Its upper window runs across the facade.
                    f.beam(37.28,d+2.77,12.37,31.74,5.89,10.52,'libstone')
                    glass(f,37.26,d+5.78,13.32,29.85,3.88,16,3,'mirror','steel')
                    f.beam(28.8,d+5.79,19.1,8.35,.13,.53,'reveal')
                    for k in range(6):
                        f.beam(35.1+k*2.8,d+5.79,18.84,.5,.13,2.93,'dark')
                    glass(f,17.86,d+6.92,.63,6.5,8.12,6,6,'smoke','ash')
                    glass(f,-20,d+3.32,16.83,9.04,6.11,6,4,'smoke','graphite')
                    for i in range(7):f.beam(-24.44+i*1.48,d+3.66,16.76,.43,1.93,6.21,'graphite')
                    f.beam(17.86,d+3.3,8.94,8.63,7.04,10.94,'libstone')
                    for x in (14.07,21.65):f.beam(x,d+3.45,.07,1.07,6.8,9.04,'libstone')
                    for i in range(9):f.beam(14.9+.74*i,d+6.87,15.62,.43,.24,3.4,'dark')
                else:
                    glass(f,-1.3,d+3.23,19.37,3.69,2.89,2,2,'smoke','ash')
                    for x in (-15.3,15.3):f.beam(x,d+3.19,19.27,23,.22,.5,'dark')
                x=0 if j==0 else -12.52
                f.letters(x,d+3.33,18.37,21.75,1.37,'文博苑·逸夫图书信息中心','ivory')
                f.sign(x,d+3.29,16.92,14.05,.75,'YIFU LIBRARY AND INFORMATION CENTER','494d4e')
            elif j==1:
                # DSC 2693–97: high lattice over the two-storey block on
                # the left, low screen on the right of the curtain wall.
                screenbox(f,-38.91,d,13.42,18.64,10.18,8.14,3.25)
                f.beam(-38.91,d+1.93,.05,18.58,4.52,10.11,'libstone')
                glass(f,-37.16,d+4.23,.43,12.28,3.98,10,3,'smoke','steel')
                glass(f,-34.13,d+4.23,5.66,5.15,3.41,4,3,'mirror','steel')
                glass(f,-44.57,d+4.23,5.66,.69,3.41,1,3,'smoke','graphite')
                glass(f,-38.99,d+2.84,10.21,15.2,3.11,12,2,'smoke','steel')
                screenbox(f,35,d,4.83,22.87,11.48,5.03)
                glass(f,-6,d+1.68,4.7,53.83,11.67,22,6,'mirror','smoke')
                for h in (4.78,16.34):f.beam(-6,d+2,h,54,3.88,.71,'graphite')
                for k in range(23):f.beam(-6+(k-11)*2.41,d+2.7,5.26,.58,2.2,11.17,'libstone')
                glass(f,-7.41,d+3.21,18.22,36.15,3.16,20,3,'mirror','steel')
                for k in range(21):f.beam(-25.49+k*1.8075,d+3.53,18.08,.45,1.04,3.44,'libstone')
                f.beam(-7.4,d+3.5,17.16,40,.9,.42,'zinc')
                for k in range(11):f.beam(13.4+k*2.89,d+3.206,18.05,.63,.27,3.5,'reveal')
                for u in (-24,15,30,40):f.beam(u,d+2.09,-1,1.32,2.64,5.91,'graphite')
            else:
                # The stair between two staggered projecting reading rooms.
                screenbox(f,-28.5,d,11.29,21.36,11.95,7.73)
                screenbox(f,15.8,d,6.52,19.77,12.56,10.58)
                for h in (6.52,11.47):
                    glass(f,34,d+1.66,h,25.11,4.3,12,3,'smoke','steel')
                    f.beam(34,d+1.92,h-.64,25.4,2.82,.64,'libstone')
                for x in (8.5,16.35,23.21):f.beam(x,d+7,-.61,1.16,1.37,7.16,'graphite')
                glass(f,-4.5,d+1.47,10.66,23.07,5.77,11,3,'smoke','steel')
                for i in range(11):f.beam(-16+i*1.69,d+3.25,18.13,.47,.35,3.51,'dark')
                glass(f,34,d+3.29,18.52,23,3.21,14,2,'smoke','eave')
                for i in range(15):f.beam(22.5+i*23/14,d+3.71,18.5,.26,1.33,3.3,'graphite')

