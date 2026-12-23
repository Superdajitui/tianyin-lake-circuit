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
annex=pad(-17,-85,32,-51)
forecourt=pad(-32,38,32,72)
apron=box(100,TY-74,136.36,TY+74)
gym_zone=union_all([hall.buffer(2),forecourt,annex,pad(-15,-51,27,-39)])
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
        # Width of the short SW end = 62 m. Keep actual tread depth and rise.
        entrance(z)
        for vs,_,_ in mesh.buffers.values():
            vs[:]=[(*xy((x-X)*62/78,Y-y+9.6),h) for x,y,h in vs]
    with section('Annex'):auxiliary(z)
    with section('SportsPark'):planting()
    z=w.ground(120,TY)
    with section('Pavilion'):pavilion()
    with section('Stand'):grandstand(z)
    with section('Seats'):seats(z)
    with section('Canopy'):canopy(z)
    with section('Ramp'):back_ramp(z)
    with section('Monitor'):monitor(z)
    arch.footprint(hall,20.35)
    arch.footprint(annex,13.8)
    arch.footprint(box(109.1,TY-65,135.6,TY+65),9.55)
    arch.shadows.append((box(106.4,TY-31.8,137.3,TY+31.8),17.6))
    arch.record('Tianjian sports hall',None,20.35)
    arch.record('Tianjian auxiliary hall',None,13.8)
    arch.record('West grandstand',2,18.8)

def folded(f,n,pitch,turn=False):
    # Dark glazed slots between deep silver pleats. They return down the west wall.
    length=n*pitch
    glass(f,0,.17,1.08,length,16.93,n*3,5,'inkglass','night',.137)
    f.beam(0,.28,4.02,length,.3,.25,'night')
    for i in range(n):
        u=(i+.5-n/2)*pitch
        h=.43 if (i>=n-4 and not turn) or (turn and i<3) else 8.46
        b=.74*pitch
        f.beam(u,.84,h,b,1.29,20.24-h,'flutes')
        f.beam(u,1.51,h+.11,b-.17,.084,20.14-h,'sheet')
        for j in range(1,8):
            f.beam(u+b*(j/8-.5),1.566,h+.2,.048,.063,19.98-h,'post')
        f.beam(u,1.56,20.15,b,.19,.133,'edge')
    for j in range(n+1):
        f.beam((j-n/2)*pitch,.26,-.2,.34,.43,8.33,'night')

def gym(z):
    block(hall,z-.57,z+19.62,'night','flutes')
    f=Front(X,Y,z,axis)
    folded(Front(*xy(0,-39.6),z,axis+math.pi),14,62/14)
    for side in (-1,1):
        flank=Front(*xy(side*31,0),z,axis+side*math.pi*.5)
        folded(flank,18,79.2/18,True)
        flank.beam(0,.62,3.98,75.6,.55,.27,'flutes')
    for k in range(-7,8):
        f.beam(k*62/14,0,19.63,.19,79.2,.38,'sheet')
        if k%2:
            f.beam(k*4,0,19.64,1.2,36,.32,'post')
            f.beam(k*4,0,19.96,1.03,35.8,.13,'frost')
            for j in range(-4,5):f.beam(k*4,4*j,20.09,1.09,.12,.07,'edge')
    for v in (-39.6,39.6):f.beam(0,v,19.62,62.2,.34,.63,'sheet')

