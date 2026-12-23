"""Architectural kit. Heights follow the original model unless a floor count is known.
For the sources and modelling tolerances see source/njit24/README.md.
"""
import math
import numpy as np
from shapely import orient_polygons, box, Point, Polygon, LineString, union_all
from shapely.affinity import rotate, translate
from world import buildings, ground, polys, fields
from mesh import parts, edges, face, cap, wall, block, bar, facades

shadows=[]
sites=[]
stats={}
def footprint(g,h):
    sites.append(g)
    shadows.append((g,h))

def grow(g,s):
    return g.buffer(s,join_style='mitre',mitre_limit=2.0)

def record(name,levels,height):
    stats[str(name)]={'levels':levels,'top_m':round(height,2)}

def base(g,z,top):
    # Extend down into terrain at each corner. The upper courses stay level.
    bottom=min(z-.65, min(ground(x,y) for x,y,*rest in edges(g))-.38)
    wall(g,bottom,top,'basalt')

def parapet(g,h,mat='concrete',width=.28,depth=.62):
    # Roof and coping meet at a shared contour rather than overlaying two slabs.
    inner=grow(g,-width)
    wall(g,h,h+depth,mat)
    if not inner.is_empty:
        cap(inner,h,'roof')
        wall(inner,h,h+depth,'steel')
    cap(g.difference(inner),h+depth,mat)

def canopy(x,y,a,b,z,L,W):
    bar(x,y,z,L,W,.38,'porcelain',a,b)
    for s in [-1,1]:
        bar(x+a*s*(L*.5-.4)+b*(W*.5-.36),y+b*s*(L*.5-.4)-a*(W*.5-.36),
            z-4.7,.33,.33,4.68,'steel',a,b,False)

def equipment(g,h):
    for part in parts(grow(g,-3.8)):
        if part.area<72:continue
        q=part.representative_point()
        x,y=q.x,q.y
        room=box(x-2.6,y-1.8,x+2.6,y+1.8)
        if not part.covers(room):continue
        wall(room,h+.01,h+2.2,'Louvers')
        block(grow(room,.28),h+2.2,h+2.46,'zinc')
        for k in range(2):
            x0=x+4+k*2
            if part.contains(Point(x0,y)):
                bar(x0,y,h+.02,1.68,2.35,.86,'concrete',bottom=False)
                cap(Point(x0,y).buffer(.61,quad_segs=3),h+.92,'steel')

def facade_relief(g,z,h,style,floors):
    for x,y,a,b,L in edges(g):
        if L<9:continue
        dorm=style=='Residence'
        depth=.84 if dorm else .38
        count=max(1,round(L/(8.1 if dorm else 6.7)))
        # Piers penetrate the structural wall; no glazing decals or flush trim.
        for i in range(count+1):
            u=.45+i*(L-.9)/count
            bar(x+a*u+b*depth*.35,y+b*u-a*depth*.35,z,.44,depth,h-z-.08,
                'limestone' if dorm else 'porcelain',a,b,False)
        if dorm and abs(a)>.68 and L>18:
            for i in range(1,floors):
                level=z+(h-z)*i/floors
                cx=x+a*L*.5
                cy=y+b*L*.5
                bar(cx+b*.57,cy-a*.57,level-.22,L-.8,1.36,.19,'concrete',a,b)
                bar(cx+b*1.10,cy-a*1.10,level,L-1.1,.13,.73,'darkblue',a,b)
                bar(cx+b*1.10,cy-a*1.10,level+.79,L-.95,.16,.12,'zinc',a,b)
                for j in range(count):
                    u=(j+.5)*L/count
                    bar(x+a*u+b*.44,y+b*u-a*.44,level+.04,.9,.53,.55,'limestone',a,b)
        elif style in ('Seminar','Atrium','Stacks','Faculty'):
            for i in range(1,floors):
                level=z+(h-z)*i/floors
                bar(x+a*L*.5+b*.21,y+b*L*.5-a*.21,level-.18,L-.18,.56,.26,'concrete',a,b)
        if style=='Seminar':
            for i in range(count):
                u=(i+.5)*L/count
                bar(x+a*u+b*.14,y+b*u-a*.14,z+.12,.19,.34,h-z-.32,'zinc',a,b)

