"""Local terrain controls in the same ENU grid used by the road surface and trees."""
from nkit import *
import numpy as np
import shapely as sh

def grade():
    X,Y,H=w.X,w.Y,w.H
    def smooth(t):return w.smooth(t)
    def blend(bounds,profile,reach):
        a,b,c,d=bounds
        mask=(X>a-reach)&(X<c+reach)&(Y>b-reach)&(Y<d+reach)
        weights=1-smooth(sh.distance(box(*bounds),sh.points(X[mask],Y[mask]))/reach)
        H[mask]+=(profile(X[mask],Y[mask])-H[mask])*weights

    # Keep both teaching courts level, with a planted transition out of the
    # lower lane. Terminate the split carriageways in sweeping merges, leaving
    # a full through lane below the two bridges, clear of the grand stair.
    def court(x,y):return 1.58+.93*smooth((y-248)/17)
    blend((-113,216,83,363.8),court,23)
    # Let the broad entry stair bridge the rise without burying its bottom steps.
    blend((-27,370,-4,378),lambda x,y:1.24,6)
    # The two ground-level roofed walks follow a common ground datum.
    for xx in (-46.3,15.1):
        blend((xx-5,180,xx+5,211),lambda x,y:1.58,6)
    lanes=w.roads[5.5]
    split=next(ln for ln in lanes if tuple(ln.bounds)==(-51.75,257.64,19.5,258.47))
    lanes.remove(split)
    lanes.extend([LineString([(-51.75,257.64),(-48.8,257.22),(-46.91,255.26),(-45.3,251.12),(-43.53,248.56),(-40.5,246.45)]),
                  LineString([(19.5,258.21),(16.8,257.55),(14.8,255.43),(13.1,250.87),(10.89,248.07),(7.5,246.19)])])
    # A constant bench below the porticos and a col at the end of the lab
    # cross-drives. The main road follows the ridge, each spur falls towards
    # the bridge then returns gently to the inner court.
    def lab(x,y):
        crown=1.38*smooth((x+181)/33)*(1-smooth((x+139)/38))
        height=2.64+.31*(1-smooth((x+208)/26))-.13*smooth((x+137)/28)
        return height+crown*(.45+.55*smooth((y-214)/42))
    blend((-264,208,-109,321),lab,57)
    # Flatten the two loggia courts to the ramp toes. Recover the lab crest
    # over the full approach length, keeping both edges at the same level.
    def westcourt(x,y):
        return np.where(x < -144.67,lab(x,y),2.51+1.51*np.clip((-118-x)/(80/3),0,1))
    blend((-144.67,300,-102,319),westcourt,24)
    blend((74,286,93,340),lambda x,y:2.51,23)
    # End the drives at the paving and clear old walkway markings under
    # the new double-height porticos.
    from sports32 import mesh_lines
    clear=union_all([box(-123,298,-94,330),box(65,298,92,330)])
    for width,lines in w.roads.items():
        lines[:]=[p for route in lines for p in mesh_lines(route.difference(clear))]
    # Bridge approaches taper back to the old north/south roads at the
    # precinct boundary. Hold a common grade across both wheels on the bends.
    def south(x,y):
        return 1.33+1.62*np.clip((y-155)/21,0,1)
    blend((-266,155,-185,181),south,13)
    # Match the northern art school driveway to the upper Wenli motor court.
    # Stay outside the garage cut at the west end.
    def arts(x,y):
        return -.12+np.maximum(3.29*np.clip((x-106)/54,0.,1.),
                              2.56*np.clip((y-124)/50,0.,1.))
    blend((101,112,189,128),arts,16)
    blend((100,124,123,185),arts,14)
    blend((163,109,194,144),lambda x,y:3.17,7)
    bend=next(i for i,ln in enumerate(lanes) if ln.distance(Point(70.52,106.3))<.1)
    lanes[bend]=LineString([(37.39,87.74),(55.83,99.57),(70.52,110.8),(83.52,115.17),
        (95.25,118.41),(105.66,124.45),*list(lanes[bend].coords)[7:]])
    # Do not interpolate the basement excavation into the drive.
    corridor=lanes[bend]
    local=(X>21)&(X<138)&(Y>71)&(Y<201)&~((X>67)&(X<93)&(Y<101))
    x,y=X[local],Y[local]
    influence=1-smooth((sh.distance(corridor,sh.points(x,y))-7.5)/8)
    target=arts(x,y)-.44*smooth((64-x)/28)
    H[local]+=(target-H[local])*influence
    # Keep the cut below the sloping slab through the penultimate grid
    # row. At Y=108 the ramp apron returns flush to the road.
    cut=(Y>102)&(Y<103)&(X>73)&(X<84)
    H[cut]=np.minimum(H[cut],-.55)
    # North of the east running track the road forks below a short grass
    # bank. The west fork gains the full rise in 32 m. A sharper bank is
    # allowed only between the road shoulders, in front of the fence.
    def sports(x,y):
        road=smooth((474-y)/34)
        bank=np.clip((460-y)/(16/3),0,1)
        bank_mix=smooth((x-405)/9)*(1-smooth((x-457)/35))
        rise=road+(bank-road)*bank_mix
        rise+=(1-rise)*smooth((x-405)/5)*smooth((460-y)/5.33)
        rise+=(1-rise)*smooth((x-457)/33)
        return 1.18+1.22*rise
    blend((390,270,509,475),sports,22)
    # Keep the low through road level at the gate. Both routes share this
    # elevation through the junction and separate only beyond the fork.
    blend((375,478,419,498),lambda x,y:1.18,11)
    blend((379,274,391,437),lambda x,y:2.4,14)
    level_lanes()
    assert np.ptp([w.ground(x,y) for x in (412,455,503) for y in (275,344,450)])<.015
    assert not w.street.is_empty