def entrance(z):
    f=Front(X,Y,z)  # Unscaled millwork in local coordinates, mapped to the SW facade in build().
    f.beam(0,30.46,-.42,78,1.42,4.96,'graphite')
    glass(f,0,31.12,4.41,77.8,12.49,44,4,'blueglass','night',.119)
    # Entrances with metal frames, transoms and a blue band on the doors.
    for k in range(-5,6):
        u=3.72*k
        glass(f,u,31.41,4.69,3.59,3.75,2,1,'inkglass','edge',.089)
        f.beam(u,31.6,5.73,3.56,.09,.084,'aqua')
        for side in [-1,1]:f.beam(u+side*.19,31.63,5.42,.046,.086,.75,'edge')
    f.beam(0,32.85,-.45,77,3.69,5.09,'graphite')
    f.beam(0,32.87,4.64,77,3.73,.13,'tread')
    stair(f,0,34.74,47.6,-.02,4.79,32,'sandstone',False)
    for k in range(32):
        v=34.74+(32-k)*.38
        h=4.79*(k+1)/32-.02
        f.beam(0,v,h-.113,47.58,.032,.067,'stone' if k%4 else 'shade')
        for j in range(-6,6):
            f.beam(3.7*j+(k%2)*1.85,v-.189,h+.014,.022,.365,.009,'step')
    for s in (-1,1):
        f.beam(s*38.7,32.91,9.12,1.19,5.36,10.97,'sheet')
        f.rail(s*31.18-7.32,s*31.18+7.32,34.65,4.78,9)
        # Glazed balustrades with slim metal handrails follow the slope.
        u=s*23.68
        for i in range(9):
            h=4.77-4.79*i/8
            f.beam(u,34.74+1.52*i,h-.15,.08,.096,1.17,'zinc')
            if i<8:
                a=34.74+1.52*i
                face('frost',[f.pt(u,a,h),f.pt(u,a+1.5,h-.59),f.pt(u,a+1.5,h+.22),f.pt(u,a,h+.81)])
        tube(f.pt(u,34.74,5.76),f.pt(u,46.9,.97),.059,'edge',6)
        for i in range(6):
            glass(f,s*(25.17+i*2.36),34.81,1.4,1.68,1.09,2,1,'inkglass','post',.065)
    f.beam(0,33,9.05,78.59,5.21,.79,'sheet')
    f.beam(0,33,16.25,78.59,5.21,3.83,'sheet')
    for k in range(9):f.beam(0,35.635,16.57+.388*k,78.4,.072,.036,'post')
    for k in range(58):f.beam(-36.2+k*.57,31.91,9.84,.143,1.21,6.38,'fin')
    for i in range(4):
        glass(f,2.7+i*9.7,31.51,9.85,3.74,3.18,2,1,'spandrel','edge',.085)
    f.rail(-38.05,38.05,35.21,9.86,40)
    f.letters(21.05,35.821,18.17,26.56,1.92,'天健苑·体育中心','claret')
    for k in range(18):f.beam(-36.4+k*4.28,34.7,16.18,.78,.65,.095,'brass')

def auxiliary(z):
    # Viewed from the athletics field this dark lower building is to the left.
    block(annex,z-.53,z+13.44,'night','graphite')
    f=Front(X,Y,z,axis)
    f.beam(7.5,-68,12.83,50.05,35.1,.95,'dusk')
    for i in range(4):
        f.beam(7.5,-80+i*8,13.78,43,1.78,.33,'post')
        f.beam(7.5,-80+i*8,14.11,42.74,1.49,.091,'frost')
    for u,v,a,length in [(7.5,-85,math.pi,49),(7.5,-51,0,49),(32,-68,math.pi/2,34),(-17,-68,-math.pi/2,34)]:
        edge=Front(*xy(u,v),z,axis+a)
        for k in range(4):
            glass(edge,(k-1.5)*length*.242,.12,8.55,length*.217,2.9,6,1,'blueglass','charcoal',.116)
        for k in (-1,1):glass(edge,k*10,.15,.2,5.76,3.41,4,1,'spandrel','post')
        for j in range(6):edge.beam(0,.12,11.65+.183*j,length,.19,.05,'dusk')
    # Open passage, balcony, twin glazed links and red V struts.
    for side in (-1,1):
        u=6+side*15
        f.beam(u,-45.3,4.04,7.12,11.6,1.08,'graphite')
        f.beam(u,-45.3,9.1,6.6,11.6,3.11,'night')
        edge=Front(*xy(u,-45.3),z,axis+side*math.pi/2)
        glass(edge,0,3.39,9.61,10.42,1.87,8,1,'inkglass','dusk')
        edge.rail(-5.65,5.65,3.55,5.12,8)
        for k in (-1,1):
            tube(edge.pt(0,3.51,5.12),edge.pt(k*4.81,3.51,12.54),.155,'claret',8)
            f.beam(u,-45.3+k*4.5,-.38,5.9,.57,4.49,'night')
        f.beam(u,-45.3,12.21,8.64,11.52,.71,'post')
    # Roof over the inset walk along the side facing the south oval.
    e=Front(*xy(31,-17),z,axis+math.pi/2)
    e.beam(0,3.1,3.93,36,6.25,1.07,'graphite')
    e.beam(0,3.3,13.52,36.51,7.14,.94,'post')
    e.rail(-17.94,17.94,6.12,5,22)
    for i in range(-1,2):
        e.beam(i*12,4.32,-.63,.67,.74,4.58,'graphite')
        for k in (-1,1):tube(e.pt(i*12,5.73,5.02),e.pt(i*12+5.84*k,5.73,13.53),.184,'claret',8)

def planting():
    f=Front(X,Y,w.ground(X,Y),axis)
    for s in (-1,1):
        for k in range(4):tree(*xy(s*27,51+5.4*k),2.7+k*.12)
        for v in (51,65):light(*xy(s*23.7,v),axis+math.pi*.5)
        for k in range(5):f.beam(s*26,49+4.4*k,-.35,1.7,4.44,1.1,'hedge')
    for k in range(13):
        u=(k-6)*3.25
        x,y=xy(u,61.4)
        bar(x,y,w.ground(x,y)-.14,.32,.32,.76,'stone',f.a,f.b)
    for k in range(11):
        x,y=xy(-39.7,-77+k*9.9)
        if min(g.distance(w.Point(x,y)) for g in w.fields.values())>3:
            tree(x,y,3.3,True)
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