def roof_ridges(g,h,mat):
    # Each long dormitory wing receives its own folded metal roof.
    for p in parts(orient_polygons(grow(g,-.65))):
        x,y,u,v=p.bounds
        lines=[]
        for e,f,a,b,L in edges(p):
            if abs(a)>.95 and L>25:
                lines.append((e,e+a*L,f,b,a))
        for e,r,f,b,a in lines:
            if a<0:continue
            seg=[k for k in lines if k[4]<0 and 8<k[2]-f<27 and min(k[0],r)-max(k[1],e)>18]
            if not seg:continue
            t,s,j,_,_=min(seg,key=lambda k:k[2]-f)
            start=max(e,s)+1
            end=min(r,t)-1
            lean=box(start,f+.4,end,j-.4).intersection(p)
            if lean.area<(end-start)*(j-f)*.83:continue
            mid=(j+f)/2
            ridge=h+1.95
            for side in [f+.4,j-.4]:
                face(mat,[(start,side,h+.11),(end,side,h+.11),(end,mid,ridge),(start,mid,ridge)])
            for side in [start,end]:
                face('concrete',[(side,f+.4,h+.11),(side,j-.4,h+.11),(side,mid,ridge)])
            bar((start+end)/2,mid,ridge-.04,end-start+.08,.2,.16,'steel',bottom=False)

def generic(i,t,g):
    name=t.get('name','')
    dorm='幢' in name or '公寓' in name
    north=dorm and '翠园' in name
    workshop=467733225<=i<=467733234
    dining='食堂' in name
    if g.area<90:return
    if dorm:
        floors=5 if north else 6
        height=15.9 if north else 20.3
        style='Residence'
    elif workshop:
        floors=2 if g.area>3000 else 3
        height=9.5 if floors==2 else 12.8
        style='Workshop'
    elif dining:
        floors=3
        height=13.1
        style='Cafe'
    else:
        floors=int(t.get('building:levels',4 if g.area>1200 else 2 if g.area>450 else 1))
        if i==432338095:floors=3
        if i in (467733236,432338092):floors=5
        height=floors*3.85
        style='Faculty' if g.area>300 else 'Workshop'
    z=ground(*g.centroid.coords[0])
    h=z+height
    base(g,z,z+.58)
    wall(g,z+.58,h,style,floors,3.95 if dorm else 4.55)
    if g.area>500:
        facade_relief(g,z+.58,h,style,floors)
    roof=grow(g,.46)
    if dorm:
        block(roof,h,h+.31,'concrete','roof')
        roof_ridges(g,h+.31,'blue' if north else 'steel')
    else:
        parapet(g,h)
        if g.area>550:
            equipment(g,h)
    if workshop:
        # Repeated clerestory strips on the low industrial halls.
        minx,miny,maxx,maxy=g.bounds
        for yy in np.arange(miny+7,maxy-4,12):
            for xx in np.arange(minx+10,maxx-8,21):
                if g.covers(box(xx-9,yy-3,xx+9,yy+3)):
                    bar(xx,yy,h+.08,16,3.24,.82,'zinc')
                    bar(xx,yy,h+.92,15.46,2.66,.38,'skylight')
    # Sheltered main door and deep metal lintel.
    x,y,a,b,L=max(edges(g),key=lambda e:e[-1])
    if L>12:
        x+=a*L*.5
        y+=b*L*.5
        bar(x+b*.14,y-a*.14,z+.14,4.3,.38,3.49,'glass',a,b)
        canopy(x+b*1.48,y-a*1.48,a,b,z+3.74,6.3,3.18)
        for k in [-1,0,1]:
            bar(x+a*k*1.64+b*.34,y+b*k*1.64-a*.34,z+.1,.11,.13,3.55,'zinc',a,b,False)
    footprint(g,height)
    record(i,floors,height+(2.26 if dorm else .62))

