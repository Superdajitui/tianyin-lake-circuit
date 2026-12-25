"""Separate the south-entry sports hall from the west stand of the north oval.
Coordinates are metres east, north, up. All dimensions are photographic estimates.
"""
import math
from PIL import ImageDraw
from shapely import box, Polygon, union_all
import world as w, mesh, architecture as arch
from mesh import bar,face,block
from cykit import Front,section,tube
from precinct import exclusions,tree,light,hedge
from landmarks import glass,stair

mesh.palette.update(night='283344',inkglass='254761',blueglass='467393',sheet='d2d8df',
                    flutes='a4b1c1',post='798c9a',tread='ceaf7e',sandstone='e1c590',
                    seatred='d63145',seatblue='0c82cb',seatyellow='f6ac25',panel='e9e7dc',
                    truss='425267',canopy='aabccd',capping='91a8bd',strut='546779',
                    copperrail='de884b',pebble='b6b1a9')
X,Y=290,468
TY=w.fields[587857401].centroid.y
axis=-math.pi/4
plan=Front(X,Y,0,axis)
def xy(u,v):return plan.pt(u,v,0)[:2]
def pad(u1,v1,u2,v2):
    return Polygon([xy(u1,v1),xy(u2,v1),xy(u2,v2),xy(u1,v2)])
hall=pad(-31,-39.6,31,39.6)
annex=pad(-26,-85,32,-51)
forecourt=pad(-32,38,36.15,72)
apron=box(100,TY-74,136.36,TY+74)
gym_zone=union_all([hall.buffer(2),forecourt,annex,pad(-32,-76,-25,-39),pad(-26,-51,32,-39),pad(30,-84,37,-20)])
# Use separate elevation pads. Do not flatten the track or touch the racing data.
def grade():
    for area,h in [(gym_zone,1.5),(apron,-.91)]:
        w.H+=(h-w.H)*(1-w.smooth(w.distance(area.buffer(2))/10))
    # The north plaza falls away from the flagpoles to the monitoring
    # centre. Cut the shared surface below the brick paving, leaving the
    # spectator stairs and track level on the east.
    import numpy as np
    trench=(w.X>=99)&(w.X<=112)&(w.Y>=TY+26)&(w.Y<=TY+75)
    t=np.clip((w.Y[trench]-TY-36)/36,0.,1.)
    w.H[trench]=-.91-1.49*(1-t)-.134*(1-t**8)
    assert min(hall.distance(field) for field in w.fields.values())>3
    assert not any(gym_zone.intersects(g) for kind,g in w.sports.values())
    assert not any(gym_zone.intersects(ls) for width,paths in w.roads.items() if width>=5.5 for ls in paths)
    # Clear the diagonal paths on the old footprint. New paths enter from the south.
    clip=union_all([gym_zone.buffer(.9),apron])
    for width,paths in w.roads.items():
        if width>=5:continue
        paths[:]=[p for route in paths for p in mesh_lines(route.difference(clip))]
    exclusions.extend([gym_zone.buffer(5),apron.buffer(3),Polygon([(213,505),(374,505),(259,607),(223,618),(202,566)]),
                       box(246,378,316,440),box(94,521,139,751)])
def mesh_lines(g):
    if g.geom_type=='LineString' and g.length>.4:yield g
    for child in getattr(g,'geoms',[]):yield from mesh_lines(child)

def build():
    z=w.ground(X,Y)
    with section('SportsCentre'):gym(z)
    with section('SouthSteps'):
        entrance(z)
    with section('Annex'):auxiliary(z)
    with section('SportsPark'):planting()
    with section('ParkRings'):park_detail(z)
    z=w.ground(120,TY)
    with section('Pavilion'):pavilion()
    with section('Stand'):grandstand(z)
    with section('Seats'):seats(z)
    with section('Canopy'):canopy(z)
    with section('Ramp'):back_ramp(z)
    with section('Monitor'):monitor(z)
    arch.footprint(hall,20.35)
    arch.footprint(annex,15.26)
    arch.footprint(box(109.1,TY-65,135.6,TY+65),9.55)
    arch.shadows.append((box(106.4,TY-33.27,137.5,TY+33.27),17.6))
    arch.record('Tianjian sports hall',None,20.35)
    arch.record('Tianjian auxiliary hall',None,15.26)
    arch.record('West grandstand',2,18.8)

