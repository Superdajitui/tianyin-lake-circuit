"""Small-scale repeatable details for the 24 December survey."""
from nkit import *
mesh.palette.update(terracotta30='c46d60',joint30='985448',mist30='829aa4',
    silver30='bbc6c7',ice30='b4ccca',bay30='456270',brick30='c9b7a6',
    portland30='e5e3de',jamb30='727e83',gunmetal30='384047',sand30='d3b699',
    pebble30='9d9b95',landing30='aaa59b',tread30='978f84',grout30='797772',
    curb30='c2bfb7',iron29='25252d',turquoise30='308b93')

def lattice(f,u,v,h,width,height,n=3,size=.38,pitch=.89,mat='clad',depth=.27,rows=None):
    """Cast panel. Model the reveals around the square apertures, keeping
    the recessed glazing behind the entire panel, never flush with its face."""
    k=rows or n
    first=h+(height-(k-1)*pitch-size)*.5
    margin=(width-pitch*(n-1)-size)*.5
    assert margin>0 and first>h
    f.beam(u,v-depth*.5-.004,h+.02,width-.04,.059,height-.04,'reveal')
    y=h
    for i in range(k):
        a=first+i*pitch
        f.beam(u,v,y,width,depth,a-y,mat)
        for j in range(n+1):
            left=-width*.5 if j==0 else -width*.5+margin+(j-1)*pitch+size
            right=width*.5 if j==n else -width*.5+margin+j*pitch
            f.beam(u+(left+right)/2,v,a,right-left,depth,size,mat)
        y=a+size
    f.beam(u,v,y,width,depth,h+height-y,mat)

def doors(f,u,v,h,width,n=4,head=3.38):
    glass(f,u,v,h,width,head,n,1,'smoke','silver30',.085)
    f.beam(u,v+.138,h+head-.82,width,.08,.137,'alum')
    f.beam(u,v+.144,h+.99,width,.05,.077,'turquoise30')
    for k in range(n//2):
        c=u+width*((k+.5)*2/n-.5)
        for s in (-1,1):f.beam(c+s*.124,v+.243,h+.59,.044,.065,.78,'edge')

def strip(points,width=.22,top=.16,mat='curb30',bottom=-.19):
    """Short, joined mitres. Sample both edges on the very triangles that carry the asphalt."""
    line=LineString(points)
    count=max(1,math.ceil(line.length/1.24))
    for i in range(count+1):
        d=line.length*i/count
        p=line.interpolate(d)
        a=line.interpolate(max(0,d-.61))
        b=line.interpolate(d+.61)
        r=.5*width/a.distance(b)
        def offset(s):
            x,y=p.x+s*r*(b.y-a.y),p.y-s*r*(b.x-a.x)
            z=w.ground(x,y)
            return (x,y,z+bottom),(x,y,z+top)
        (l,L),(r0,R)=offset(-1),offset(1)
        if i:
            lo,hi,op,up=prev
            face(mat,[hi,L,R,up])
            face(mat,[lo,l,L,hi])
            face(mat,[r0,op,up,R])
        prev=l,L,r0,R

def paved_band(f,u,v,width,depth,h,mat='landing30'):
    f.beam(u,v,h-.36,width,depth,.36,mat)
    for i in range(1,round(depth/1.2)):
        f.beam(u,v-depth/2+1.2*i,h,width,.016,.009,'grout30')
    for i in range(1,round(width/1.2)):
        f.beam(u-width/2+1.2*i,v,h,.016,depth,.009,'grout30')