def library(detail=False):
    # OSM 432338084, building axis -33.25 degrees. The long south-west
    # projection is the approach to the elevated front door, not a tower.
    ang=-33.25
    a,b=math.cos(math.radians(ang)),math.sin(math.radians(ang))
    def rect(x,y,w,d):
        return translate(rotate(box(-w/2,-d/2,w/2,d/2),ang,origin=(0,0)),
                         -181+a*x-b*y,4+b*x+a*y)
    def beam(x,y,z,l,w,h,m):
        bar(-181+a*x-b*y,4+b*x+a*y,z,l,w,h,m,a,b)
    z=ground(-181,4)
    outer=rect(0,0,106,96)
    court=rect(-1,0,43,40)
    g=outer.difference(court)
    base(g,z,z+1.03)
    wall(g,z+1.03,z+5.16,'Atrium',1,4.2)
    block(grow(g,1.18),z+5.16,z+5.58,'basalt',bottom=True)
    wall(g,z+5.58,z+18.6,'Stacks',3,4.5)
    facade_relief(g,z+5.58,z+18.6,'Stacks',3)
    for x,y,u,v,L in edges(outer):
        for k in range(1,round(L/2.25)):
            f=k*L/round(L/2.25)
            bar(x+u*f+v*.56,y+v*f-u*.56,z+5.52,.19,1.22,12.89,'steel',u,v)
    block(grow(g,.86),z+18.6,z+19.04,'limestone',bottom=True)
    upper=grow(g,-1.15)
    wall(upper,z+19.04,z+22.68,'Stacks',1,3.1)
    parapet(upper,z+22.68,'limestone',.68,.96)
    # Recessed red end panels and framed lanterns, from the university photos.
    for sx in (-1,1):
        for sy in (-1,1):
            if detail:continue
            x,y=sx*39,sy*34
            beam(x,sy*47.0,z+14.8,14,2.8,7.45,'brick')
            beam(sx*52.65,y,z+6,1.6,9,15.78,'brick')
            beam(x,y,z+22.7,7.1,7.1,6.66,'terracotta')
            for j in [-4.3,0,4.3]:
                for k in [-4.3,4.3]:
                    beam(x+j,y+k,z+22.73,.23,.28,7.47,'steel')
                    if j==0:beam(x+k,y,z+22.73,.23,.28,7.47,'steel')
            for v in (25.1,27.46,30.02):
                for k in [-4.3,4.3]:
                    beam(x,y+k,z+v,8.74,.19,.19,'zinc')
                    beam(x+k,y,z+v,.19,8.25,.19,'zinc')
    # Three glazed crossings over the inner court and recessed roof lights.
    for k in range(3):
        floor=z+7.2+k*4.6
        beam(-1,0,floor,43.04,5.5,.42,'zinc')
        bridge=rect(-1,0,42.88,5.34)
        wall(bridge,floor+.44,floor+3.59,'Atrium',1,4)
        beam(-1,0,floor+3.6,43.1,5.62,.24,'steel')
    for s in [-1,1]:
        for j in range(3):
            x=-17+j*17
            y=s*32.5
            beam(x,y,z+22.72,13.6,5.95,.41,'basalt')
            beam(x,y,z+23.14,13.04,5.46,.32,'skylight')
            for k in range(-2,3):
                beam(x+k*2.4,y,z+23.49,.14,5.5,.13,'zinc')
        room=rect(s*38,0,11,19)
        wall(room,z+22.74,z+25.67,'Louvers',1,3)
        block(grow(room,.39),z+25.67,z+26,'zinc')
        for j in range(4):
            beam(s*30,-7.5+j*5,z+22.71,2.84,3.66,.9,'concrete')
            cap(rect(s*30,-7.5+j*5,2.12,2.86),z+23.66,'steel')
        for k in range(9):
            beam(-1+s*10.5,-77.5+k*2.78,z+(.18+k*.602),.13,.15,1.3,'steel')
    # Stone ribbons with aligned vertical openings near the roofline.
    for s in [-1,1]:
        for k in [-1,1]:
            beam(31*s,48.37*k,z+19.1,28.7,.82,2.8,'limestone')
            for j in range(11):
                beam(s*(19+j*2.4),48.85*k,z+19.46,.54,.26,2.12,'basalt')
    for side in [-1,1]:
        beam(0,side*48.36,z+5.59,25,1.2,11.8,'glass')
        for k in range(-6,7):
            beam(k*1.95,side*49.1,z+5.59,.19,.37,11.74,'zinc')
        beam(0,side*51,z+10.2,27,6.5,.56,'basalt')
        for k in [-11.8,11.8]:
            beam(k,side*53,z-1,.74,.74,11.17,'concrete')
    # Two flights with a middle landing, from promenade to main floor.
    for j in range(30):
        y=-78.9+j*.82+(1.75 if j>=15 else 0)
        beam(-1,y,z-1.7,21,.815,1.7+5.5*(j+1)/30,'step')
    beam(-1,-65.31,z-1.7,21,1.73,4.46,'step')
    beam(-1,-50.55,z-1.7,21,5.02,7.2,'step')
    for s in [-1,1]:
        beam(-1+s*10.85,-63.6,z-1.4,.65,30,3.18,'limestone')
    footprint(g,23.64)
    sites.append(rect(-1,-63,23,32))
    record('library',5,30.21)