def gym(z):
    import gym32
    gym32.main_hall(z)

def entrance(z):
    from gym32 import south_entrance
    south_entrance(z)

def auxiliary(z):
    import gym32
    gym32.side_hall(z)

def park_detail(z):
    import gym32
    gym32.west_lawn(z)

def planting():
    f=Front(X,Y,w.ground(X,Y),axis)
    # The right-hand flight extends to the east terrace. Keep the apron,
    # the corner return and the sight line from the plaza clear.
    for s,u in [(-1,-28.4),(1,38.9)]:
        for k in range(4):tree(*xy(u,50+5.4*k),2.49+k*.12)
        for v in (50,65):light(*xy(u-2.2*s,v),axis+math.pi*.5)
        for k in range(5):f.beam(u-.64*s,49+4.4*k,-.62,1.85,4.44,1.28,'hedge')
    # The poles stand in the brick forecourt north of the oval, between the
    # small changing-room building and the grandstand, as seen from the road.
    for x in [118,121.4,124.8]:
        y=684.6
        low=w.ground(x,y)
        high=11 if x!=121.4 else 12
        bar(x,y,low-.27,.79,.79,.57,'stone')
        tube((x,y,low),(x,y,high),.096,'sheet',10,.055)
        tube((x,y,high),(x,y,high+.14),.09,'tread',8,.045)
    for x in (98.6,132.2):
        hedge(x,695,1.37,15.65,.96)
    for y in (690,697,707,717,727):tree(136.9,y,3.08)

def pavilion():
    # Survey image series 2582–2588, on the two offset wings of OSM 918685930.
    z=w.ground(111,699)
    stone='post'
    main=box(103.03,691.86,117.48,728.1)
    tail=box(117.48,716.81,133.32,749.47)
    mesh.wall(main,z-.71,z+5.08,stone)
    mesh.wall(tail,z-.73,z+4.67,'tread')
    arch.parapet(main,z+5.08,stone,.27,.38)
    arch.parapet(tail,z+4.67,'tread',.21,.33)
    for x,y,ang,length,n in [(103.03,709.98,-math.pi/2,36.24,10),
                              (110.26,691.86,0,14.45,4),(117.48,704.34,math.pi/2,24.95,7)]:
        f=Front(x,y,z,ang)
        f.beam(0,.46,4.02,length+1.46,1.37,1.21,stone)
        f.beam(0,.61,4.01,length+1.46,1.44,.1,'slate')
        for i in range(n+1):
            u=(i/n-.5)*(length-.28)
            f.beam(u,.63,-.42,.38,1.15,4.45,stone)
            f.beam(u,1.15,4.11,.03,.03,1.06,'zinc')
            if i==n:break
            v=u+length/(2*n)
            glass(f,v,.09,.21,2.54,3.39,3,2,'mirror','edge',.066)
            for b in range(5):f.beam(v,.18,3.25+.121*b,2.51,.17,.064,'flutes')
        f.beam(0,1.29,-.29,length+.56,2.61,.41,'concrete')
        if ang<0:
            for u in (-8,7):
                glass(f,u,1.35,.16,2.59,2.88,2,1,'inkglass','edge')
                f.beam(u,1.76,3.05,3.42,1.45,.18,'night')
    e=Front(125.4,716.81,z)
    glass(e,0,.13,.17,12.13,3.84,9,2,'mirror','steel')
    e.beam(0,.55,4.02,15.55,1.22,.82,'tread')
    for s in (-1,1):e.beam(s*6.68,.55,-.11,1.27,1.22,4.25,'tread')
    for v in (722,731,740):
        glass(Front(133.32,v,z,math.pi/2),0,.13,.61,6.61,3.13,5,2,'mirror','edge')
    for g in (main,tail):arch.footprint(g,5.47)
    arch.record('North field pavilion',1,5.47)

# Two tiers with a mid-level walk, eight seating blocks and accessible cross-aisles.
# Stations run northwards along the pitch. Depth increases westwards.
tiers=[(135.6,6,.88,2.72,.36),(127.6,13,.92,4.88,.41)]
blocks=[-56,-40,-24,-8,8,24,40,56]
colors=['seatred','seatyellow']+['seatblue']*4+['seatyellow','seatred']

