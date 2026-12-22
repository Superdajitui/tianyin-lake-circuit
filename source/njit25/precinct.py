"""At-grade detail. The plazas, roads and paths use the elevations of the walking mesh."""
import random, math
from shapely import Point, box, union_all, LineString
from PIL import ImageDraw
import world as w, mesh
from mesh import bar,face
from cykit import Front, tube, section
from world import ground
rng=random.Random(2501)
mesh.palette.update(linden='839446',mahogany='934733',shoot='a9ae50',cypress='406146',
                    stone='bdb6a5',stripe='f2ecd6',stalk='65513e',olive='638451',sunleaf='c19741')
shades=[]
exclusions=[box(-112,374,86,537)]
paved=union_all([box(-54.5,408,5.8,506.6),box(-89,490,55,507),box(-26,396.9,-6,411),
                 box(5,446,35,453),box(31,404,72,435.5),box(31,428,36.5,476),
                 box(29,468,81,475),box(5,492.8,60,503.5)])
def crown(x,y,z,r,t,mat,n=8):
    a=rng.random()*6.28
    ring=[(math.cos(a+i*math.tau/n)*rng.uniform(.91,1.1),math.sin(a+i*math.tau/n)*rng.uniform(.92,1.08)) for i in range(n)]
    low=[(x+u*r,y+v*r,z+rng.uniform(-.22,-.08)*t) for u,v in ring]
    high=[(x+u*r*.75,y+v*r*.75,z+rng.uniform(.41,.75)*t) for u,v in ring]
    for i in range(n):
        face(mat,[low[i-1],low[i],high[i],high[i-1]])
        face(mat,[high[i-1],high[i],(x+r*.12,y-r*.24,z+t)])
        face(mat,[low[i],low[i-1],(x,y,z-t*.71)])

def tree(x,y,r=3.8,rich=True,white=True,fall=False):
    h=ground(x,y)
    m=rng.choice(['cypress','olive','leaf','fern'] if not fall else ['sunleaf','olive','linden','leaf','fern'])
    tube((x,y,h-.28),(x,y,h+1.2),r*.061,'chalk' if white else 'trunk',7,r*.047)
    tube((x,y,h+1.2),(x,y,h+r*1.64),r*.047,'trunk',7,r*.022)
    crown(x,y,h+r*1.88,r*.94,r*.93,m)
    if rich:
        for i in range(5):
            a=math.tau*(i+.3)/5
            u,v=x+math.cos(a)*r*.66,y+math.sin(a)*r*.66
            z=h+r*rng.uniform(1.43,2)
            tube((x,y,h+r*.79),(u,v,z),r*.032,'stalk',5,.065)
            crown(u,v,z,r*.58,r*.7,rng.choice([m,m,'olive','fern']),7)
    shades.append((x,y,r*2.36,r*1.18))

def hedge(x,y,l,d,h=.85):
    n=max(1,round(max(l,d)/1.35))
    for i in range(n):
        u=x if l<d else x+((i+.5)/n-.5)*l
        v=y if l>=d else y+((i+.5)/n-.5)*d
        a,b=(l/n,d) if l>=d else (l,d/n)
        z=ground(u,v)
        bar(u,v,z-.09,a,b,h+.05,'cypress',bottom=False)
        crown(u,v,z+h*.84,max(a,b)*.65,h*.47,rng.choice(['hedge','sprouts','olive']),6)
    shades.append((x,y,h,max(l,d)*.21))

def light(x,y,a=0,double=False,h=6.2):
    z=ground(x,y)
    f=Front(x,y,z,a)
    tube(f.pt(0,0,-.16),f.pt(0,0,.45),.16,'dusk',7,.12)
    tube(f.pt(0,0,.45),f.pt(0,0,h),.101,'chalk',7,.058)
    for s in ([-1,1] if double else [1]):
        tube(f.pt(0,0,h-.63),f.pt(s*.87,0,h+.21),.058,'chalk',5)
        f.beam(1.13*s,0,h+.164,.76,.32,.104,'shade')
        f.beam(1.21*s,0,h+.11,.53,.24,.069,'brass')

