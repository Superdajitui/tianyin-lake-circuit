"""Photo-guided external envelopes. Each landmark owns editable mesh groups."""
import math
from PIL import Image,ImageDraw
from shapely import Polygon,Point,box,union_all
import mesh,world as w,architecture as arch
from world import ground,polys
from cykit import Front,section,tube,pier,tile
from mesh import bar,face,block,cap,wall
from precinct import tree,light,hedge,exclusions
pi=math.pi
mesh.palette.update(coral='c05046',shadowred='813633',graphite='404952',alum='cad1d4',
    slate='566270',spandrel='3d6177',mirror='5f8799',frost='92aeb5',smoke='344e5c',
    edge='d3ddd9',ivory='eceadf',copper='b76249',sea='537c89',darkstone='465052',vitreous='387496',
    ribs='5c7792',shell='d3dce5',claret='943b3c',limestep='cfb387',screen='99473c',fin='d29c50')
def base_groups(library,academic,stadium):
    with section('Library'):library(True)
    with section('Xuehai'):academic(True)
    with section('Athletics'):stadium(True)

def glass(f,center,v,h,l,t,n,k,tint='mirror',edge='steel',width=.095):
    f.beam(center,v-.072,h,l,.14,t,tint)
    for j in range(n+1):f.beam(center+(j/n-.5)*l,v+.063,h,width,.14,t,edge)
    for j in range(k+1):f.beam(center,v+.049,h+j*t/k,l,.148,width,edge)

def stair(f,u,v,width,start,t,n,mat='stone',sides=True,rail='zinc'):
    # Local top landing at v. Inclined handrails follow the nosing line.
    for j in range(n):
        f.beam(u,v+(n-j-.5)*.38,start-.84,width,.38,.84+t*(j+1)/n,mat,False)
    if not sides:return
    for side in (-1,1):
        x=u+side*(width/2-.18)
        for i in range(0,n+1,3):
            h=start+t*(1-i/n)
            f.beam(x,v+.38*i,h-.12,.07,.08,1.17,rail)
        for dh in (.47,1.03):
            tube(f.pt(x,v,start+t+dh),f.pt(x,v+.38*n,start+dh),.054,rail,6)

def xuehai():
    exclusions.extend([box(-51,212,21,374),box(-52,122,20,160)])
    for s in (-1,1):
        z=ground(-15.5+s*62.4,313)
        x=-15.5+s*25.75
        for y in (275.5,312.6,351):
            for a,off,width in ((pi,6.98,8.47),(-s*pi/2,3.82,13.54)):
                f=Front(x,y,z,a)
                f.beam(0,off,.15,width,.36,18.14,'ivory')
                f.beam(0,off+.207,.21,width-.8,.09,17.93,'smoke')
                glass(f,0,off+.32,.33,width-.74,17.67,6,10,'mirror','steel')
                w1=width*.674
                f.beam(.02,off+.48,.05,w1,.29,15.16,'coral')
                for j in range(1,5):
                    f.beam(0,off+.637,j*3.03,w1,.033,.031,'shadowred')
                for i in range(4):
                    for j in range(4):
                        u=(i-1.5)*.776;h=11.52+j*.732
                        f.beam(u,off+.651,h,.387,.034,.425,'shadowred')
                        f.beam(u,off+.68,h+.042,.32,.036,.34,'smoke')
                for b in (-1,1):
                    f.beam(b*(width/2-.25),off+.432,.07,.48,.53,21.7,'bone')
                f.beam(0,off+.235,21.63,width+.32,.89,.51,'ivory')
                if y==351 and a==pi:
                    f.letters(0,off+.719,9.68,3.34,.55,'学海苑','charcoal')
                    f.letters(0,off+.719,8.92,4.88,.59,'公共教学组团','charcoal')
            for sx in (-1,1):
                for sy in (-1,1):bar(x+sx*3.77,y+sy*6.65,z+18.63,.54,.55,3.3,'ivory')
                bar(x+sx*4.13,y,z+21.65,.57,14.37,.58,'ivory')
                bar(x,y+sx*6.87,z+21.65,8.81,.64,.58,'ivory')
            for j in range(12):
                bar(x,y-6.04+j*1.08,z+21.67,8.1,.24,.215,'ash')
            # Mirrored inner courts, stone planters and paired lamps.
            u=-15.5+s*15.56
            bar(u,y,ground(u,y)-.19,3.48,12,.62,'stone')
            hedge(u,y,3.16,11.71,1.05)
            light(-15.5+s*11.36,y+.8,0,True,5.6)
    # South hall and its framed recessed portal facing the six red cores.
    z=ground(-15.5,220)
    g=box(-68.1,211.25,37.1,229.45)
    arch.base(g,z,z+.45)
    wall(g,z+.45,z+19.5,'Seminar',5,4.2)
    arch.parapet(g,z+19.5,'ivory')
    f=Front(-15.5,229.45,z,pi)
    glass(f,0,.52,.57,23.7,21.84,12,10,'spandrel')
    for s in (-1,1):
        for k in (10.7,13.6):
            f.beam(s*k,.69,.12,1.36,2.01,21.57,'ivory')
            f.beam(s*k,.68,21.69,1.74,2.21,1.64,'smoke')
        for k in range(8):f.beam(s*(16+k*4.95),.22,.49,.22,.58,19.01,'trim')
        f.beam(s*8.1,1.79,3.17,1.29,3.53,9.3,'dark')
    f.beam(0,1.79,12.46,17.48,3.58,1.29,'dark')
    f.beam(0,1.74,.02,18.5,4.01,3.52,'step')
    stair(f,0,3.76,19.6,-.36,3.9,24,'step')
    arch.footprint(g,21)
    arch.record('Xuehai central hall',5,23.4)
    ax=Front(-15.5,368,ground(-15.5,368),pi)
    for s in [-1,1]:
        hedge(-15.5+s*13,370,3.66,8.56)
        tree(-15.5+s*16.8,368,3.7)
    stair(ax,0,0,20,-.18,1.23,8,'stone',False)
    ax.beam(0,-2.01,-.23,20,4,1.281,'stone')