# Row extents are measured outwards from the halfway line. The top of
# each red end block descends in steps, continuing the rake to both ends.
spans={6:[68.2,67.9,67.1,66.3,65.5,64.74],
       13:[64.1,63.1,61.94,60.43,58.94,57.19,55.53,53.75,51.92,49.97,47.46,44.66,41.57]}
def grandstand(z):
    mesh.palette.update(stepwall='a6a39d',seatsteel='acaaa3')
    f=Front(135.6,TY,z,math.pi/2)
    # The front plinth terminates at the base of the diagonal end walls.
    bar(123.42,TY,z-.69,24.29,128.18,3.41,'shade')
    for s in (-1,1):
        for k,r in enumerate(spans[6]):
            if r>64.1:bar(135.6-.88*(k+.5),TY+s*(64.08+r)/2,z-.68,.88,r-64.08,3.4,'shade')
    for i in range(-8,8):
        u=(i+.5)*8
        glass(f,u,.121,.28,7.16,2.13,8,2,'spandrel','bone',.082)
        for j in range(4):f.beam(u,.238,.49+j*.417,7.2,.073,.035,'alum')
    f.beam(0,.18,2.53,136.19,.54,.26,'concrete')
    # Two outward stair flights flank the central control room. Each
    # bottom step faces along the straight and stays outside the track.
    for side in (-1,1):
        u=side*16
        f.beam(u,.07,.04,2.69,.56,2.45,'graphite')
        f.beam(u,.41,.14,2.42,.16,2.19,'night')
        f.beam(u,1.71,2.27,2.23,3.42,.48,'concrete')
        sf=Front(137.52,TY+17.1*side,z,math.pi if side>0 else 0)
        stair(sf,0,0,2.94,0,2.75,16,'concrete',True,'seatsteel')
        f.rail(u-1.15,u+1.15,3.36,2.75,2)
        for a,b in ((.82,14.9),(18.1,65.7)):
            f.rail(min(a*side,b*side),max(a*side,b*side),.15,2.78,round((b-a)/1.66))
    # Raise the glazed judges' box over three low rows of red seats.
    f.beam(0,-5.36,3.78,9.92,5.48,2.62,'stepwall')
    glass(f,0,-2.42,4.44,7.85,1.46,10,1,'inkglass','bone',.086)
    f.beam(0,-5.19,6.39,10.37,5.99,.25,'concrete')
    for s in (-1,1):
        g=Front(130.45,TY+s*5.01,z,math.pi if s>0 else 0)
        glass(g,0,.04,4.49,4.51,1.41,5,1,'blueglass','alum')
    # Level concourse under the upper seating. No rectangular rear
    # endcaps: extend each actual row back across the rear service block.
    bar(128.96,TY,z+2.72,2.72,128.87,2.16,'pebble')
    for start,count,depth,h,rise in tiers:
        for k,half in enumerate(spans[count]):
            xx=start-depth*(k+.5)
            ht=h+rise*(k+1)
            low=ht-rise if count==13 and k else 2.72
            bar(xx,TY,z+low,depth,2*half,ht-low,'pebble',bottom=False)
            if count==13:
                x0,x1=(111.27,xx-depth/2)
                bar((x0+x1)/2,TY,z+(2.72 if k==0 else ht-rise),x1-x0,2*half,
                    ht-2.72 if k==0 else rise,'stepwall',bottom=False)
                # Discrete ends step around each landing. A long sloping
                # parapet behind them carries the thin upper handrail.
                for s in (-1,1):
                    bar((x1+x0)/2,TY+s*(half-.08),z+ht,x1-x0,.16,.37,'pebble')
            for j in range(-4,5):
                if abs(j*16)>half-.82 or (not j and count==6 and k>2):continue
                if k<count-1 and abs(j*16)<spans[count][k+1]-.82:
                    bar(xx-depth*.25,TY+j*16,z+ht,depth*.5,1.54,rise*.5,'concrete',bottom=False)
        for j in range(-4,5):
            y=TY+j*16
            n=sum(1 for r in spans[count] if r>abs(j*16)+.81)
            if count==6 and not j:n=3
            if n<2:continue
            for k in sorted(set([*range(0,n+1,3),n])):
                bar(start-depth*k,y,z+h+rise*k,.067,.085,1.02,'zinc')
            for dh in (.57,1.02):
                tube((start,y,z+h+dh),(start-depth*n,y,z+h+rise*n+dh),.048,'zinc',6)
    for u in blocks:
        a,b=u-6.85,u+6.85
        if abs(u)<12:
            if u<0:b=-5.23
            else:a=5.23
        f.beam((a+b)/2,-5.37,4.73,b-a,.24,.83,'stepwall')
        f.rail(a,b,-5.37,5.53,8)
    rear=Front(111.24,TY,z,-math.pi/2)
    rear.rail(-41.62,41.62,.07,10.57,54)
    # Rear service windows below the sloping outer parapets.
    rear.beam(0,.65,-.45,128.22,1.57,5.33,'slate')
    for i in range(-7,7):
        glass(rear,(i+.5)*9,1.59,.64,7.84,2.65,5,1,'inkglass','flutes',.104)
    rear.beam(0,.92,4.88,128.17,2.01,.4,'pebble')
    rear.beam(0,1.07,8.49,83.11,3.2,1.73,'sheet')
    for s in (-1,1):
        for i in range(12):
            a,b=[spans[13][k] for k in (i+1,i)]
            h=4.88+(i+1)*.41
            rear.beam((a+b)*.5*s,.66,5.27,b-a+.007,1.47,h-5.27+.38,'stepwall')
            # Handrail follows the exact stair-step envelope, not the old
            # horizontal line above the red end sections.
            for dh in (.71,1.29):
                tube(rear.pt(s*a,1.26,h+dh+.41),rear.pt(s*b,1.26,h+dh),.051,'zinc',6)
            rear.beam(s*a,1.26,h,.063,.087,1.69,'zinc')
        rear.beam(s*64.1,1.26,5.16,.069,.088,1.45,'zinc')
    for k in range(-6,6):
        a=k*6.91
        def pane(u,t,d=0):return rear.pt(u,1.95+t*.79+d,5.27+3.27*t)
        face('inkglass',[pane(a,0),pane(a+6.91,0),pane(a+6.91,1),pane(a,1)])
        for j in range(6):
            v=a+6.91*j/6
            tube(pane(v,0,.06),pane(v,1,.06),.059 if j else .224,'zinc' if j else 'concrete',6)
        tube(pane(a,.52,.071),pane(a+6.91,.52,.071),.049,'post',6)
    for side in (-1,1):
        u=side*22.12
        rear.beam(u,2.54,4.87,4.02,.67,3.39,'graphite')
        glass(rear,u,2.93,4.915,3.78,3.26,4,2,'blueglass','edge',.085)
        rear.beam(u,3.47,8.23,4.62,1.94,.17,'flutes')
        rear.beam(u,3.01,5.91,3.77,.11,.096,'aqua')
        for k in (-1,1):rear.beam(u+.19*k,3.12,5.36,.048,.048,.78,'edge')
        sf=Front(128.96,TY+side*64.43,z,math.pi if side>0 else 0)
        stair(sf,0,.0,2.71,0,4.88,28,'pebble',True)
        # Aisle returns along the raked outline on both wings.
        for start,count,depth,h,rise in tiers:
            for i in range(count-1):
                def pt(j,t=0):
                    return (start-(j+.47)*depth,TY+side*(spans[count][j]-.22),z+h+rise*(j+1)+t)
                tube(pt(i,.98),pt(i+1,.98),.05,'seatsteel',6)
                if i%2==0:tube(pt(i),pt(i,.98),.049,'seatsteel',6)