def boards(x,y,ang):
    f=Front(x,y,ground(x,y),ang)
    for u in (-4.83,-2.41,0,2.41,4.83):
        f.beam(u,0,-.18,.12,.22,2.69,'steel')
        f.beam(u,0,-.21,.31,.41,.48,'bone')
    f.beam(0,0,.68,9.64,.14,1.66,'navy')
    for k in range(4):
        f.panel(-3.615+k*2.41,.11,.78,2.26,1.16,'poster'+str(k%3))
    f.sign(0,.12,1.98,9.55,.31,'南 京 工 程 学 院     校 园 文 化 宣 传 栏','16509a')
    f.beam(0,0,2.35,10.25,.74,.15,'cobalt')
    f.beam(0,0,2.5,9.93,.41,.09,'aqua')

def streetscape():
    for x in (-33,1.45):
        for y in (422,439,476,486):
            tree(x,y,rng.uniform(3.4,4.65))
            if y!=486:
                hedge(x,y+2.55,1.45,4)
        light(x,430,0,True)
        light(x,465,0,True)
    for x in (-45,-32,1,15,28,43,55):
        tree(x,490,3.55)
    for x in (-43,-35,-29,0,8,18):
        tree(x,404,3.75)
    boards(-33,399.65,.015)
    boards(1.35,399.65,-.02)
    for x in (-27.3,-4.7):
        hedge(x,403.9,1.38,8.7)
        for y in (399.7,406.4):
            light(x,y,math.pi/2,True,5.45)
    hedge(6.4,427,1.44,36)
    hedge(6.7,472.5,1.6,37)
    for y in (412,425,440,459,476):
        tree(9.8,y,3.6)
        tree(28.6,y,3.4)
    for x in (32.4,64,72.4):
        tree(x,414,3.08)
        light(x,428,math.pi,False,5.2)
    for x in (8.4,25.8):
        hedge(x,416,2,9)
        hedge(x,462,1.65,13)
    for x in (-44,-6.5):
        for y in (416,428,448,474,482):light(x,y,math.pi/2,True)
    for x in (7,17,27,37,47): light(x,504,math.pi,False,4.5)
    for x in (-34,-28,-22,-10,-4,2):
        tube((x,505.1,ground(x,505.1)-.1),(x,505.1,ground(x,505.1)+.63),.16,'shade',8,.149)

def pave(pic,shade):
    from landscape import fill,line,xy
    import perimeter,lakeside,landmarks
    d=ImageDraw.Draw(pic)
    fill(pic,paved,'#cdcabd')
    for x in range(-54,6,3):
        line(d,[(x,409),(x,506)],'#adaea8',.24)
    for y in range(409,507,3):
        line(d,[(-54,y),(5.6,y)],'#b4b4ac',.25)
    for x in (-34,-26,-16,-6,2):
        line(d,[(x,408),(x,505)],'#b6a58c',.86)
    for x in (-29,-4):
        line(d,[(x,408),(x,505)],'#797c74',.3)
    for y in (409.5,433,461,491,502):
        line(d,[(-53,y),(5.5,y)],'#afa18c',.94)
        line(d,[(-53,y+.54),(5.5,y+.54)],'#888780',.29)
    for x in (-22.5,-8.7):
        for k in range(-4,5):
            line(d,[(x-1.8,393.45+k*.86),(x+1.8,393.45+k*.86)],'#fffde9',.51)
    for x in (-33,1.45):
        for y in (422,439,476,486):
            fill(pic,box(x-1.35,y-1.4,x+1.35,y+1.4),'#6b8043')
    fill(pic,box(7.4,409,30.4,444),'#8eab62')
    fill(pic,box(7.4,455,30.4,491),'#97ac66')
    for area in (perimeter,landmarks,lakeside):area.pave(pic,shade)
    sd=ImageDraw.Draw(shade)
    for x,y,h,r in shades:
        sd.line([xy(x,y),xy(x-h*.54,y-h*.42)],fill=66,width=2)
        for u,v in ((x,y),(x-h*.56,y-h*.43)):
            sd.ellipse([xy(u-r,v+r),xy(u+r,v-r)],fill=72 if x!=u else 38)
    global clearance
    clearance=union_all(exclusions)