def grandstand(z):
    bar(123.42,TY,z-.69,24.29,131.6,3.41,'shade')
    f=Front(135.6,TY,z,math.pi/2)
    for i in range(-8,8):
        glass(f,(i+.5)*8,.085,.28,7.16,2.13,5,2,'spandrel','bone',.092)
    f.beam(0,.18,2.53,131.88,.54,.26,'concrete')
    # Side exits and the glazed timekeeper's booth at the centre.
    for side in (-1,1):
        f.beam(4.8*side,.07,.04,2.41,.56,2.45,'graphite')
        f.beam(4.8*side,.41,.14,2.07,.16,2.06,'night')
    f.beam(0,-3.93,2.73,8.18,4.2,2.35,'shade')
    glass(f,0,-1.77,3,7.74,1.64,9,1,'blueglass','bone')
    f.beam(0,-3.91,5.08,8.62,4.81,.24,'concrete')
    # Mid landing and terrace at the top of the upper tier.
    bar(128.96,TY,z+2.72,2.72,131.45,2.16,'pebble')
    bar(113.46,TY,z+2.72,4.36,131.49,7.49,'pebble')
    for start,count,depth,h,rise in tiers:
        for k in range(count):
            xx=start-depth*(k+.5)
            ht=h+rise*(k+1)
            bar(xx,TY,z+2.72,depth,131.46,ht-2.72,'pebble',bottom=False)
            for j in range(-4,5):
                # Half-step nosings in each aisle.
                bar(xx+depth*.25,TY+j*16,z+ht,depth*.5,1.46,rise*.5,'concrete',bottom=False)
        for j in range(-4,5):
            y=TY+j*16
            for k in range(0,count+1,3):
                bar(start-depth*k,y,z+h+rise*k,.067,.085,.93,'zinc')
            tube((start,y,z+h+.94),(start-depth*count,y,z+h+rise*count+.94),.048,'zinc',6)
    f.rail(-65.64,65.64,.13,2.77,74)
    for j in range(8):
        f.rail(blocks[j]-6.89,blocks[j]+6.89,-5.38,4.91,8)
    rear=Front(111.24,TY,z,-math.pi/2)
    rear.rail(-65.5,65.5,.08,10.22,71)
    # Rear service base, inclined ribbon windows and a continuous upper spandrel.
    rear.beam(0,.65,-.45,130.91,1.57,5.33,'slate')
    for i in range(-7,7):
        glass(rear,(i+.5)*9.1,1.59,.64,7.84,2.65,5,1,'inkglass','flutes',.104)
    rear.beam(0,.92,4.88,130.89,2.01,.59,'pebble')
    rear.beam(0,1.11,8.49,130.98,3.2,1.73,'sheet')
    for k in range(-10,10):
        a=k*6.52
        def pane(u,t,d=0):return rear.pt(u,1.95+t*.79+d,5.42+3.12*t)
        face('inkglass',[pane(a,0),pane(a+6.52,0),pane(a+6.52,1),pane(a,1)])
        for j in range(6):
            v=a+6.52*j/6
            tube(pane(v,0,.06),pane(v,1,.06),.059 if j else .224,'zinc' if j else 'concrete',6)
        tube(pane(a,.52,.071),pane(a+6.52,.52,.071),.049,'post',6)
    # Level doors at the two ends of the ramp landing.
    for side in (-1,1):
        u=side*22.12
        rear.beam(u,2.54,4.87,4.02,.67,3.39,'graphite')
        glass(rear,u,2.93,4.915,3.78,3.26,4,2,'blueglass','edge',.085)
        rear.beam(u,3.47,8.23,4.62,1.94,.17,'flutes')
        rear.beam(u,3.01,5.91,3.77,.11,.096,'aqua')
        for k in (-1,1):rear.beam(u+.19*k,3.12,5.36,.048,.048,.78,'edge')
    # Axial stairs at both ends reach the mid-tier walkway. Keep the rear ramp clear.
    for side in [-1,1]:
        sf=Front(128.96,TY+side*65.72,z,math.pi if side>0 else 0)
        stair(sf,0,.0,2.71,0,4.88,28,'pebble',True)
        for k in range(12):
            bar(114.55+k*1.18,TY+side*65.69,z+2.6,.11,.088,8.55-k*.459,'zinc')
        tube((114.55,TY+side*65.69,z+11.15),(127.6,TY+side*65.69,z+6.12),.068,'zinc',6)