def seats(z):
    # The 2024 side view shows three red blocks below the central box,
    # stepped red wings, then the amber shoulders and four blue sections.
    for start,count,depth,h,rise in tiers:
        for k,half in enumerate(spans[count]):
            x=start-depth*(k+.56)
            base=z+h+rise*(k+1)
            for j,(center,mat) in enumerate(zip(blocks,colors)):
                if count==6 and j in (3,4):mat='seatred'
                # Continue the bottom rows to the wider outer cheek, leaving
                # an aisle parallel to its sloped edge at each end of the stand.
                start_i=-8 if count==6 and j==0 else 0
                end_i=32 if count==6 and j==7 else 24
                for i in range(start_i,end_i):
                    offset=center+(i-11.5)*.593
                    if abs(offset)>half-1.03:continue
                    if count==6 and j in (3,4) and (k>=3 or 4.5<abs(offset)<5.8):continue
                    if count==13 and k<=2 and abs(offset)<5.28:continue
                    y=TY+offset
                    bar(x-.093,y,base,.165,.416,.19,'steel',bottom=False)
                    left,right=y-.257,y+.257
                    profile=[(x+.219,base+.116),(x+.219,base+.208),(x-.129,base+.187),
                             (x-.215,base+.579),(x-.269,base+.566),(x-.199,base+.117)]
                    for (a,b),(c,d) in zip(profile,profile[1:]):
                        face(mat,[(a,left,b),(a,right,b),(c,right,d),(c,left,d)])
                    if i in (0,23) or abs(offset)>half-1.7:
                        for v in (left,right):
                            for ids in [(0,1,2,5),(2,3,4,5)]:face(mat,[(profile[n][0],v,profile[n][1]) for n in ids])