def academic(detail=False):
    # Paired four-storey red stair towers and two courts. Retire the original
    # OSM component rectangles where a single elevated link spans the lawns.
    for s in [-1,1]:
        center=-15.5+s*62.4
        z=ground(center,313)
        for y in [275.5,312.6,351]:
            g=box(center-35.9,y-6.85,center+35.9,y+6.85)
            base(g,z,z+.49)
            wall(g,z+.49,z+16.94,'Seminar',4,4.28)
            facade_relief(g,z+.49,z+16.94,'Seminar',4)
            parapet(g,z+16.94,'porcelain',.54,.69)
            equipment(g,z+16.94)
            x=center-s*36.65
            bar(x,y,z-.7,7.2,13.3,18.97,'terracotta')
            bar(x,y,z+18.32,9.4,14.6,.44,'porcelain')
            for k in range(4):
                for j in [-1,1]:
                    bar(x-s*3.63,y+j*2.45,z+2.1+4.02*k,.17,2.6,1.64,'glass')
            for sy in [-1,1]:
                bar(center+s*31.25,y+sy*6.98,z+.35,1.01,.68,16.96,'porcelain')
            footprint(g,17.6)
            footprint(box(x-3.6,y-6.65,x+3.6,y+6.65),18.7)
        for beg,end in [(282.35,305.75),(319.45,344.15)]:
            for side in [-1,1]:
                x=center+side*26
                bridge=box(x-2.6,beg+.03,x+2.6,end-.03)
                block(bridge,z+4.13,z+4.89,'limestone',bottom=True)
                wall(bridge,z+4.89,z+7.98,'Atrium',1,3.75)
                block(grow(bridge,.19),z+7.98,z+8.28,'porcelain','roof')
                for y in (beg+2,end-2):
                    bar(x,y,z-1,1.0,1.0,5.11,'concrete')
                footprint(bridge,8.28)
    record('teaching wings',4,18.76)
    if detail:return
    # Concave frontage on Xuehai Bay with the tall central void and glazed loft.
    z=ground(-15.5,176)
    g=polys[1001912173].simplify(.42)
    for q in [box(-84,144,-27,196),box(-4,144,55,196)]:
        wing=g.intersection(q)
        base(wing,z,z+2.52)
        wall(wing,z+2.52,z+12.62,'Atrium',2,5.35)
        parapet(wing,z+12.62,'porcelain',.72,.94)
        for x,y,a,b,L in edges(wing):
            n=max(1,round(L/4.25))
            for k in range(n):
                u=L*(k+.5)/n
                bar(x+a*u+b*.3,y+b*u-a*.3,z+2.5,.26,.9,10.13,'zinc',a,b)
            bar(x+a*L/2+b*.49,y+b*L/2-a*.49,z+11.8,L,.98,.43,'porcelain',a,b)
        footprint(wing,13.6)
    loft=box(-27.3,164.6,-3.7,187.9)
    block(loft,z+12.72,z+13.92,'porcelain',bottom=True)
    wall(loft,z+13.92,z+19.65,'Atrium',2,4.7)
    parapet(loft,z+19.65,'steel',.4,.55)
    footprint(loft,20.2)
    for x in [-26.4,-22.4,-8.6,-4.6]:
        for y in [165.8,186.8]:
            bar(x,y,z-1,1.47,1.47,13.7,'porcelain')
    for j in range(13):
        y=145+j*1.26
        # Fan of amphitheatre seats framing the plaza.
        for s in [-1,1]:
            a,b=.971,-s*.239
            bar(-15.5+s*33.8,y-5.45,z-1.25,42.65,1.19,1.25+.204*(j+1),'step',a,b)
        bar(-15.5,y,z-1.25,20,1.19,1.25+.20*(j+1),'concrete')
    for i in (1001912160,1001912161,1001912162):
        g=polys[i]
        block(g,z+4.2,z+4.75,'porcelain',bottom=True)
        wall(g,z+4.75,z+7.95,'Atrium',1,4)
        cap(g,z+7.95,'zinc')
        footprint(g,8)
    # Semi-circular granite overlook and the two pale pylons at the water.
    for k in range(4):
        g=Point(-15.6,122).buffer(25.1-k*.96,quad_segs=20)
        block(g,z-3.6 if not k else z+.27*(k-1),z+.27*k,'step','limestone')
    for x in [-17.5,-13.7]:
        bar(x,107,z+.83,1.55,1.65,12.1,'porcelain')
        bar(x,107,z+12.94,1.63,1.74,.27,'steel')
    # The high horizontal lattice connects the visible piers on either wing.
    for s in [-1,1]:
        a,b=.971,-s*.239
        x,y=-15.5+s*33.8,156.1
        for k in range(10):
            u=-20.2+k*4.49
            bar(x+a*u,y+b*u,z+11.3,.24,.46,3.64,'porcelain',a,b)
        for k in [12.6,14.81]:
            bar(x,y,z+k,41.14,.42,.34,'porcelain',a,b)
        for k in range(4):
            bar(-15.5+s*(12+k*10),136.6-k*2.47,z-1,.72,.74,4.54,'zinc')
            bar(-15.5+s*(12+k*10),136.6-k*2.47,z+3.55,.88,.88,.65,'porcelain')
    record('bay facade',3,20.2)