def diagnostics():
    # Report the maximum sampled longitudinal grade and crossfall on each
    # drive. Test the triangulated surface directly, including turns.
    samples={
        'gate4_up':[(405.72,473.26),(403.44,465.19),(399.97,455.64),(399.4,446.73),(399.65,409)],
        'gate4_low':[(396.13,487.21),(401.54,479.33),(405.72,473.26),(413.72,471.35),(453,471.11)],
        'gate4_main':[(364.81,455.96),(396.13,487.21),(405.28,496.85),(423.25,515.36)],
        'lab_south':[(-143.85,262.27),(-164.96,261.43),(-186.73,261.07),(-239,260.57)],
        'lab_north':[(-144.57,309.78),(-192.6,309.57),(-240.59,310.29)],
        'lab_bend':[(-112.11,226.78),(-136.82,252.62),(-143.85,262.27),(-147.97,279.12),(-144.57,309.78),(-143.16,330.24),(-149.22,351.23)],
        'west_class':[(-143.89,314.76),(-123,314.77)],
        'skywalk':[(-67.64,244.91),(-53.24,246.58),(-26.91,246.31),(17.95,246.15),(30.95,243.17)],
        'artDrive':next(list(ln.coords) for ln in w.roads[5.5] if ln.distance(Point(70.52,110.8))<.1),
        'wenli':[(105.66,124.45),(112.4,118.81),(125.26,118.46),(138.68,121.4),(159.95,117.18)]}
    result={}
    for key,path in samples.items():
        uphill=cross=0
        for (x,y),(a,b) in zip(path,path[1:]):
            l=math.hypot(a-x,b-y)
            n=math.ceil(l)
            dx,dy=(a-x)/l,(b-y)/l
            half=1.15 if key=='wenli' else 2.51
            def sample(t,k):return w.ground(x+dx*t-k*dy,y+dy*t+k*dx)
            for k in (-half,0,half):
                heights=[sample(i*l/n,k) for i in range(n+1)]
                uphill=max(uphill,np.max(np.abs(np.diff(heights)))*n/l)
            cross=max(cross,max(abs(sample(i,half)-sample(i,-half)) for i in range(n))/(2*half))
        result[key]=[round(float(uphill)*100,2),round(cross*100,2)]
    return result


