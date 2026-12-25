"""Bake road edges, sports markings, paths and static shadows into the terrain albedo."""
import math, random
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from shapely import Point, box, LineString, union_all, prepare
from shapely.affinity import translate
from world import (SPAN, ground, pixel, paint, boundary, forest, island, lake, roads,
                   street, fields, sports, piazza, causeway, polys, H)
from mesh import parts, face, bar, save_image, wall, cap
from architecture import shadows, sites

S=3
D=int(S*SPAN)
def xy(x,y):
    return pixel(x,y,S)

def fill(pic,g,col):
    if any(p.interiors for p in parts(g)):
        stencil=Image.new('L',pic.size)
        paint(ImageDraw.Draw(stencil),g,255,S)
        pic.paste(col,(0,0,D,D),stencil)
    else:
        paint(ImageDraw.Draw(pic),g,col,S)

def line(draw,p,col,width):
    draw.line([xy(x,y) for x,y in p],col,width=max(1,round(width*S)),joint='curve')

def courts(pic):
    d=ImageDraw.Draw(pic)
    white='#ece7cf'
    def rect(x,y,w,h,col,stroke=None):
        d.rectangle([xy(x-w/2,y+h/2),xy(x+w/2,y-h/2)],fill=col,outline=stroke)
    def circle(x,y,r,col=None,stroke=white):
        d.ellipse([xy(x-r,y+r),xy(x+r,y-r)],fill=col,outline=stroke)
    for i,(kind,g) in sports.items():
        x,y=g.centroid.coords[0]
        if kind=='soccer':
            if i in fields:
                oval=fields[i]
                fill(pic,oval.buffer(4.35),'#548f89' if i==587857401 else '#8a9d78')
                fill(pic,oval,'#bf694b' if i==587857401 else '#a75543')
                for k in range(9):
                    ring=oval.buffer(-1.22*k)
                    line(d,ring.exterior.coords,'#f1ddbb',.27)
                fill(pic,oval.buffer(-10),'#64914c')
                for k in range(8):
                    line(d,[(x+36.2,y-40+k*2.6),(x+46,y-40+k*2.6)],white,.27)
                for side in [-1,1]:
                    rect(x, y+side*61, 8,5,'#bd7452')
            for n in range(10):
                rect(x,y-47.25+10.5*n,68,10.6,['#70994b','#629442'][n%2])
            rect(x,y,68,105,None,white)
            line(d,[(x-34,y),(x+34,y)],white,.31)
            circle(x,y,9.15)
            for sign in [-1,1]:
                rect(x,y+sign*44.25,40.3,16.5,None,white)
                rect(x,y+sign*49.75,18.3,5.5,None,white)
                circle(x,y+sign*41.5,.42,white)
        else:
            tennis=kind=='tennis'
            volley=kind=='volleyball'
            fill(pic,g,'#559477' if not volley else '#699995')
            a,b,c,r=g.bounds
            if i==467733223:a=max(a,-380)
            if i==467546329:a+=3
            nx=max(1,round((c-a)/(16 if not volley else 12)))
            ny=max(1,round((r-b)/(21 if volley else 31)))
            for j in range(nx):
                for k in range(ny):
                    u,v=(c-a)/nx,(r-b)/ny
                    cx,cy=a+u*(j+.5),b+v*(k+.5)
                    w,h=min(11 if tennis else 9 if volley else 15,u*.91), min(24 if tennis else 18 if volley else 28,v*.92)
                    if not g.covers(box(cx-w*.38,cy-h*.38,cx+w*.38,cy+h*.38)):continue
                    rect(cx,cy,w,h,'#427da1' if tennis or volley else '#347e68',white)
                    line(d,[(cx-w/2,cy),(cx+w/2,cy)],white,.32)
                    if tennis:
                        rect(cx,cy,w*.75,h,None,white)
                        rect(cx,cy,w*.75,h*.56,None,white)
                        line(d,[(cx,cy-h*.28),(cx,cy+h*.28)],white,.32)
                    elif volley:
                        rect(cx,cy,w,6,None,white)
                    else:
                        circle(cx,cy,1.8)
                        for side in [-1,1]:
                            rect(cx,cy+side*(h/2-2.75),4.9,5.5,'#bc7751',white)
                            circle(cx,cy+side*(h/2-5.5),1.8)
                            if 1001912192<=i<=1001912197 or i==467546329:
                                yy=cy+side*(h/2+.45)
                                z=ground(cx,yy)
                                bar(cx,yy,z-.18,.19,.19,3.7,'steel')
                                bar(cx,yy-side*.69,z+3.05,.13,1.5,.16,'steel')
                                bar(cx,yy-side*1.46,z+2.95,1.83,.11,1.08,'porcelain')
                                bar(cx,yy-side*1.73,z+3.05,.5,.52,.1,'red')

