"""Three buildings at the lake junction by gate 5, in original map footprints."""
from nkit import *

LOW,WEST,EAST=918685942,918685943,918685944
levels={LOW:2.73,WEST:2.73,EAST:4.36}
mesh.palette.update(g5pane='345063',g5shade='203441',g5wall='eeeade',
        g5steel='839097',g5slats='b1b9b9',g5lime='8bbd43',g5leaf='45733e',
        g5court='b19a86',g5roof='aaa497',g5rib='666d73',g5screen='d2d3c6')

def frame(key):
    g=w.polys[key]
    a,b=list(g.exterior.coords)[:2]
    return Front(*g.centroid.coords[0],levels[key],math.atan2(b[1]-a[1],b[0]-a[0])-pi/2)

def grade(bench):
    for key,h in levels.items():bench(w.polys[key].buffer(1.5),h,9)
    # These two mapped service road ends go to the courtyard, not inside it.
    for key in (EAST,WEST):
        g=frame(key)
        assert .91<g.a<.95 and g.b<0

def faces(f,half,depth):
    angle=math.atan2(f.b,f.a)
    for i in range(4):
        d,width=(depth,half) if i%2==0 else (half,depth)
        a=angle+i*pi/2
        yield i,Front(f.x+math.sin(a)*d,f.y-math.cos(a)*d,f.z,a),2*width

def shop(g,width,bottom,height):
    # Recessed glazing, with alternating green glass spandrels on the ground floor.
    n=round(width/1.53)
    glass(g,0,.11,bottom,width,height,n,1,'g5shade','g5steel',.069)
    for j in range(n):
        u=((j+.5)/n-.5)*width
        if j%11 in (1,3,4,8,9):
            g.beam(u,.24,bottom+.07,width/n-.09,.1,height-.11,
                   'g5lime' if j%11 in (3,8) else 'g5leaf')

def plant_room(f,x,v,z,length,depth):
    g=Front(*f.pt(x,v,z),math.atan2(f.b,f.a))
    g.beam(0,0,0,length,depth,3.84,'g5shade')
    for side,b,l in faces(g,length/2,depth/2):
        glass(b,0,.075,.16,l,3.33,max(3,round(l/1.3)),1,'g5pane','g5steel',.09)
        for j in range(round(l/1.48)+1):
            b.beam(-l/2+j*l/round(l/1.48),.26,.02,.27,.45,3.94,'graphite')
        for j in range(4):b.beam(0,.233,3.12+j*.17,l,.21,.083,'g5slats')
    g.beam(0,0,3.82,length+.34,depth+.34,.22,'g5rib')

def hotel(key):
    f=frame(key)
    west=key==WEST
    # Set the upper floors back from the projecting podium on the west block.
    h=5.07 if west else 4.57
    mid=Front(*f.pt(0,3.08 if west else 0,0),math.atan2(f.b,f.a))
    depth=23.36 if west else 27.16
    f.beam(0,0,-1.36,48.2,55.9,h+1.36,'g5wall')
    for i,g,l in faces(f,24.1,27.95):
        if not west and i==2:
            g.beam(0,.12,.09,l,.33,h-.12,'g5wall')
            for u in (-12,8):
                glass(g,u,.37,h-1.31,14.41,.57,9,1,'g5shade','g5rib',.046)
            continue
        glass(g,0,.23,.16,l,h-.32,round(l/1.68),2,'g5shade','zinc',.075)
        for j in range(10):
            g.beam((j/9-.5)*l,.62,-.36,.74,1.41,h+.48,'g5wall')
    if west:
        # Garden terrace atop a slotted base. Deep colonnade at the front.
        f.beam(0,-25.41,-.59,51.38,10.18,5.52,'g5rib')
        f.beam(0,-25.54,4.91,51.67,10.71,.26,'g5court')
        for i in range(27):
            u=-24+i*1.85
            f.beam(u,-30.59,.43,.86,.31,3.68,'g5shade')
            f.beam(u+.52,-30.86,.41,.23,.63,3.84,'g5steel')
        for i in range(6):
            v=-25.24+i*7.61
            f.beam(-27.52,v,4.76,4.11,5.65,.34,'g5wall')
            for j in (-2.55,2.55):
                for k in (-29,-26):
                    f.beam(k,v+j,-.74,.21,.22,5.67,'g5slats')
            f.beam(-27.51,v,.02,3.97,5.35,.42,'g5leaf')
            for j in range(4):crown(*f.pt(-27.5,v-2+j*1.32,.53),.69,.43,'lime',7)
        f.beam(-20.1,-27.81,5.16,8.63,1.46,.52,'g5rib')
        f.beam(-20.1,-27.8,5.68,8.59,1.39,.25,'leaf')
    # Four stepped ribbons run around the corners. Each floor alternates
    # projecting white panels, dark corner glazing and banks of vertical fins.
    base=h
    for k in range(4):
        z=base+3.91*k
        mid.beam(0,0,z,47.32,depth*2,3.93,'g5shade')
        for i,g,l in faces(mid,23.66,depth):
            if not k and west:shop(g,l,z+.03,3.79)
            else:glass(g,0,.093,z+.06,l,3.56,round(l/1.56),1,'g5pane','g5rib',.074)
            g.beam(0,.52,z+3.31,l+2.01,1.11,.64,'g5wall')
            for j in range(6):
                u=(j-2.5)*l/6
                style=(j+3*k+2*i+int(west))%7
                if not k and west:
                    g.beam(u-l/12,.54,z,.29,1.34,3.4,'g5wall')
                elif style in (0,2,5):
                    n=round(l/6/.51)
                    for a in range(n):
                        g.beam(u+((a+.5)/n-.5)*l/6,.78,z+.018,.12,.95,3.43,'g5slats')
                elif style in (1,3):
                    g.beam(u,.76,z+2.42,l/6,.92,1.33,'g5wall')
                    g.beam(u-l/12+.23,.74,z,.46,.96,2.46,'g5wall')
                elif style==6:
                    g.beam(u,1.1,z+.07,l/6,2.42,.24,'g5wall')
                    g.rail(u-l/12,u+l/12,2.17,z+.29,5)
                    g.beam(u+l/12-.36,.96,z,.72,1.99,3.6,'g5wall')
                else:g.beam(u,.61,z+.06,l/6,.96,.99,'g5wall')
    z=h+15.64
    mid.beam(0,0,z,51.35,2*depth+4.4,.58,'g5wall')
    mid.beam(0,0,z+.58,50.56,2*depth+3.67,.06,'g5roof')
    for i,g,l in faces(mid,25.53,depth+2.06):
        g.beam(0,0,z+.54,l,.29,.46,'g5wall')
    if west:
        plant_room(mid,-13,5,z+.64,8.23,9.44)
        plant_room(mid,13,-8,z+.64,8.68,7.64)
    else:plant_room(mid,0,-3,z+.64,15,10.13)
    for v in (-15.41,14.59):
        for u in range(-18,19,3):
            mid.beam(u,v,z+.64,2.71,2.11,1.12,'g5slats')
            mid.beam(u,v,z+1.76,2.07,1.89,.069,'g5rib')
            for e in (-.52,.52):
                tube(mid.pt(u+e,v,z+1.8),mid.pt(u+e,v,z+1.92),.445,'graphite',8)
    register(w.polys[key],'Gate 5 west' if west else 'Gate 5 east',5,z+4.68)

