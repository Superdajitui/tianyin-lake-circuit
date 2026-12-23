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
X,Y=281,471
TY=w.fields[587857401].centroid.y
hall=box(X-39,Y-30,X+39,Y+30)
annex=box(334,478,371,505)
forecourt=Polygon([(239,447),(239,411),(249,404),(300,404),(323,426),(323,445)])
apron=box(100,TY-74,136.36,TY+74)
gym_zone=union_all([hall.buffer(3),forecourt,annex,box(319,475,340,510)])
# Use separate elevation pads. Do not flatten the track or touch the racing data.
def grade():
    for area,h in [(gym_zone,1.5),(apron,-.91)]:
        w.H+=(h-w.H)*(1-w.smooth(w.distance(area.buffer(2))/10))
    assert min(hall.distance(field) for field in w.fields.values())>3
    assert not any(gym_zone.intersects(g) for kind,g in w.sports.values())
    assert not any(gym_zone.intersects(ls) for width,paths in w.roads.items() if width>=5.5 for ls in paths)
    # Clear the diagonal paths on the old footprint. New paths enter from the south.
    clip=union_all([gym_zone.buffer(.9),apron])
    for width,paths in w.roads.items():
        if width>=5:continue
        paths[:]=[p for route in paths for p in mesh_lines(route.difference(clip))]
    exclusions.extend([gym_zone.buffer(5),apron.buffer(3),Polygon([(213,505),(374,505),(259,607),(223,618),(202,566)]),
                       box(246,378,316,440),box(94,521,139,688)])
def mesh_lines(g):
    if g.geom_type=='LineString' and g.length>.4:yield g
    for child in getattr(g,'geoms',[]):yield from mesh_lines(child)

def build():
    z=w.ground(X,Y)
    with section('SportsCentre'):gym(z)
    with section('SouthSteps'):entrance(z)
    with section('Annex'):auxiliary(z)
    with section('SportsPark'):planting()
    z=w.ground(120,TY)
    with section('Stand'):grandstand(z)
    with section('Seats'):seats(z)
    with section('Canopy'):canopy(z)
    with section('Ramp'):back_ramp(z)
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
    folded(Front(X,Y+30,z,math.pi),17,78/17)
    for side in (-1,1):
        f=Front(X+side*39,Y,z,side*math.pi*.5)
        folded(f,13,60/13,True)
    # Low-slope standing seam roof with linear skylights and end upstands.
    for i in range(18):
        x=X-39+i*78/17
        bar(x,Y,z+19.65,.18,59.8,.39,'sheet')
        if i<17:
            for side in (-1,1):
                bar(x+2.26,Y+side*12.8,z+19.62,.15,25.34,.13,'edge')
            if i%3==1:
                bar(x+2.29,Y,z+19.81,1.24,26,.26,'post')
                bar(x+2.29,Y,z+20.07,1.01,25.65,.06,'frost')
                for k in range(-3,4):bar(x+2.29,Y+k*3.8,z+20.13,1.04,.089,.06,'zinc')
    for y in [Y-30,Y+30]:bar(X,y,z+19.62,78.2,.34,.63,'sheet')

def entrance(z):
    f=Front(X,Y,z)  # +v is true south, -Y. The track is behind the north face.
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
    bar(352.5,491.5,z+12.86,38.33,28.34,.97,'dusk')
    for i in range(4):
        bar(352.5,482+i*6.32,z+13.83,31,1.76,.33,'post')
        bar(352.5,482+i*6.32,z+14.16,30.76,1.59,.089,'frost')
    for x,y,a,length in [(352.5,505,math.pi,37),(352.5,478,0,37),(371,491.5,math.pi/2,27),(334,491.5,-math.pi/2,27)]:
        f=Front(x,y,z,a)
        for k in range(4):
            glass(f,(k-1.5)*length*.242,.12,8.55,length*.217,2.9,6,1,'blueglass','charcoal',.116)
        for k in (-1,1):glass(f,k*10,.15,.2,5.76,3.41,4,1,'spandrel','post')
        for j in range(6):f.beam(0,.12,11.65+.183*j,length,.19,.05,'dusk')
    # Two stacked links enclose an open passage at grade.
    bar(327,496.6,z+4.05,15.02,8.2,1.07,'graphite')
    bar(327,496.6,z+9.29,15.03,6.14,2.79,'night')
    for s in (-1,1):
        f=Front(327,496.6+s*3.1,z,0 if s<0 else math.pi)
        glass(f,0,.03,9.82,13.67,1.61,10,1,'inkglass','dusk')
        f.rail(-6.4,6.4,.9,5.12,8)
        tube((321,496.6+s*2.95,z+9.3),(326,496.6+s*2.95,z+5.1),.13,'post')
        for x in [322,332]:bar(x,496.6+s*3,z-.56,.51,.55,4.66,'dusk')
def planting():
    for s in (-1,1):
        for k in range(3):
            x=X+s*(30.46+4.31*k)
            tree(x,414.2,3.01+k*.18,True,True)
        hedge(X+s*31.15,418.2,11,1.63,.86)
        for y in [427,438]:light(X+s*37.1,y,math.pi*.5)
    for x in [245,257,267,301,318,344,363]:
        y=507 if x<322 else 511
        tree(x,y,2.6 if x<322 else 3.12,True)
        hedge(x,y+2.7,7.9,1.7,.93)
    for x,y in [(251,523),(278,519),(305,514),(313,519),(325,523)]:
        hedge(x,y,9.5,2.2,.95)
    for k in range(14):
        x=255+4*k
        bar(x,410.55,1.49,.33,.33,.61,'stone')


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
    # Continuous, solid ramps to the 4.88 m rear concourse, not a floating slab at the gym.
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
    run(32,72,4.88,-.025)
    for s in (-1,1):
        bar(x0+.18,TY+s*32,z+4.87,.071,.071,1.18,'copperrail')
        bar(x1-.18,TY+s*32,z+4.87,.071,.071,1.18,'copperrail')
        hedge(98.6,TY+s*51,1.65,36,.86)
    hedge(98.8,TY,1.94,52,1.16)

def pave(pic):
    from landscape import fill,line
    d=ImageDraw.Draw(pic)
    fill(pic,forecourt,'#bdbab0')
    for y in range(407,422,3):line(d,[(244,y),(297+y-404,y)],'#a6a59f',.21)
    for x in range(249,305,4):line(d,[(x,407),(x,420)],'#aea69b',.25)
    for y in (410,421,436):line(d,[(220,y+8),(239,y)],'#c3bdad',3.3)
    for s in [-1,1]:fill(pic,box(X+31*s-6,412,X+31*s+6,417.47),'#879c59')
    line(d,[(274,407),(285,395)],'#bfbcb5',4)
    line(d,[(241,442),(235,462),(233,481),(246,495),(262,505),(280,509),(303,505),(326,513),(336,518)],'#cdc5b4',3.5)
    line(d,[(327,512),(327,478),(332,457),(340,449)],'#c9c5b9',3.5)
    fill(pic,box(100.4,TY-73,136.35,TY+73),'#bfb9ae')
    for s in [-1,1]:
        line(d,[(92,TY+71*s),(104,TY+73*s),(123,TY+76*s),(143,TY+76*s)],'#c3bfaf',4.15)