def vegetation(pic,shade,clearance=None,axis_rows=range(274,369,10)):
    rng=random.Random(24)
    taken=union_all([*sites,lake,street.buffer(.85),*fields.values(),*[g for k,g in sports.values()],piazza])
    available=boundary.buffer(-2).difference(taken.buffer(2.3))
    if clearance is not None:available=available.difference(clearance)
    prepare(available)
    prepare(forest)
    bank=lake.buffer(17)
    prepare(bank)
    canvas=ImageDraw.Draw(shade)
    trees=[]
    bins={}
    def plant(x,y,r,axis=False):
        cell=(math.floor(x/5),math.floor(y/5))
        for i in range(-1,2):
            for j in range(-1,2):
                for xx,yy in bins.get((cell[0]+i,cell[1]+j),[]):
                    if (xx-x)**2+(yy-y)**2<22:return
        p=Point(x,y)
        if not axis and not available.contains(p):return
        bins.setdefault(cell,[]).append((x,y))
        near=bank.contains(p)
        m=rng.choice(['leaf','pine','fern','willow'] if not near else ['cherry','willow','lime','leaf'])
        if axis:m='leaf'
        z=ground(x,y)
        h=r*(2.8 if not near else 2.35)
        trees.append((x,y,z,r,h,m))
        # Offset the ground shadow using the same sun direction as the architecture.
        canvas.line([xy(x,y),xy(x-h*.51,y-h*.395)],fill=73,width=2)
        for f,alpha in [(0,37),(.66,82)]:
            xx,yy=x-h*f*.75,y-h*f*.58
            canvas.ellipse([xy(xx-r,yy+r),xy(xx+r,yy-r)],fill=alpha)
        # Smooth taper at the foot keeps the plant seated across the slope.
        n=7
        a=rng.random()*math.pi
        circle=[(math.cos(a+j*2*math.pi/n),math.sin(a+j*2*math.pi/n)) for j in range(n)]
        for j in range(0,n,2):
            u,v=circle[j]
            l,k=circle[(j+2)%n]
            face('trunk',[(x+u*.24,y+v*.24,z-.41),(x+l*.24,y+k*.24,z-.41),
                          (x+l*.16,y+k*.16,z+h*.69),(x+u*.16,y+v*.16,z+h*.69)])
        low=[(x+u*r,y+v*r,z+h*rng.uniform(.43,.63)) for u,v in circle]
        high=[(x+u*.78*r,y+v*.78*r,z+h*rng.uniform(.75,.92)) for u,v in circle]
        top=(x+.23*r,y-.13*r,z+h)
        for j in range(n):
            face(m,[low[j-1],low[j],high[j],high[j-1]])
            face(m,[high[j-1],high[j],top])
            face(m,[low[j],low[j-1],(x,y,z+h*.25)])
        # A second, irregular crown catches light above the darker main canopy.
        if near or axis or r>3.7:
            tint={'pine':'leaf','leaf':'fern','willow':'lime','fern':'willow'}.get(m,m)
            cx=x+r*math.cos(a)*.55
            cy=y+r*math.sin(a)*.55
            ring=[(cx+.68*r*u,cy+.68*r*v,z+.71*h) for u,v in circle]
            for j in range(n):
                face(tint,[ring[j-1],ring[j],(cx,cy,z+1.06*h)])
                face(m,[ring[j],ring[j-1],(cx,cy,z+.43*h)])
    for y in axis_rows:
        for x in (-24,-7):
            plant(x,y,2.15,True)
    # Formal double rows along campus avenues, broken at driveways.
    for width,lines in roads.items():
        if width<5.5:continue
        for route in lines:
            for s in range(5,int(route.length),12):
                x,y=route.interpolate(s).coords[0]
                u,v=route.interpolate(s-.75).coords[0]
                n=math.hypot(x-u,y-v)
                if n<.05:continue
                for sign in [-1,1]:
                    d=sign*(width*.5+4.2)/n
                    plant(x+(y-v)*d,y-(x-u)*d,rng.uniform(2.25,3.35))
    for _ in range(35000):
        x,y=rng.uniform(-834,690),rng.uniform(-825,1008)
        p=Point(x,y)
        if forest.contains(p) or bank.contains(p) or rng.random()<.23:
            plant(x,y,rng.uniform(2.45,4.88))
    return len(trees)