def stadium(detail=False):
    x,y=polys[587857401].centroid.coords[0]
    z=ground(x,y)
    # West stand, raised east-facing tiers with six stairs and alternating seats.
    for j in range(17):
        width=135-2.15*j
        left=x-51-j*1.12
        bar(left,y,z-2,1.11,width,2.55+j*.51,'concrete')
        for n in range(8):
            length=width/8-1
            color='trackblue' if n in (3,4) or j<3 else 'amber' if n in (2,5) else 'red'
            bar(left+.08,y+width*((n+.5)/8-.5),z+.6+j*.51,.64,length,.28,color)
    for j in ([] if detail else range(-5,6)):
        yy=y+j*6.2
        bar(x-71,yy,z-1,.49,.48,14.82,'steel')
        for side in [-1,1]:
            h=z+14+j*j*.025
            l,r=x-76,x-48
            u,v=yy+side*.01,yy+side*3.09
            face('porcelain',[(l,u,h),(r,u,h+2.7),(r,v,h+2.7),(l,v,h)])
        face('steel',[(x-71,yy,z+8.3),(x-71,yy,h+.45),(x-48,yy,h+2.62)])
        bar(x-49.2,yy,h+2.32,.44,6.18,.44,'steel')
    stand=box(x-72.3,y-44,x-68.85,y+44)
    wall(stand,z-1,z+8.77,'Faculty',2,5.5)
    cap(stand,z+8.77,'concrete')
    footprint(box(x-76,y-68,x-50,y+68),12)
    record('west stand',1,17.33)
    # Gymnasium follows the rotated footprint, with an arched standing-seam roof.
    g=polys[432338094]
    x,y=g.centroid.coords[0]
    z=ground(x,y)
    base(g,z,z+2.5)
    wall(g,z+2.5,z+16.56,'Atrium',3,5)
    facade_relief(g,z+2.5,z+16.56,'Atrium',3)
    cap(g,z+16.56,'steel')
    a=math.sqrt(.5)
    def arch(u,v):
        return x+a*(u-v),y+a*(u+v),z+17.18+5.37*(1-(u/42)**2)
    for j in range(24):
        l,r=-42+j*3.5,-42+(j+1)*3.5
        face('porcelain' if j%4 else 'zinc',[arch(l,-33),arch(r,-33),arch(r,33),arch(l,33)])
        for side in [-33,33]:
            p,q=arch(l,side),arch(r,side)
            face('zinc',[(*p[:2],z+16.56),(*q[:2],z+16.56),q,p])
        x0,y0,h=arch(l,0)
        bar(x0,y0,h-.05,.15,66,.25,'concrete',a,a)
    for u in [-42,42]:
        p,q=arch(u,-33),arch(u,33)
        face('concrete',[(*p[:2],z+16.56),(*q[:2],z+16.56),q,p])
    for s in [-1,1]:
        for k in range(9):
            u=(k-4)*9.1
            xx,yy,_=arch(u,s*32.4)
            bar(xx,yy,z+1.8,.65,1.22,14.78,'porcelain',a,a)
        xx,yy,_=arch(0,s*33)
        bar(xx,yy,z+16.55,84,1.06,.46,'zinc',a,a)
    footprint(g,22.55)
    for i,h in [(1001912210,12.5),(1001927691,9.4)]:
        g=grow(polys[i],-.18)
        base(g,z,z+.57)
        wall(g,z+.57,z+h,'Faculty',3,4.5)
        parapet(g,z+h)
        footprint(g,h)
    record('sports hall',None,22.55)
    field_equipment()