def outdoors():
    from detail30 import strip
    mesh.palette.update(fence30='2f675e',grid30='587f72',basalt30='6a6c69',line30='ece5c9',
                        soil30='8d8d63',bank30='798e49',roadgold30='d5a442')
    exclusions.extend([box(392,442,452,486),box(-190,255,-139,265),box(-189,304,-142,314)])
    # North terrace. The stairs are cut into the bank rather than set against
    # an isolated wall. Both ends land on complete rows of the terrain mesh.
    f=Front(420.4,454+2/3,1.18,pi)
    paved(corners(f,-5.11,-2,5.11,5.96),'#b0ac9e')
    paved(corners(f,-6.6,5.27,5.6,13.33),'#b5afa4')
    width=8.61
    f.beam(0,1.083,.48,width+.54,2.185,.75,'basalt30')
    for i in range(7):
        v=2.175+(i+.5)*.452
        h=1.22*(7-i)/7
        f.beam(0,v,-.21,width,.452,h+.21,'basalt30')
        f.beam(0,v+.2,h-.026,width,.051,.035,'stone')
        for s in (-1,1):f.beam(s*4.441,v,-.19,.28,.452,h+.32,'curb30')
    for l,r in [(410,415.81),(425,460)]:
        strip([(l,454.64),(r,454.64)],.22,.09)
        strip([(l,460.16),(r,460.16)],.25,.125)
        for j in range(5):
            y=455.19+j*1.015
            for i in range(int(r-l)):
                x=l+.5+i+.09*(j%2)
                crown(x,y,w.ground(x,y)+.12,.39,.22,('bank30','olive','fern')[(i+j)%3],5)
    # Welded fence changes direction into the west boundary of the track.
    def fence(points):
        for p,q in zip(points,points[1:]):
            length=math.dist(p,q)
            n=max(1,round(length/3.2))
            a=math.atan2(q[1]-p[1],q[0]-p[0])
            g=Front(*p,2.4,a)
            for j in range(n+1):
                u=j*length/n
                g.beam(u,0,-.14,.102,.105,2.96,'fence30')
                if j:
                    for k in range(1,11):
                        g.beam(u-k*length/n/11,0,.13,.014,.018,2.58,'grid30')
            for i in range(12):
                t=.065 if i in (0,11) else .018
                g.beam(length/2,0,.09+.235*i,length,.029,t,'fence30')
    fence([(407.3,418),(407.3,441),(410,449.54),(416.16,453.46)])
    fence([(424.69,453.46),(461,453.46),(484.3,451.02),(498.8,445.16)])
    for s in (-1,1):
        g=Front(420.4+s*4.19,453.46,2.4,pi*.5)
        for v in (-.083,.083):g.beam(-1.41,v,0,2.95,.103,2.73,'fence30')
        for i in range(10):g.beam(-2.8+.29*i,0,.09,.045,.054,2.59,'fence30')
        for h in (.07,1.32,2.67):g.beam(-1.43,0,h,3,.099,.09,'fence30')
    # Sloped inside curb, parking edge and the rounded nose at the fork.
    for pts in [[(396.61,428),(396.54,446.65),(397.13,456.01),(400.72,466.2),(402.42,471.76),(402.36,473.13),(399.15,477.69),(397.52,480.03),(396.33,480.86),(395.07,480.74),(393.83,479.29)],
                [(402.39,439.3),(402.37,446.68),(402.92,455.01),(406.37,464.04),(407.59,467.79),(408.55,469.03),(410.09,469.19),(413.38,468.44),(454,468.22)],
                [(401.87,487.56),(401.12,486.23),(401.57,484.48),(403.92,480.95),(407.45,475.89),(414.28,474.26),(456,474.04)]]:
        strip(pts,.245,.14)
    # Paint and segmented speed strip lie on the low, almost level throat.
    b=Front(400.37,481.05,0,math.atan2(.568,.823))
    for i in range(16):
        u=(i-7.5)*.315
        x,y,_=b.pt(u,0,0)
        b.beam(u,0,w.ground(x,y)-.019,.31,.23,.052,'charcoal' if i%2 else 'roadgold30')
    sign=Front(412.77,462.44,w.ground(412.77,462.44),pi-.29)
    sign.beam(0,0,-.13,.086,.086,3.36,'steel')
    for i in range(4):sign.beam(0,0,.12+.29*i,.096,.096,.151,'vermilion')
    legend(sign,0,.089,2.55,1.66,.48,'消防车道','23497c','f4f5ea')
    legend(sign,0,.089,2.08,1.66,.47,'禁止占用','23497c','f4f5ea')
    for x,y in [(392,465),(396,473),(401,485.5),(409,480),(415,477.2),(424,478),
                (411.6,459.5),(429.8,459),(439,457),(447,460),(391,453),(392,442)]:
        if w.street.distance(Point(x,y))>.88:tree(x,y,3.96)
    for x in range(430,457,9):tree(x,476.49,4.35)
    hedge(397.33,470.4,1.71,7.06,.59)
    hedge(406.76,484.35,6.74,1.73,.54)
    tree(394.56,473.19,4.84)
    tree(408.35,482.21,4.96)
    tree(433.1,462,4.35)
    strip([(387.4,472.97),(391.43,477.1),(393.83,479.29)],.245,.14)
    # Paint the lowered sidewalk crossing on the stem before the fork.
    for i in range(16):
        x,y,_=b.pt((i-7.5)*.315,0,0)
        assert w.paths[5.5].contains(Point(x,y))
    # The lab drives share the exact profile of the existing road, all the
    # way from the ridge junction to the shaded court behind the bridge.
    for i,(south,north,y) in enumerate([(198,226,213.74),(246,275,261.07),(296,323,309.57)]):
        # The ground-level portico and sign are one structure in laboratories().
        if i==0:continue
        mid=261.36 if i==1 else 309.6
        for s in (-1,1):
            outer=262.27 if i==1 else 309.78
            end=-152.59 if i==1 else -151.42
            path=[(-222,y+s*2.96),(-185,y+s*2.96),(-170,mid+s*2.96),(end,outer+s*2.96),(end+2.2,outer+s*3.87),(end+3.18,outer+s*5.12)]
            # Leave the mapped north-south return to lab 1 open.
            if s<0 and i==1:
                strip(path[:3])
                strip([(-161,mid-2.98),*path[3:]])
            else:strip(path)
            for x in (-160,-169,-178,-193,-202):
                yy=mid+s*7.3
                if w.street.distance(Point(x,yy))>1.53:tree(x,yy,2.28)
            light(-158,mid+s*4.19,pi/2,False,4.44)
            hedge(-174,mid+4.55*s,11.36,1.16,.6)
            hedge(-153.97,mid+7.6*s,1.91,6.14,.59)
            for j in range(3):
                x=-172.58-2.54*j
                stripe_y=mid+s*2.39
                bar(x,stripe_y,w.ground(x,stripe_y)+.023,1.26,.092,.014,'line30')
    for x,y in [(-152.42,273.7),(-152.96,282.42),(-152.05,294.37),(-151.61,302.4)]:
        light(x,y,0,False,4.45)