def bake(district=None,*,include_pier=True,axis_rows=range(274,369,10)):
    pic=Image.new('RGB',(D,D),'#7e9281')
    fill(pic,boundary,'#85a15d')
    fill(pic,forest,'#517348')
    fill(pic,island,'#42613b')
    fill(pic,street.buffer(1.12),'#b0ac99')
    fill(pic,piazza,'#bdb5a3')
    # Stone paving joints share the ground image, including all path junctions.
    draw=ImageDraw.Draw(pic)
    for x in range(-27,-2,4):
        line(draw,[(x,260),(x,376)],'#9b988a',.24)
    for y in range(262,378,4):
        line(draw,[(-29,y),(-2,y)],'#a39e90',.24)
    pad=union_all(sites)
    fill(pic,pad.buffer(2.3),'#afa996')
    fill(pic,lake.buffer(3.15),'#627e50')
    fill(pic,lake.buffer(1.26),'#afa179')
    # Continuous shallow-to-deep gradient rather than nested opaque lake surfaces.
    fill(pic,lake,'#3c8583')
    wet=Image.new('L',(D,D))
    paint(ImageDraw.Draw(wet),lake.buffer(-9),255,S)
    wet=wet.filter(ImageFilter.GaussianBlur(15*S))
    interior=Image.new('L',(D,D))
    paint(ImageDraw.Draw(interior),lake,255,S)
    pic.paste('#235566',(0,0,D,D),ImageChops.multiply(wet,interior))
    del wet,interior
    for width,lines in sorted(roads.items()):
        for route in lines:
            for ls in getattr(route,'geoms',[route]):
                if ls.geom_type!='LineString':continue
                if district and width<5 and ls.intersects(district.submerged):
                    clipped=ls.difference(district.submerged)
                    for segment in getattr(clipped,'geoms',[clipped]):
                        if not segment.is_empty and segment.length>.2:line(draw,segment.coords,'#c5bcab',width)
                else:
                    line(draw,ls.coords,'#c5bcab' if width<5 else '#60676a',width)
    # Public road junctions are continuous, with occasional marked crossings.
    for x,y in [(-14,253),(294,174),(187,-14),(-232,-100),(-327,155)]:
        q=min((l for w,lines in roads.items() if w>=5.5 for l in lines),key=lambda l:l.distance(Point(x,y)))
        s=q.project(Point(x,y))
        if s<4 or s>q.length-4:continue
        x,y=q.interpolate(s).coords[0]
        u,v=q.interpolate(s-1).coords[0]
        for j in range(-3,4):
            a,b=x+(y-v)*j*.78,y-(x-u)*j*.78
            line(draw,[(a-1.5*(x-u),b-1.5*(y-v)),(a+1.5*(x-u),b+1.5*(y-v))],'#d5d2bd',.43)
    courts(pic)
    if include_pier:
        # The pier and boardwalk are supported above the water, not painted across it.
        for idx in [468260966,468260967,1005835560,1005835567,1005835568]:
            from world import ways
            route=LineString(next(p for i,t,p in ways if i==idx))
            if idx==468260966:
                dock=route.buffer(1.65)
            else:
                dock=dock.union(route.buffer(1.65))
        cap(dock,-.06,'timber')
        wall(dock,-.55,-.06,'basalt')
        for i in range(0,int(route.length),7):
            x,y=route.interpolate(i).coords[0]
            bar(x,y,-2.1,.46,.46,1.63,'concrete')
    # Human-scale twin-arm lamps at intervals on the lake promenade.
    for m in ([] if district else range(45,int(causeway.length)-25,27)):
        x,y=causeway.interpolate(m).coords[0]
        u,v=causeway.interpolate(m-1).coords[0]
        a,b=x-u,y-v
        x+=b*3.4
        y-=a*3.4
        h=ground(x,y)
        bar(x,y,h-.2,.24,.24,5.7,'steel',a,b)
        bar(x,y,h+5.56,.28,2,.17,'steel',a,b)
        for side in [-1,1]:
            bar(x+b*side*.76,y-a*side*.76,h+5.25,.38,.44,.29,'limestone',a,b)
    # Low-frequency ground variation and occlusion, computed on a small grid.
    # Bake all shadow geometry to texels only. Neither polygon offset nor a
    # transparent overlay is needed when the camera moves.
    noise=np.random.default_rng(24).normal(0,1,H.shape)
    dy,dx=np.gradient(H,SPAN/(len(H)-1))
    tone=219+gaussian_filter(noise,1.5)*18+gaussian_filter(noise,5)*45+np.clip((dy-dx)*122,-36,26)
    mod=Image.fromarray(np.clip(tone,142,251).astype('uint8')).resize(pic.size,Image.Resampling.BICUBIC)
    shade=Image.new('L',pic.size,0)
    if district:district.pave(pic,shade)
    count=vegetation(pic,shade,district.clearance if district else None,axis_rows)
    # Draw roof and wall silhouettes to a single mask, so overlaps never darken twice.
    silhouettes=Image.new('L',pic.size,0)
    draw=ImageDraw.Draw(silhouettes)
    for g,h in shadows:
        dx,dy=-h*.75,-h*.58
        for p in parts(g):
            corners=list(p.exterior.coords)
            draw.polygon([xy(x+dx,y+dy) for x,y in corners],fill=99)
            for (x,y),(a,b) in zip(corners,corners[1:]):
                draw.polygon([xy(x,y),xy(a,b),xy(a+dx,b+dy),xy(x+dx,y+dy)],fill=99)
    shade=ImageChops.lighter(shade,silhouettes).filter(ImageFilter.GaussianBlur(1.88))
    mod=ImageChops.multiply(mod,ImageChops.invert(shade))
    del shade,silhouettes,draw
    mod=mod.resize((4096,4096),Image.Resampling.LANCZOS)
    pic=pic.resize((4096,4096),Image.Resampling.LANCZOS)
    pic=ImageChops.multiply(pic,mod.convert('RGB'))
    save_image('Terrain',pic,True)
    return count