# The west ribs turn out over the blue centre seats, leaving the red ends in the open.
# x and z of the back flange, then offset of the inner flange. One continuous section.
profile=[(109.05,4.88,1.14,0),(108.47,6.4,1,.04),(107.62,8.13,.94,-.09),
         (107.03,9.85,1.14,-.16),(106.88,11.48,1.33,-.26),(107.11,12.95,1.44,-.39),
         (107.67,14.39,1.49,-.64),(108.61,15.69,1.26,-1.02),(109.86,16.69,1.08,-1.28),
         (111.64,17.48,.78,-1.46),(113.71,17.99,.48,-1.57),(116.27,18.31,.28,-1.47),
         (119.64,18.51,.1,-1.32),(123.62,18.58,.04,-1.04),(128.45,18.5,0,-.79),
         (133.08,18.22,0,-.58),(137.52,17.84,0,-.37)]
def canopy(z):
    # Eleven translucent bays. Sweep tapered ribs along a smooth return
    # behind the seats, with a shallow camber along the length of the fascia.
    mesh.palette.update(standiron='504047',standweb='65545a',standcap='958e91',
                        standlight='f0ead8',standpurlin='594d4f')
    pitch=5.98
    def section_at(t):
        k=int(t)
        if k>=len(profile)-1:return profile[-1]
        s=t-k
        a,b,c,d=[profile[max(0,min(i,len(profile)-1))] for i in (k-1,k,k+1,k+2)]
        return [b[j]+.5*s*((c[j]-a[j])+s*((2*a[j]-5*b[j]+4*c[j]-d[j])
                +s*(3*b[j]-a[j]-3*c[j]+d[j]))) for j in range(4)]
    def at(t,y,r=0,dh=0):
        x,h,u,v=section_at(t)
        span=abs(y)/(5.5*pitch)
        # At the two tips the beams recede; the roof springs from the same
        # level landing over the monitoring centre along its entire length.
        x-=2.59*span**2*max(0,(t-9)/7)**2
        h+=min(1,t/6)*(.72-1.27*span**2)+max(0,t-13)*.239
        return (x+r*u,TY+y,z+h+r*v+dh)
    def rib(y,end=False):
        w=.358 if not end else .431
        def point(k,side,soffit):
            t=k/2
            # Peak at the tip, thinner towards the middle of the overhang.
            tip=max(0,t-15)
            return at(t,y+side*w*(.93+.2*soffit),soffit,.46*tip*(1-soffit))
        for k in range(32):
            for s in (-1,1):
                face('standcap' if end else 'standweb',
                     [point(k,s,0),point(k+1,s,0),point(k+1,s,1),point(k,s,1)])
            for t in (0,1):
                face('standcap' if t==0 else 'standiron',
                     [point(k,-1,t),point(k,1,t),point(k+1,1,t),point(k+1,-1,t)])
        for k in (0,32):
            face('standcap',[point(k,-1,0),point(k,1,0),point(k,1,1),point(k,-1,1)])
    for j in range(12):
        y=(j-5.5)*pitch
        rib(y,j in (0,11))
        if j==11:break
        def membrane(t,b,extra=0):
            bulge=.41*math.sin(math.pi*b)
            a,m,h=at(t,y+.289+(pitch-.578)*b,.195)
            return (a-bulge*min(1,max(0,(10-t)/6)),m,
                    h+bulge*min(1,max(0,(t-4)/5))+extra)
        for i in range(6,32):
            for k in range(6):
                face('standlight' if i>=24 else 'panel',
                     [membrane(t,b) for t,b in ((i/2,k/6),(i/2,(k+1)/6),
                           ((i+1)/2,(k+1)/6),((i+1)/2,k/6))])
        # The skylights sit between the purlins. Deep folded ribs protect
        # the leading edge, followed by the curved fascia of each bay.
        for i in range(8,33):
            t=i/2
            if i<21 and i%2:continue
            tube(at(t,y+.22,.33),at(t,y+pitch-.22,.33),.105 if i<25 else .083,'standpurlin',6)
        for b in (.22,.78):
            for k in range(22,32):
                tube(membrane(k/2,b,-.102),membrane((k+1)/2,b,-.102),.081,'standiron',6)
        for k in range(6):
            a,b=k/6,(k+1)/6
            face('sheet',[membrane(16,a,-.18),membrane(16,b,-.18),
                          membrane(16,b,.121),membrane(16,a,.121)])
            tube(membrane(16,a,-.171),membrane(16,b,-.171),.056,'zinc',6)
        # Rear bracing follows the diagonal seams visible from the street.
        for i in range(12):
            def bias(k):
                t=k/12
                a,m,h=membrane(3+6*t,t)
                return a-.17,m,h+.22*t
            tube(bias(i),bias(i+1),.197,'strut',6)
        if j in (1,4,6,9):
            px,py,pz=at(14.15,y,1)
            bar(px,py,pz-.54,1.07,.76,.57,'night')
            bar(px,py,pz-.59,.91,.62,.061,'cream')