def level_lanes():
    """Fit both shoulders to one profile through each junction. Solve for
    small adjustments to the existing triangular grid, sharing unknowns at
    intersections and constraining the fields, ramp landings and stairs."""
    import scipy.sparse as sparse
    from scipy.sparse.linalg import spsolve
    area=union_all([box(-298,139,112,371),box(32,82,184,191),box(355,240,528,494)])
    fixed=union_all([box(-122,289,-96,340),box(68,290,96,339),
        box(60,89,99,110),box(155,105,192,145),box(409,271,505,454.7),
        box(412,454,446,465.9),box(-31,228,0,248.1),box(-35,265,6,347),
        box(-241,175,-188,182),box(-40,365,10,380)])
    # Let the cross street and drive share a short crest. Hold the low
    # area at the bridge to avoid a false trough just before the crossing.
    crest=box(-151,302,-144.1,316)
    w.H[sh.intersects_xy(crest,w.X,w.Y)]=3.925
    fixed=union_all([fixed,crest,box(-189,300,-178,321)])
    # Hold the projected corners of each landing. The west porch uses the
    # last (-118 m) vertex column in front of its foot.
    vfixed=sh.intersects_xy(fixed,w.X,w.Y).ravel()
    ids={}
    rows,cols,coeff,rhs=[],[],[],[]
    def interp(x,y):
        # Match world.ground's NW-SE diagonal.
        u=(x-w.WEST)/w.step
        v=(w.NORTH-y)/w.step
        i,j=int(u),int(v)
        a,b=u-i,v-j
        k=j*w.H.shape[1]+i
        e=w.H.shape[1]
        return ((k,1-max(a,b)),(k+1,max(a-b,0)),(k+e,max(b-a,0)),(k+e+1,min(a,b)))
    src=w.H.ravel()
    grades=[]
    def constrain(terms,weight):
        target=0
        for point,d in terms:
            for k,a in point:
                target-=a*d*src[k]
                if not a or vfixed[k]:continue
                cols.append(ids.setdefault(k,len(ids)))
                rows.append(len(rhs))
                coeff.append(weight*a*d)
        rhs.append(weight*target)
    for width,lines in w.roads.items():
        for ln in lines:
            if not ln.intersects(area):continue
            if width<5 and ln.distance(Point(138.68,121.4))>.15:continue
            for p,q in zip(ln.coords,list(ln.coords)[1:]):
                length=math.dist(p,q)
                if length<.01:continue
                dx,dy=(q[0]-p[0])/length,(q[1]-p[1])/length
                n=max(1,math.ceil(length/2.35))
                for j in range(n+1):
                    x,y=p[0]+dx*j*length/n,p[1]+dy*j*length/n
                    if not sh.intersects_xy(area,x,y):continue
                    mid=interp(x,y)
                    edge=width*.48
                    for k in (-edge,edge):
                        constrain([(interp(x-k*dy,y+k*dx),1),(mid,-1)],1.65)
                    if j<n:
                        ds=length/n
                        for k in (-edge,0,edge):
                            grades.append((interp(x-k*dy,y+k*dx),interp(x+ds*dx-k*dy,y+ds*dy+k*dx),ds))
                    # Penalize vertical kinks, preserving any constant grade.
                    if 3.4<j*length/n<length-3.4:
                        constrain([(interp(x+3.4*dx,y+3.4*dy),1),(mid,-2),
                                   (interp(x-3.4*dx,y-3.4*dy),1)],1.1)
    # A five-metre grid can miss the peak between profile samples.
    # Bound each terrain edge along the short west loggia approach as well.
    for r in np.flatnonzero((w.Y[:,0]>305)&(w.Y[:,0]<325)):
        for c in np.flatnonzero((w.X[0]>-146)&(w.X[0]<-122)):
            k=r*w.H.shape[1]+c
            grades.append(([(k,1)],[(k+1,1)],w.step))
    active=set()
    for iteration in range(8):
        m=sparse.csr_matrix((coeff,(rows,cols)),shape=(len(rhs),len(ids)))
        delta=spsolve((m.T@m+.53*sparse.eye(len(ids))).tocsc(),m.T@np.asarray(rhs))
        assert np.all(np.isfinite(delta))
        fitted=src.copy()
        fitted[list(ids)]+=np.clip(delta,-.51,.51)
        def value(point):return sum(fitted[i]*a for i,a in point)
        count=len(active)
        for j,(a,b,d) in enumerate(grades):
            if j in active:continue
            dz=value(b)-value(a)
            if abs(dz)<.062*d:continue
            active.add(j)
            constrain([(b,1),(a,-1)],6.2)
            rhs[-1]+=math.copysign(.059*d*6.2,dz)
        if len(active)==count:break
    src[:]=fitted