def field_equipment():
    for i,g in fields.items():
        x,y=g.centroid.coords[0]
        for s in [-1,1]:
            # Goal frames.
            yy=y+s*52.5
            h=ground(x,yy)
            for dx in [-3.66,3.66]:
                bar(x+dx,yy,h-.22,.16,.16,2.64,'porcelain')
            bar(x,yy,h+2.44,7.48,.16,.15,'porcelain')
            for k in [-1,1]:
                xx,yy=x+k*43,y+s*77
                h=ground(xx,yy)
                bar(xx,yy,h-.22,.4,.4,19.4,'steel')
                bar(xx,yy,h+19.2,4.85,.36,1.68,'basalt')
                for j in range(-2,3):
                    bar(xx+j*.94,yy-s*.23,h+19.32,.77,.17,1.38,'limestone')

def build(custom_sites=None,landmarks=None):
    facades()
    if landmarks:
        landmarks.base_groups(library,academic,stadium)
    else:
        library()
        academic()
        stadium()
    # OSM contains separate relations for individual blocks, roofs and stairs.
    # Reserve custom sites first and clip duplicate outlines before extruding.
    handled={432338084,432338094,1001912173,1001912160,1001912161,1001912162,
            1001912203,1001912204,1001912205,1001912210,1001927691,
            *range(1001912174,1001912185),*range(1001912226,1001912238)}
    if custom_sites:
        handled.update(custom_sites())
    reserved=union_all(sites)
    for i,(t,g) in sorted(buildings.items(),key=lambda row:-row[1][1].area):
        if i in handled or g.area<90:continue
        shape=g.simplify(.24)
        if reserved.intersects(shape):
            shape=shape.difference(reserved.buffer(.35))
        for part in parts(shape):
            if part.area>90:
                generic(i,t,part)
        reserved=union_all([reserved,g])
