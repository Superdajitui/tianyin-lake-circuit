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
    with section('Athletics'):arch.field_equipment()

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
    stair(f,0,3.76,19.6,-.02,3.56,24,'step')
    arch.footprint(g,21)
    arch.record('Xuehai central hall',5,23.4)
    ax=Front(-15.5,368,ground(-15.5,371.04),pi)
    for s in [-1,1]:
        hedge(-15.5+s*13,370,3.66,8.56)
        tree(-15.5+s*16.8,368,3.7)
    rise=ground(-15.5,364)-ax.z+.04
    stair(ax,0,0,20,-.03,rise+.03,8,'stone',False)
    ax.beam(0,-2.01,-.29,20,4,rise+.29,'stone')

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
    from nkit import corners,paved
    # The south-west stair, north-east entrance, book hall and return have
    # different cladding modules. Deep boxes overhang a recessed curtain wall.
    for j in range(4):
        f=Front(-181,4,z,a+pi*.5*j)
        r,d=(53,48) if j%2==0 else (48,53)
        f.beam(0,d+.91,16.55,2*r+3,4.41,6.37,'graphite')
        for k in range(8):f.beam(0,d+3.14,16.59+.782*k,2*r+3.03,.057,.029,'dark')
        for k in range(-15,16):f.beam(k*3,d+3.146,16.56,.023,.059,6.32,'dark')
        f.rail(-r+.5,r-.5,d+2.66,22.91,round(r))
        def screenbox(u,h,width,height,front):
            # Thin reveal, copper screen, vertical seams, and a projecting lip
            f.beam(u,d+front/2,h,width,front,height,'graphite')
            f.beam(u,d+front+.09,h+.73,width-1.28,.22,height-1.46,'reveal')
            f.panel(u,d+front+.25,h+.85,width-2,height-1.71,'screen')
            for k in range(9):
                f.beam(u+(k/8-.5)*(width-2),d+front+.29,h+.84,.11,.21,height-1.66,'copper')
            for s in (-1,1):
                f.beam(u+s*(width/2-.41),d+front+.39,h,.82,1.18,height,'graphite')
            for ht in (h,h+height-.73):
                f.beam(u,d+front+.36,ht,width+.03,1.2,.73,'graphite')
        if j%2==0:
            u=-39 if j==0 else 39
            screenbox(u,15.88,24,8.05,8.2)
            glass(f,u,d+1.78,5.53,25.41,9.92,14,6,'smoke','ash')
            for ht in (5.38,10.21,14.71):f.beam(u,d+1.9,ht,25.59,1.46,.61,'graphite')
            for s in (-1,1):
                for dx in (12.26,14.72):f.beam(dx*s,d+2.06,.08,1.03,3.97,16.55,'graphite')
                f.beam(7.23*s,d+2.58,5.53,.74,3.81,11.2,'graphite')
            f.beam(-u,d+1.33,4.94,25.99,2.75,12.07,'graphite')
            for ht in (5.68,10.41):
                glass(f,-u,d+2.77,ht,22.81,3.92,13,3,'mirror','steel')
            for k in range(10):
                f.beam(-u+(k-4.5)*2.15,d+3.79,10.39,.46,2.44,5.75,'graphite')
            for k in range(6):f.beam(18+k*1.35,d+3.21,17.15,.48,.27,4.44,'dark')
            f.letters(0,d+3.29,18.62,23.32,1.45,'文博苑·逸夫图书信息中心','ivory')
            f.sign(0,d+3.27,17.09,14.05,.75,'YIFU LIBRARY AND INFORMATION CENTER','404952')
            glass(f,0,d+1.54,5.55,23.41,10.99,12,7,'smoke','ash',.14)
            for k in range(-3,4):
                glass(f,k*2.79,d+1.9,5.58,2.67,3.1,2,1,'spandrel','alum')
                f.beam(k*2.79,d+2.07,6.61,2.63,.1,.095,'copper')
                for s in (-1,1):f.beam(k*2.79+.15*s,d+2.12,6.28,.047,.08,.69,'zinc')
            for k in range(-4,5):f.beam(k*2.87,d+4.41,10.09,.48,.48,.131,'cream')
        else:
            screenbox(35.33,4.83,21.84,11.48,5.03)
            glass(f,-5,d+1.68,4.7,48.83,11.67,22,6,'mirror','smoke')
            f.beam(-5,d+2.04,4.57,50,3.68,.7,'graphite')
            f.beam(-5,d+1.51,16.34,50,3.33,.71,'graphite')
            for k in range(23):
                f.beam(-5+(k-11)*2.21,d+2.7,5.26,.58,2.2,11.17,'graphite')
            for k in range(21):
                f.beam((k-10)*1.94,d+3.206,18.05,.53,.27,3.5,'reveal')
            glass(f,-4.7,d+1.6,.26,13.63,4.24,8,2,'smoke','post')
            for u in (-24,15,30,40):f.beam(u,d+2.09,-1,1.32,2.64,5.91,'graphite')
    # Continuous stone cheek walls, lower entry forecourt, hedge strips and lamps.
    for s in (-1,1):
        for i in range(15):
            u=-1+s*11.02
            base.beam(u,78.5-i*1.755,-.5,.92,1.78,1.28+(i+1)*.364,'graphite')
        tube(base.pt(-1+s*10.55,78.93,1.33),base.pt(-1+s*10.55,54.66,6.57),.088,'steel',8)
        for k in range(4):
            x,y,_=base.pt(s*21,54+k*7.2,0)
            tree(x,y,3.36)
        for k in range(10):
            x,y,_=base.pt(s*15.83,56+k*2.44,0)
            bar(x,y,ground(x,y)-.22,2.24,2.51,1.29,'hedge',base.a,base.b)
        for v in [63,81]:
            x,y,_=base.pt(s*13.85,v,0)
            bottom=ground(x,y)
            tube((x,y,bottom-.12),(x,y,bottom+4.45),.109,'charcoal',8,.066)
            tube((x,y,bottom+4.45),(x,y,bottom+4.97),.11,'cream',8,.48)
            tube((x,y,bottom+4.97),(x,y,bottom+5.04),.53,'charcoal',10)
    paved(corners(base,-32,77.1,32,83.69),'#a7a59d')
    paved(corners(base,-14.83,51,14.83,77.21),'#99988d')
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

def build():
    import bay
    bay.build()
    with section('Towers'):xuehai()
    with section('Lanterns'):library()
    with section('Design'):art()
    import sports27
    sports27.build()
    return {432338092,467545634,1001912198,918685930}

def pave(pic,shade):
    from landscape import fill,line
    import bay
    bay.pave(pic,shade)
    fill(pic,Polygon([(112,12),(147,1),(180,-2),(219,12),(230,32),(135,33)]),'#beb9ad')
    import sports27
    sports27.pave(pic)
    import places27
    places27.pave(pic)
    d=ImageDraw.Draw(pic)
    for x in (-25.5,-5.5):
        line(d,[(x,261),(x,375)],'#a5876d',1.15)
    for y in range(279,371,9):
        line(d,[(-22.1,y),(-8.9,y)],'#dad6c7',.68)