def library():
    a=-math.radians(33.25)
    z=ground(-181,4)
    base=Front(-181,4,z,a)
    exclusions.extend([Point(-181,4).buffer(85),Point(-248,-110).buffer(46)])
    # Cut-out red porcelain screens sit inside a dark, projecting metal frame.
    pic=Image.new('RGB',(384,256),'#a04c40')
    draw=ImageDraw.Draw(pic)
    for j in range(0,260,8):
        for i in range((j//8)%2*4,389,8):
            draw.polygon([(i,j-3),(i+3,j),(i,j+3),(i-3,j)],fill='#532c27')
            draw.line([(i-3,j),(i,j+3),(i+3,j)],fill='#ca7360')
    tile('screen',pic)
    for x in (-39,39):
        for v in (-34,34):
            base.beam(x,v,22.67,12.32,12.32,2.63,'graphite')
            base.beam(x,v,25.3,8.16,8.16,6.7,'screen')
            for s in (-1,1):
                for i in range(-5,6):
                    for u1,v1 in [(s*4.68,i*.919),(i*.919,s*4.68)]:
                        base.beam(x+u1,v+v1,25.24,.143 if i%5 else .287,.143 if i%5 else .287,8.41,'dark')
                for h in (25.22,27.1,29.19,31.31,33.48):
                    base.beam(x,v+s*4.69,h,9.64,.21,.18,'dark')
                    base.beam(x+s*4.69,v,h,.21,9.64,.18,'dark')
            for j in range(-4,5):base.beam(x+j*1.082,v,33.49,.129,9.47,.15,'steel')
    for j in range(4):
        f=Front(-181,4,z,a+pi*.5*j)
        r,d=(53,48) if j%2==0 else (48,53)
        f.beam(0,d+.97,16.55,2*r+3,4.43,6.37,'graphite')
        for i in range(1,8):f.beam(0,d+3.209,16.58+.782*i,2*r+3.07,.056,.047,'dark')
        for i in range(-12,13):f.beam(i*1.8,d+3.24,18.14,.47,.16,3.41,'dark')
        for s in (-1,1):
            u=s*(r-10)
            f.beam(u,d+3.26,17.31,17.27,.38,4.73,'dark')
            f.panel(u,d+3.48,17.53,16.61,4.32,'screen')
            f.beam(u,d+1.57,4.9,18.65,2.64,11.94,'slate')
            f.beam(u,d+3,5.44,16.16,.44,10.17,'dark')
            f.panel(u,d+3.266,5.78,15.51,9.54,'screen')
            for k in range(11):f.beam(s*(14.21+k*1.59),d+1.08,5.57,.28,1.31,11.02,'graphite')
        f.beam(0,d+3.28,16.65,26.3,.3,5.88,'graphite')
        f.letters(0,d+3.57,19.73,20.91,1.37,'文博苑·逸夫图书信息中心','ivory')
        f.sign(0,d+3.52,17.57,13.44,.83,'Y I F U    L I B R A R Y','404952')
        if j==0:
            for s in (-1,1):
                tube(f.pt(-1+s*10.55,78.93,1.33),f.pt(-1+s*10.55,54.66,6.57),.088,'steel',8)
                for k in range(5):tree(*f.pt(s*17,56+k*7,0)[:2],2.58)
    arch.record('Four library roof lanterns',5,33.68)


def art():
    z=1.72
    exclusions.extend([box(68,-3,237,108),box(132,-65,233,7)])
    # Splayed teaching wings to the west and an offset rear spine. The Wenli block stays separate.
    for g,h,n in [(Polygon([(71,94.8),(164.74,96.85),(170,69.5),(78,67.96)]),15.5,4),
                  (Polygon([(97,26),(164,40),(166,55.77),(102,39.9)]),14,3),
                  (Polygon([(164,95),(195,95),(190,57),(171,34),(162,40)]),16.6,4),
                  (Polygon([(180,33),(230,34.2),(230.91,59.43),(181,63)]),16.4,4)]:
        arch.base(g,z,z+.64)
        wall(g,z+.64,z+h,'Faculty',n,4.8)
        arch.parapet(g,z+h,'bone')
        arch.equipment(g,z+h)
        arch.footprint(g,h)
    f=Front(172,33,z)
    f.beam(21.5,-.76,-1.6,65,3.43,19.63,'bone')
    for k in range(1,20):f.beam(21.5,.962,k*.894,65.07,.034,.021,'trim')
    f.sign(45.3,1.07,15.3,13.23,1.7,'至美苑 · 设计楼','322f2b','f2d59e')
    # Suspended gallery and an exposed pair of V supports, with a projecting glass return.
    f.beam(-18.7,3.75,5.12,11.61,35.72,.72,'shade')
    f.beam(-18.7,3.76,5.84,11.7,35.65,10.47,'bone')
    f.beam(-24.69,4.13,5.44,.58,36.3,12.13,'chalk')
    f.beam(-18.5,3.5,16.31,11.43,36,.24,'trim')
    glass(f,-18.63,22.43,6,10.41,9.43,4,4,'mirror','alum')
    for s in (-1,1):
        f.beam(-18.63+s*5.18,21.85,6,.085,1.11,9.49,'frost')
        for h in (6,15.44):f.beam(-18.5,21.97,h-.12,11.7,1.65,.19,'slate')
    for u in range(-2,3):
        for k in range(1,4):
            tube(f.pt(-18.63+u*2.60,22.48,6+2.35*k),f.pt(-18.63+u*2.60,22.66,6+2.35*k),.096,'edge',6)
    for d in (2.62,17.26):
        for s in (-1,1):
            tube(f.pt(-18.7+s*.76,d,.53),f.pt(-18.7+s*4.57,d,5.27),.41,'trim',10,.29)
        pier(*f.pt(-18.7,d,-.5),z+5.13,.25)
    # The lower entry and upper gallery have separate flights, not a ramp.
    stair(f,-12.93,22.9,32,-.95,1.71,11,'slate',False)
    f.beam(-12.9,11.98,-1.05,32,21.85,1.81,'slate')
    stair(f,-5.3,4.15,14.9,.76,4.58,28,'darkstone')
    f.beam(-5.3,2.18,.76,15.04,3.93,4.58,'darkstone')
    glass(f,-5.5,1.27,5.34,13,4.31,7,2,'smoke')
    f.sign(-5.46,1.64,9.51,11.05,.86,'艺术与设计学院    艺术馆','6b7477','f1eee4')
    f.beam(-5.41,1.81,10.43,13.81,2.56,.29,'trim')
    for s in [-1,1]:
        u=-5.31+s*7.59
        for k in range(28):
            f.beam(u,4.15+(27.5-k)*.38,.42,.28,.384,1.03+4.58*(k+1)/28,'bone')
    # Sloping triangular glass canopy. Continuous triangulation with individual glazing bars.
    f.beam(26.8,6.85,-1.75,47.25,12.71,5.71,'steel')
    glass(f,26.82,13.34,-.51,47.6,4.43,22,2,'smoke')
    f.beam(26.8,13.55,3.94,48.08,1.37,.23,'darkstone')
    def mosaic(i,j):
        u=i/10
        v=j/4
        return f.pt(2.75+u*47.92+(4-9*u)*v,14.28-11.14*v,4.19+(10.4-5.7*u)*v)
    hues=['mirror','sea','skylight','smoke','spandrel','frost','vitreous','mirror']
    edges=set()
    for i in range(10):
        for j in range(4):
            p=[mosaic(u,v) for u,v in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
            if (i+j*3)%5<2:p.append(p.pop(0))
            for k in range(2):
                tri=[p[0],p[k+1],p[k+2]]
                face(hues[(i*5+j*3+k*2+i*j)%len(hues)],tri)
                for l in range(3):edges.add(tuple(sorted((tri[l-1],tri[l]))))
    for p,q in sorted(edges):tube(p,q,.057,'alum',5)
    for i in (0,10):
        p,q=mosaic(i,0),mosaic(i,4)
        face('stone',[p,q,(*q[:2],p[2])])
        tube(p,q,.213,'edge',8)
    for u in (-34,56,61):
        tree(*f.pt(u,16,0)[:2],3.23)
    for i in range(9):
        x,y,h=f.pt(-28+i*4.2,29,-.8)
        tube((x,y,ground(x,y)-.12),(x,y,ground(x,y)+.48),.293,'bone',9,.35)
    arch.footprint(box(147.2,10.57,159.2,46.85),16.52)
    arch.footprint(box(174,19.1,223.12,34.1),9.12)
    arch.record('Zhimei Design and Art Hall',4,18.03)

def sport():
    x,y=polys[432338094].centroid.coords[0]
    z=ground(x,y)
    f=Front(x,y,z,-.75*pi)
    exclusions.extend([Point(x,y).buffer(70),Point(237,515).buffer(37.6)])
    f.beam(0,32.4,-1.13,80.64,2.44,5.98,'slate')
    glass(f,0,33.92,4.69,79.95,11.51,44,4,'spandrel','dark',.132)
    for k in range(11):
        glass(f,3.65*k-18.25,34.28,4.68,3.55,3.62,2,1,'mirror','edge',.114)
    f.beam(0,34.41,4.3,64.23,4.22,.46,'limestep')
    stair(f,0,36.52,47.48,-.48,5.24,33,'limestep')
    for s in (-1,1):
        for h in (.42,.97):
            tube(f.pt(s*23.38,36.57,4.74+h),f.pt(s*23.38,49.12,-.42+h),.073,'edge')
        f.beam(s*32.1,34.91,-1.2,16.6,5.15,5.9,'slate')
        f.beam(s*39.95,34.07,9.1,1.21,6.55,9.68,'alum')
        f.rail(s*31.78-7.81,s*31.78+7.81,37.34,4.71,9)
    f.beam(0,34.83,9.02,81.02,5.9,.8,'alum')
    f.beam(0,34.91,15.33,81.02,5.83,3.66,'alum')
    for k in range(9):f.beam(0,37.86,15.58+.39*k,80.9,.098,.043,'slate')
    for k in range(55):f.beam(-36.2+k*.575,34.39,9.8,.184,.91,5.44,'fin')
    f.rail(-38.97,38.97,37.33,9.86,40)
    f.letters(21.41,37.98,17.22,26.2,1.87,'天健苑·体育中心','claret')
    for k in range(18):f.beam(-37.67+k*4.36,36.5,15.24,.77,.55,.115,'brass')
    # Opposite hall side: outward-sloping windows, repeated folded blue shell and ramp.
    f=Front(x,y,z,pi*.25)
    def shell(u,t,dr=0):
        v=32.83+6.84*math.sin(t)+dr*math.sin(t)
        h=10.27-9.22*math.cos(t)-dr*math.cos(t)
        return f.pt(u,v,h)
    for i in range(11):
        u=-39+i*7.23
        for k in range(14):
            l,r=.51+k*(pi-.51)/14,.51+(k+1)*(pi-.51)/14
            for du in (-.46,.46):
                face('ribs',[shell(u+du,l),shell(u+du,r),shell(u+du,r,1.01),shell(u+du,l,1.01)])
            face('shell',[shell(u-.46,l,1.01),shell(u+.46,l,1.01),shell(u+.46,r,1.01),shell(u-.46,r,1.01)])
            face('graphite',[shell(u-.46,l),shell(u-.46,r),shell(u+.46,r),shell(u+.46,l)])
            if i<10 and k>3:
                face('alum' if k<10 else 'shell',[shell(u+.46,l,.35),shell(u+6.77,l,.35),
                                                shell(u+6.77,r,.35),shell(u+.46,r,.35)])
        tube(shell(u,.51),f.pt(u,31,-.25),.42,'ribs',6)
        if i<10:
            face('smoke',[f.pt(u+.45,32.91,1.11),f.pt(u+6.77,32.91,1.11),shell(u+6.77,1.261),shell(u+.45,1.261)])
            for k in range(6):
                v=u+.56+k*1.19
                tube(f.pt(v,32.91,1.11),shell(v,1.261,.08),.081,'slate',5)
    for side in [41,48]:
        face('stone',[f.pt(-35,side,-1.64),f.pt(29,side,-1.64),f.pt(29,side,4.9),f.pt(-35,side,.12)])
        for i in range(25):
            f.beam(-35+64*i/24,side,.12+4.78*i/24,.071,.07,1.1,'copper')
        for k in [.45,1.05]:
            tube(f.pt(-35,side,.12+k),f.pt(29,side,4.9+k),.051,'copper',6)
    face('concrete',[f.pt(-35,41,.12),f.pt(-35,48,.12),f.pt(29,48,4.9),f.pt(29,41,4.9)])
    f.beam(32.6,44.47,-.8,7.2,7.1,5.7,'stone')
    # Segmented barrel-vault canopy above the track grandstand.
    x,y=polys[587857401].centroid.coords[0]
    z=ground(x,y)
    for j in range(-5,6):
        yy=y+j*6.22
        h=z+14+j*j*.026
        def roof(k,a):
            return x-76+k*28,yy+(a/8-.5)*6.22,h+2.38*k+1.46*math.sin(pi*a/8)
        for i in range(8):
            face('shell',[roof(0,i),roof(1,i),roof(1,i+1),roof(0,i+1)])
            tube(roof(1,i),roof(1,i+1),.138,'alum',5)
        tube((x-71,yy-3.11,z+7),(x-71,yy-3.11,h+.38),.265,'steel')
        tube((x-71,yy-3.11,h-3.7),roof(1,0),.157,'steel')
        tube(roof(0,0),roof(1,0),.15,'steel')

def build():
    import bay
    bay.build()
    with section('Towers'):xuehai()
    with section('Lanterns'):library()
    with section('Design'):art()
    with section('SportsCentre'):sport()
    return {432338092,467545634}

def pave(pic,shade):
    from landscape import fill,line
    import bay
    bay.pave(pic,shade)
    fill(pic,Polygon([(112,12),(147,1),(180,-2),(219,12),(230,32),(135,33)]),'#beb9ad')
    f=Front(*polys[432338094].centroid.coords[0],0,-.75*pi)
    fill(pic,Polygon([f.pt(u,v,0)[:2] for u,v in [(-33,31),(32,31),(32,51),(-33,51)]]),'#c3c1b6')
    d=ImageDraw.Draw(pic)
    for x in (-25.5,-5.5):
        line(d,[(x,261),(x,375)],'#a5876d',1.15)
    for y in range(279,371,9):
        line(d,[(-22.1,y),(-8.9,y)],'#dad6c7',.68)