def back_ramp(z):
    # Only the south side climbs onto the rear concourse.
    x0,x1=100.53,109.88
    def run(y0,y1,h0,h1):
        y0+=TY;y1+=TY;h0+=z;h1+=z
        face('concrete',[(x0,y0,h0),(x1,y0,h0),(x1,y1,h1),(x0,y1,h1)])
        for x in [x0,x1]:
            face('stone',[(x,y0,z-.61),(x,y1,z-.61),(x,y1,h1),(x,y0,h0)])
            # Keep the building side of the level deck open.
            if h0==h1 and x==x1:continue
            u=x+.18 if x==x0 else x-.18
            tube((u,y0,h0+.115),(u,y1,h1+.115),.154,'sheet',6)
            n=math.ceil((y1-y0)/2.28)
            for k in range(n):
                bar(u,y0+(y1-y0)*k/n,h0+(h1-h0)*k/n,.069,.069,1.16,'copperrail')
            for h in (.48,.8,1.14):
                tube((u,y0,h0+h),(u,y1,h1+h),.046,'copperrail',6)
        for k in range(1,round((y1-y0)/3)):
            t=k/round((y1-y0)/3)
            bar((x1+x0)/2,y0+(y1-y0)*t,h0+(h1-h0)*t+.008,x1-x0-.57,.059,.011,'step')
    run(-72,-32,-.025,4.88)
    run(-32,32,4.88,4.88)
    # The north end of the raised terrace stops over the glazed entrance.
    for s in (-1,1):
        bar(x0+.18,TY+s*32,z+4.87,.071,.071,1.18,'copperrail')
        bar(x1-.18,TY+s*32,z+4.87,.071,.071,1.18,'copperrail')
        if s<0:hedge(98.6,TY+s*51,1.65,36,.86)
    hedge(98.8,TY,1.94,52,1.16)
    # Solid parapet returns to the ends of the level deck with louvres below.
    bar(100.68,TY,z+4.87,.39,63.95,1.13,'concrete')
    sign=Front(100.477,TY+26.68,z,-math.pi/2)
    sign.letters(0,.045,5.46,7.12,.74,'体质监测中心','navy')
    for k in range(11):bar(100.46,TY,z+1.27+k*.31,.22,63.9,.119,'zinc')

