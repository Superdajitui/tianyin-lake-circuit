"""Reusable envelope details and outdoor levels, in local metres E/N/up."""
import math
from math import pi
from shapely import box,Polygon,Point,LineString,union_all
from PIL import Image,ImageDraw,ImageFont
import mesh,world as w,architecture as arch
from mesh import bar,face,block,wall,cap,edges
from cykit import Front,section,tube,pier,FONT
from landmarks import glass,stair
from precinct import crown,tree,hedge,light,exclusions

mesh.palette.update(soil='797665',lawn='8dAB62',clad='e1e2de',cloud='acbdd4',
    tiles='7999c2',cyan='609896',cinnamon='9f6450',flax='dbbc86',pavers='bfbeb4',
    eave='566475',railwhite='f2f1ea',asphalt27='66686b',vermilion='ad3537',lintel='b4b4a9',
    bark27='794e3b',sunlit='f7ce77',salt='e1ded1',pavement='aab0ab',reveal='333e47')
pads=[]
def paved(g,col='#bdbbb1',clear=True):
    pads.append((g,col))
    if clear:exclusions.append(g.buffer(1.3))
def corners(f,left,near,right,far):
    return Polygon([f.pt(x,y,0)[:2] for x,y in [(left,near),(right,near),(right,far),(left,far)]])
def register(g,name,n,h):
    arch.footprint(g,h)
    arch.record(name,n,h)
def front(x,y,X,Y,z):
    return Front((x+X)/2,(y+Y)/2,z,math.atan2(Y-y,X-x))
def along(g,z):
    for x,y,a,b,l in edges(g):yield Front(x+a*l/2,y+b*l/2,z,math.atan2(b,a)),l
def panel(f,u,v,h,length,t,mat,cols=1,rows=1):
    face(mat,[f.pt(u+i*length,v,h+j*t) for i,j in [(-.5,0),(.5,0),(.5,1),(-.5,1)]],
         [(0,rows),(cols,rows),(cols,0),(0,0)])