def pavilion():
    f=frame(LOW)
    f.beam(0,0,-.88,26.6,33.21,10.67,'g5shade')
    f.beam(0,0,-.52,27.82,34.55,1.03,'clad')
    for i,g,l in faces(f,13.3,16.605):
        shop(g,l,.52,3.94)
        if i==3:
            glass(g,5,.54,.52,7.81,8.28,6,3,'g5shade','g5slats')
            g.beam(5,1.71,4.07,8.51,3.66,.32,'clad')
            stair(g,5,1.21,7.78,0,.51,3,'pavers',False)
        # Perforated folded screen; the diagonal folds alternate between
        # inclined and vertical slots on each side of the corner.
        g.beam(0,.47,4.22,l+1.86,.99,.28,'g5rib')
        g.beam(0,.47,10.41,l+1.86,.99,.28,'g5screen')
        n=round((l+1.87)/.303)
        for j in range(n):
            u=(l+1.87)*((j+.5)/n-.5)
            if i==3 and 1.1<u<8.9:continue
            for r in range(3):
                h=4.44+r*2
                t=(-1 if r%2 else 1)*math.sin(pi*(j+.5)/8)
                tint='g5slats' if (j//8+r)%2 else 'g5screen'
                a,b=u+.277*t,u-.277*t
                c,d=1.222+.144*t,1.222-.144*t
                face(tint,[g.pt(a-.105,c,h),g.pt(a+.105,c,h),g.pt(b+.105,d,h+2),g.pt(b-.105,d,h+2)])
                face('g5steel',[g.pt(a+.105,c,h),g.pt(a+.105,.88,h),g.pt(b+.105,.88,h+2),g.pt(b+.105,d,h+2)])
    f.beam(0,0,9.63,27.55,34.47,1.13,'g5rib')
    f.beam(0,0,10.76,25.17,32.44,.46,'g5roof')
    for k in range(1,5):f.beam((k-2.5)*5.03,0,11.22,.076,32.32,.024,'step')
    for k in range(1,6):f.beam(0,(k-3)*5.42,11.22,25.06,.073,.031,'step')
    register(w.polys[LOW],'Gate 5 pavilion',2,11.24)

def build():
    for key,label in [(EAST,'LakeEast'),(WEST,'LakeWest'),(LOW,'LakeLobby')]:
        g=w.polys[key]
        exclusions.append(g.buffer(4.92))
        paved(g.buffer(4.34,join_style='mitre'),'#bcb7ae')
        with section(label):
            if key==LOW:pavilion()
            else:hotel(key)
    with section('LakeCourt'):
        west,low=frame(WEST),frame(LOW)
        p,q=low.pt(3.25,16.53,0)[:2],west.pt(3,-30.41,0)[:2]
        f=front(*p,*q,levels[LOW])
        l=math.dist(p,q)
        paved(corners(f,-l/2,-4,l/2,4))
        f.beam(0,0,4.41,l,4.26,.54,'g5wall')
        f.beam(0,0,4.95,l,3.88,.12,'g5roof')
        for s in (-1,1):
            f.rail(-l/2,l/2,s*2.08,5.06,round(l/1.69))
            for i in range(1,4):
                f.beam((i/4-.5)*l,1.88*s,-1.61,.33,.33,6.12,'g5steel')
        # Forecourt and narrow paths return to the road along both lawns.
        paved(corners(low,-20.2,-9,-13.54,11))
        paved(corners(low,-20.21,-7,-14,2.3),'#999a98')
        for u,v in [(-22,8),(-23,-13),(19,13)]:
            x,y=low.pt(u,v,0)[:2]
            if w.street.distance(Point(x,y))>3:
                tree(x,y,2.49)
        for j in range(6):
            x,y=west.pt(-32.32,22-j*7.2,0)[:2]
            if w.street.distance(Point(x,y))>3:tree(x,y,2.22)
    return {LOW,WEST,EAST}