def monitor(z):
    # DSC 2579 and 2589. North-facing doors, louvres, pale paving bands
    # and a return screened by a hedge. No raised deck on this approach.
    f=Front(105.2,TY+32,z,math.pi)
    f.beam(0,-1.31,-2.11,9.35,2.66,6.97,'slate')
    glass(f,0,.17,-1.45,9.16,4.89,14,2,'smoke','alum',.086)
    glass(f,1.79,.32,-1.46,3.23,2.69,4,1,'spandrel','edge',.084)
    for k in range(12):f.beam(0,.39,1.36+k*.21,9.44,.42,.088,'zinc')
    for u in range(-4,5,2):f.beam(u,.42,1.36,.07,.46,2.45,'clad')
    f.beam(0,.22,3.85,9.64,1.12,1.18,'pebble')
    f.beam(0,.17,5.03,9.86,1.36,.12,'post')
    f.letters(0,.85,4.43,6.96,.74,'体质监测中心','navy')
    f.rail(-4.21,4.21,-.19,5.11,6)
    f.beam(0,2.09,-2.03,9.36,4.2,.56,'stone')
    mesh.palette.update(redpave='a36a54',border='d8c8ab')
    def h(t):return -1.47+1.49*t
    def point(u,t,dh=0):return f.pt(u,4.17+35.83*t,h(t)+dh)
    for k in range(16):
        a=k/16;b=(k+1)/16
        for p,q,m in [(a,b-.005,'redpave'),(b-.005,b,'border')]:
            face(m,[point(-4.63,p),point(-4.63,q),point(4.63,q),point(4.63,p)])
        for s in (-1,1):
            x=s*4.63
            face('concrete',[point(x,a,-.21),point(x,b,-.21),f.pt(x,4.17+35.83*b,.22),f.pt(x,4.17+35.83*a,.22)])
    for s in (-1,1):
        f.beam(s*4.88,20.3,-2.15,.58,40.4,2.41,'stone')
        f.beam(s*4.88,20.3,.26,.62,40.4,.14,'clad')
        if s>0:
            f.beam(5.87,20.5,-1.82,1.91,39.15,2.67,'hedge')
            for i in range(13):tree(98.76,TY+33+i*3,1.31)
    for k in range(6):
        f.beam(-5.06,6.3+k*5.11,.25,.13,.13,.69,'post')
    # Close the bottom of the long grandstand wall at the planted cut.
    bar(110.39,TY+48,z-2.44,1.48,33.2,2.64,'concrete')

def pave(pic):
    from landscape import fill,line
    d=ImageDraw.Draw(pic)
    fill(pic,forecourt,'#bdbab0')
    for v in range(45,73,4):line(d,[xy(-29,v),xy(36,v)],'#8e9090',.44)
    for u in range(-28,36,5):line(d,[xy(u,44),xy(u,72)],'#888b8b',.46)
    for s,u in [(-1,-28.4),(1,38.9)]:
        fill(pic,pad(u-2.27,47,u+2.27,69),'#83a05d')
        line(d,[xy(u+s*2.9,64),xy(s*39,30),xy(s*40,-46),xy(s*38,-83)],'#c8c3b6',3.35)
    fill(pic,pad(-33,-85,-26,-47),'#ada9a0')
    fill(pic,pad(31,-85,40,37),'#bcb8ae')
    line(d,[xy(-35,-45),xy(39,-45)],'#bdb9ae',4)
    import gym32
    for width,color in [(2.84,'#d7c0a1'),(2.41,'#aa5746')]:
        line(d,[xy(*p) for p in gym32.redpath() ],color,width)
    line(d,[xy(0,69),(233,400),(248,390)],'#bcb6a6',4.5)
    fill(pic,box(100.4,TY-73,136.35,TY+73),'#bfb9ae')
    fill(pic,box(95,677,133,717),'#af8370')
    fill(pic,box(95,715,117,728),'#af8370')
    for x in range(97,134,4):line(d,[(x,677),(x,717)],'#cba597',.21)
    for y in range(678,717,4):line(d,[(95,y),(133,y)],'#cba597',.27)
    for y in (681,690,704,712):line(d,[(95,y),(133,y)],'#d7c7b3',.68)
    for s in [-1,1]:
        line(d,[(92,TY+71*s),(104,TY+73*s),(123,TY+76*s),(143,TY+76*s)],'#c3bfaf',4.15)