# Second sign sheet keeps the existing V25 shop atlas and its UVs unchanged.
board=Image.new('RGB',(2048,2048),'#96968a')
signs={}
mesh.images['Signs']=None
def legend(f,u,v,h,l,t,label,bg='e1e2de',ink='313e46'):
    key=label,bg,ink
    if key not in signs:
        idx=len(signs)
        assert idx<96
        x,y=(idx%4)*512,(idx//4)*84
        d=ImageDraw.Draw(board)
        d.rectangle((x,y,x+511,y+83),fill='#'+bg)
        ww=max(72,min(494,round(l/t*70)))
        for sz in range(50,15,-2):
            font=ImageFont.truetype(str(FONT),sz,index=2 if 'Noto' in FONT.name else 0)
            if d.textlength(label,font=font)<ww-7:break
        d.text((x+256,y+40),label,font=font,fill='#'+ink,anchor='mm')
        signs[key]=[((x+256+i*ww/2)/2048,(y+j)/2048) for i,j in [(-1,77),(1,77),(1,7),(-1,7)]]
    f.beam(u,v-.05,h,l,.1,t,'eave')
    face('Signs',[f.pt(u+i*l,v+.01,h+j*t) for i,j in [(-.5,0),(.5,0),(.5,1),(-.5,1)]],signs[key])
def finish():
    mesh.save_image('Signs',board)
    for name in list(mesh.images):
        if name.endswith('_Signs'):mesh.images[name]=mesh.images['Signs']

# Procedural curtain walls. Four alternating bays per repeat, with the lower
# transom, condensers, curtain folds, opening lights and shadowed balcony rails.
def textures():
    for style,bg in [('North','#dadbd6'),('East','#c3d5e2'),('Study','#eceae0'),
                     ('Coffee','#b88366'),('Lab','#deddd3'),('Alley','#ecebe7'),
                     ('Office','#ac8270'),('Class','#d5d6d3')]:
        im=Image.new('RGB',(768,180),bg)
        d=ImageDraw.Draw(im)
        for j in range(4):
            x=j*192
            def rect(l,t,r,b,c):d.rectangle((x+l,t,x+r,b),fill='#'+c)
            dorm=style in ('East','North')
            retail=style=='Alley'
            lo,hi=(13,167) if dorm else (5,142)
            if style=='Office':lo,hi=24,142
            if style=='Lab':lo,hi=15,117
            if retail:lo,hi=8,171
            rect(0,0,191,6,'a4a8a6')
            rect(5,lo-3,187,hi+4,'f3f0e6')
            rect(9,lo,182,hi,'3a4245')
            for k in range(4):
                u=12+k*42
                col=['475f6c','476473','7493a0','405966','637c8b','658796'][(j*j+k+2*j)%6]
                rect(u,lo+4,u+38,hi-4,col)
                rect(u,lo+6,u+38,lo+27,'77919f')
                if (k+j*3)%6==2 and not retail:
                    for q in range(0,37,6):
                        rect(u+q,lo+34,u+q+4,hi-4,'afbab5')
                        rect(u+q+3,lo+34,u+q+4,hi-4,'c2c8ba')
                else:
                    d.polygon([(x+u,lo+33),(x+u+38,lo+33),(x+u+38,lo+52),(x+u,lo+65)],fill='#849ba1')
                rect(u-2,lo+2,u,hi-3,'bbbfba')
            rect(9,lo+28,182,lo+32,'cbd0cb')
            rect(9,hi+2,182,hi+5,'9caaa8')
            if style in ('Lab','East','Coffee'):
                rect(11,hi-27,181,hi,'acbed6' if style=='East' else ('d6ad77' if style=='Lab' else '966044'))
            if dorm:
                for n in range(16,182,12):rect(n,122,n+2,166,'849390')
                for n in (119,137,163):rect(9,n,182,n+3,'d7dbcf')
            if style=='Coffee':
                for n in range(20,93,8):rect(7,n,184,n+4,'834e39')
            if style in ('Class','North','Office','East'):
                rect(138,hi-26,179,hi+2,'cbc9bb')
                d.ellipse((x+143,hi-23,x+166,hi),fill='#5a6361')
                for n in range(hi-22,hi,4):rect(143,n,167,n+1,'a5afab')
                rect(182,2,185,179,'ebe8de')
            rect(0,174,191,179,'f1eee5')
        mesh.save_image(style,im)

def envelope(g,z,n,pitch=3.75,mat='Study',bay=4.5,base=.38,trim='clad',blank=0):
    top=base+n*pitch
    arch.base(g,z,z+base)
    for f,l in along(g,z):
        if l<max(3,blank):
            f.beam(0,-.05,base,l,.1,top-base,trim)
            continue
        bays=max(1,round(l/bay))
        panel(f,0,0,base,l,top-base,mat,bays/4,n)
        if l>=18:
            for i in range(1,n+1):
                f.beam(0,.095,base+pitch*i-.15,l,.37,.16,trim)
            for j in range(0,bays+1,2):
                f.beam((j/bays-.5)*(l-.23),.16,base,.235,.49,n*pitch,trim)
    arch.parapet(g,z+top,trim,.31,.57)
    return top
def punched(f,u,v,z,rows=4,cols=4,pitch=.62):
    for i in range(rows):
        for j in range(cols):
            f.beam(u+(j-(cols-1)/2)*pitch,v,z+i*pitch,.32,.075,.33,'reveal')
def landing(f,u,v,width,level,depth,steps,finish='pavers',low=None):
    # The low end samples the finished road, not the building's base plane.
    toe=v+depth+.38*steps
    x,y,_=f.pt(u,toe,0)
    if low is None:low=w.ground(x,y)-f.z
    assert level>low,(x,y,level,low)
    # Confirm each flight is above the terrain at both sides and centre.
    for dx in (-width*.46,0,width*.46):
        for i in range(steps):
            a,b,_=f.pt(u+dx,toe-.38*(i+.1),0)
            riser=f.z+low-.022+(level-low+.022)*(i+1)/steps
            assert riser>w.ground(a,b),(x,y,i,dx)
    f.beam(u,v+depth/2,low-.8,width,depth,level-low+.8,finish)
    for k in range(1,steps+1):
        front=toe-.38*(k-1)
        high=low-.022+(level-low+.022)*k/steps
        f.beam(u,front+.012,high-.052,width-.22,.03,.028,'grille')
        for s in [-1,1]:
            f.beam(u+s*width/2,front-.19,low-.53,.143,.387,high-low+.62,'lintel')
    stair(f,u,v+depth,width,low-.022,level-low+.022,steps,finish)
    paved(corners(f,u-width/2-.68,v,u+width/2+.68,toe+2.6))
    return toe
def planter(f,u,v,l,d,h,shrubs=True):
    f.beam(u,v,-.91,l,d,h+.91,'lintel')
    f.beam(u,v,h,l+.13,d+.13,.135,'clad')
    f.beam(u,v,h+.134,l-.35,d-.34,.08,'lawn')
    if shrubs:
        f.beam(u,v,h+.2,l-.76,d-.72,.52,'hedge')
        n=max(1,int(max(l,d)/1.43))
        for j in range(n):
            a=(j+.5)/n-.5
            x,y,z=f.pt(u+a*(l-.68) if l>=d else u,v if l>=d else v+a*(d-.68),h+.63)
            crown(x,y,z,min(.89,(min(l,d)-.44)/2),.31+.17*(j%3),('fern','olive','leaf')[j%3],7)
def walk(f,u,start,end,width,h0,h1,mat='pavers',rail=True):
    def at(s,t,h):
        return f.pt(u+s*width/2,start+(end-start)*t,h0+(h1-h0)*t+h)
    face(mat,[at(-1,0,0),at(1,0,0),at(1,1,0),at(-1,1,0)])
    for s in (-1,1):
        face('lintel',[at(s,0,0),at(s,1,0),at(s,1,-3.5),at(s,0,-3.5)])
        if rail:
            tube(at(s,0,1),at(s,1,1),.055,'steel',6)
            for i in range(10):tube(at(s,i/9,0),at(s,i/9,1),.049,'steel',6)
    paved(corners(f,u-width/2,start,u+width/2,end))