def seats(z):
    # Batched folded seat pans and tilted backrests with aisle gaps.
    for start,count,depth,h,rise in tiers:
        for k in range(count):
            x=start-depth*(k+.56)
            base=z+h+rise*(k+1)
            for j,(center,mat) in enumerate(zip(blocks,colors)):
                if count==6 and j in (3,4):mat='seatred'
                if not(count==6 and j in (3,4)):
                    bar(x-.09,TY+center,base,.155,14.23,.19,'steel',bottom=False)
                for i in range(24):
                    y=TY+center+(i-11.5)*.593
                    if count==6 and abs(y-TY)<4.6 and k>=1:continue
                    if count==6 and j in (3,4):bar(x-.09,y,base,.155,.48,.19,'steel',bottom=False)
                    left,right=y-.257,y+.257
                    profile=[(x+.215,base+.116),(x+.215,base+.209),(x-.129,base+.184),
                             (x-.215,base+.544),(x-.269,base+.537),(x-.2,base+.118)]
                    for (a,b),(c,d) in zip(profile,profile[1:]):
                        face(mat,[(a,left,b),(a,right,b),(c,right,d),(c,left,d)])
                    if i in (0,23):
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
    pitch=6.32
    def at(i,y,t,dh=0):
        x,h,u,v=profile[i]
        return (x+t*u,TY+y,z+h+t*v+dh)
    def rib(y,b,material):
        for i in range(len(profile)-1):
            for j in [-b,b]:
                face(material,[at(i,y+j,0),at(i+1,y+j,0),at(i+1,y+j,1),at(i,y+j,1)])
            for t in (0,1):
                face('capping' if t==0 else 'truss',[at(i,y-b,t),at(i,y+b,t),at(i+1,y+b,t),at(i+1,y-b,t)])
        for i in [0,-1]:
            face(material,[at(i,y-b,0),at(i,y+b,0),at(i,y+b,1),at(i,y-b,1)])
    for j in range(-5,6):
        y=j*pitch
        rib(y,.321,'truss' if abs(j)<5 else 'strut')
        if j==5:continue
        # Curved opaque metal sheets between beams, front glazing and transverse purlins.
        for i in range(3,len(profile)-1):
            for k in range(6):
                def skin(a,b):
                    rise=.37*math.sin(b*math.pi/6)
                    x,m,h=at(a,y+.321+(pitch-.642)*b/6,.103)
                    return x-rise*min(1,max(0,(10-a)/6)),m,h+rise*min(1,max(0,(a-4)/5))
                face('panel' if i<12 or k not in (0,5) else 'frost',
                     [skin(i,k),skin(i,k+1),skin(i+1,k+1),skin(i+1,k)])
        # Bias ribs follow the corrugation around the back of the shell.
        for i in range(3,9):
            def brace(j):
                t=(j-3)/6
                px,py,pz=at(j,y+.32+(pitch-.64)*t,0)
                return px-.39*math.sin(math.pi*t)-.1,py,pz+.38*t
            tube(brace(i),brace(i+1),.205,'strut',6)
        for i in range(9,17):
            p,q=at(i,y+.28,.25),at(i,y+pitch-.28,.25)
            tube(p,q,.092,'strut',6)
        for k in range(6):
            a=y+.32+(pitch-.64)*k/6
            b=a+(pitch-.64)/6
            tube(at(-1,a,.24,.37*math.sin(k*math.pi/6)),
                 at(-1,b,.24,.37*math.sin((k+1)*math.pi/6)),.117,'sheet',6)
        bar(129.5,TY+y,z+17.29,1.28,.71,.58,'night')
        bar(129.5,TY+y,z+17.21,1.14,.55,.08,'cream')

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
    for v in range(57,73,3):line(d,[xy(-31,v),xy(31,v)],'#a6a59f',.26)
    for u in range(-30,31,4):line(d,[xy(u,56),xy(u,72)],'#a6a59f',.26)
    for s in [-1,1]:
        fill(pic,pad(s*27-4,47,s*27+4,69),'#83a05d')
        line(d,[xy(s*34,64),xy(s*39,30),xy(s*40,-46),xy(s*38,-83)],'#c8c3b6',3.35)
    line(d,[xy(-35,-45),xy(39,-45)],'#bdb9ae',4)
    line(d,[xy(0,69),(233,400),(248,390)],'#bcb6a6',4.5)
    fill(pic,box(100.4,TY-73,136.35,TY+73),'#bfb9ae')
    fill(pic,box(95,677,133,717),'#af8370')
    fill(pic,box(95,715,117,728),'#af8370')
    for x in range(97,134,4):line(d,[(x,677),(x,717)],'#cba597',.21)
    for y in range(678,717,4):line(d,[(95,y),(133,y)],'#cba597',.27)
    for y in (681,690,704,712):line(d,[(95,y),(133,y)],'#d7c7b3',.68)
    for s in [-1,1]:
        line(d,[(92,TY+71*s),(104,TY+73*s),(123,TY+76*s),(143,TY+76*s)],'#c3bfaf',4.15)

