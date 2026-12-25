"""Two residence precincts, including the three separate bars of north 12."""
from nkit import *

def gable(x0,x1,y,d,z):
    # Split mono-pitch roofs. The higher slope leaves a short north clerestory.
    a,b=x0-.38,x1+.38
    for v,h,u,k,m in [(-d/2-.4,0,1.23,2.46,'tiles'),(1.23,2.46,1.23,1.45,'eave'),
                       (1.23,1.45,d/2+.44,0,'blue')]:
        face(m,[(a,y+v,z+h),(b,y+v,z+h),(b,y+u,z+k),(a,y+u,z+k)])
    for v in (-d/2-.4,d/2+.44):bar((a+b)/2,y+v,z-.18,b-a,.21,.24,'eave')
    for x in [a,b]:
        face('clad',[(x,y-d/2-.4,z),(x,y+1.23,z),(x,y+1.23,z+2.46)])
        face('clad',[(x,y+d/2+.44,z),(x,y+1.23,z+1.45),(x,y+1.23,z)])
        for v,h,u,k in [(-d/2-.4,0,1.23,2.46),(1.23,1.45,d/2+.44,0)]:
            tube((x,y+v,z+h),(x,y+u,z+k),.126,'eave',5)

def dorm(i,north):
    tags,g=w.buildings[i]
    x0,y0,x1,y1=map(round,g.bounds)
    z=w.ground(*g.centroid.coords[0])
    side=1 if i in (467733220,467729320,467733221,467729322,467729327,467729328,467733899,467733900,467733906,467733907) else -1
    count=3 if i in (467733220,467729320,467733221,467733906,467733903) else 2
    d=16.1 if y1-y0<60 or count==3 else 19.4
    floors=6 if north else 5
    t=3.14
    top=t*floors+.39
    gaps=[]
    for j in range(count):
        y=y0+d/2+(y1-y0-d)*j/(count-1)
        a,b=(x0,x1) if i!=467733903 else [(610,660),(610,648),(578,639)][j]
        shape=box(a,y-d/2,b,y+d/2)
        arch.base(shape,z,z+.39)
        for s in (-1,1):
            f=Front((a+b)/2,y+s*d/2,z,pi if s>0 else 0)
            l=b-a
            panel(f,0,0,.39,l,top-.39,'North' if north else 'East',round(l/3.68)/4,floors)
            for k in range(1,floors+1):f.beam(0,.115,.245+k*t,l,.36,.145,'clad')
            for k in range(-1,2):f.beam(k*l*.331,.147,.26,.39,.41,top-.19,'clad')
        for s in (-1,1):
            f=Front(b if s>0 else a,y,z,s*pi/2)
            f.beam(0,-.06,.39,d,.12,top-.39,'clad' if north else 'cloud')
            for k in range(floors):
                h=.39+k*t
                f.beam(-d*.21,.033,h+.16,d*.28,.07,2.59,'smoke')
                f.beam(d*.13,.033,h+.23,1.66,.08,2.58,'mirror')
                f.beam(-d*.21,.43,h,d*.31,.97,.17,'clad')
                for r in (.58,1.03):f.beam(-d*.21,.87,h+r,d*.28,.075,.068,'trim')
                if not north:f.beam(0,.14,h+2.93,d,.31,.24,'clad')
            for p in (-.36,-.06):f.beam(p*d,.42,.39,.39,.98,top-.38,'clad')
            if north:punched(f,d*.315,.063,top-3.86,4,3,.57)
        if north:gable(a,b,y,d,z+top)
        else:arch.parapet(shape,z+top,'clad')
        if j:gaps.append((prev+d/2,y-d/2))
        prev=y
        arch.footprint(shape,top+1)
    x=x1-5 if side>0 else (614 if i==467733903 else x0+5)
    for lo,hi in gaps:
        l=hi-lo-.09
        f=Front(x,(lo+hi)/2,z,side*pi/2)
        f.beam(0,0,-1.69,l,9.92,top+1.71,'clad' if north else 'tiles')
        exclusions.append(corners(f,-l/2,-30,l/2,-5))
        paved(corners(f,-l/2,-7.8,l/2,-4.94),'#afa99e')
        # Identical pairs of recessed bays on both sides of the link.
        # Keep the door panel and nameplate on the outside face only.
        for face_side in (side,-side):
            bay=Front(x,(lo+hi)/2,z,face_side*pi/2)
            for s in (-1,1):
                u=s*l*.322
                for k in range(floors):
                    h=.38+k*t
                    bay.beam(u,4.994,h+.12,l*.289,.086,2.46,'smoke')
                    bay.beam(u,5.14,h,l*.299,.51,.149,'bone')
                    for r in (.49,.92):bay.beam(u,5.31,h+r,l*.293,.067,.073,'clad')
                    bay.beam(u,5.31,h+.15,.053,.064,.81,'trim')
                for a in (-1,1):bay.beam(u+a*l*.148,5.15,.38,.126,.48,top-.38,'clad')
        for j in range(9):f.beam(l*(j/8-.5),1.01,top+1.56,.32,10.86,.32,'clad')
        for s in [-1,1]:
            f.beam(0,1.01+s*5.34,top+1.73,l+.68,.51,.32,'clad')
            for u in [-.49,0,.49]:f.beam(l*u,1+s*4.81,top,.34,.41,1.84,'clad')
        panel(f,0,5.015,.39,7,2.73,'Alley',.61,1)
        name=tags['name'].replace('翠','萃')
        legend(f,0,5.33,3.19,6.34,.9,name,'3c637c' if north else '325595','fffde8')
        arch.footprint(corners(f,-l/2,-5,l/2,5),top)
    arch.record(tags['name'],floors,top+2)

def north12():
    z=-.8
    paved(box(-218,867,-126,928),'#b5b6ae')
    for x,y,l,a in [(-175,921,58,0),(-201,880,56,0),(-111.5,904,51,-.684)]:
        f=Front(x,y,z,a)
        g=corners(f,-l/2,-9.6,l/2,9.6)
        block(corners(f,-l/2+1,-7.4,l/2-1,6.85),z-.86,z+4.05,'smoke','clad')
        f.beam(0,0,3.86,l+.25,19.6,.46,'clad')
        for k in range(9):
            u=(k-4)*(l-.81)/8
            f.beam(u,9.14,-.6,.53,.63,4.5,'cyan')
            if k!=8:f.panel(u+(l-.81)/16,6.93,.25,(l-.81)/8-.09,3.26,'w5')
        for side in (-1,1):
            front=Front(*f.pt(0,9.6*side,0),a if side>0 else a+pi)
            panel(front,0,0,4.32,l,15.9,'North',round(l/3.48)/4,5)
            for k in range(6):front.beam(0,.15,4.28+3.18*k,l,.38,.23,'clad')
            # DSC 2727–29. Each room has its own reveal behind the pier line.
            bays=round(l/3.48)
            for j in range(bays+1):
                u=(j/bays-.5)*(l-.4)
                front.beam(u,.45,4.12,.35,1.06,16.65,'clad')
                if j==bays or side<0:continue
                for floor in range(5):
                    h=4.32+floor*3.18
                    mid=u+(l-.4)/bays/2
                    front.beam(mid,.54,h,l/bays-.31,1.13,.35,'clad')
                    front.beam(mid,1.02,h+1.06,l/bays-.31,.065,.066,'steel')
                    front.beam(mid,1.02,h+.34,.057,.071,.73,'steel')
                    if (floor+2*j)%3:
                        front.beam(mid+.73,.77,h+.36,1.11,.52,.74,'bone')
                        front.panel(mid+.73,1.04,h+.38,1.03,.69,'ac')
            end=Front(*f.pt(l*side/2,0,0),a+side*pi/2)
            end.beam(0,-.2,4.32,19.2,.4,16.51,'clad')
            if side==1 and x==-201:
                # The gable seen next to the link has one shaft of recessed
                # balconies, a thin window strip and the two lines of lettering.
                for j,c in enumerate('萃园十二幢'):end.letters(-3.02,.09,17.67-j*1.37,1.04,1.08,c,'gold')
                end.beam(2.24,.07,4.32,1.59,.13,16.41,'smoke')
                for u in (-1.03,1.19):end.beam(u,.83,4.31,.32,1.67,16.48,'clad')
                for j in range(5):
                    h=4.34+3.18*j
                    glass(end,.08,.1,h+.14,1.9,2.85,2,2,'smoke','eave',.06)
                    end.beam(.08,.83,h,2.47,1.7,.23,'bone')
                    end.rail(-.88,1.06,1.51,h+.18,4)
                    glass(end,2.24,.19,h+.49,1.31,2.09,2,2,'mirror','post',.056)
                end.beam(.08,.82,20.24,2.57,1.73,.54,'clad')
                for h in (5.1,8.28,11.46,14.64,17.82):
                    for u in (-5.91,6.33):end.beam(u,.012,h,7.36 if u<0 else 6.39,.018,.03,'lintel')
            else:
                for u in (-6.05,4.67):
                    for j in range(5):
                        end.beam(u,.04,4.55+3.18*j,2.71,.12,2.45,'smoke')
                        end.beam(u,.31,4.33+3.18*j,3.02,.72,.19,'bone')
                        end.beam(u,.64,5.32+3.18*j,2.76,.11,.09,'zinc')
        if x==-175:
            legend(f,-6,9.77,3.04,37,.96,'萃园北区  校园生活服务','962c25','fbd992')
        if x!=-201:
            u=17 if x==-175 else -10
            for s in (-1,1):f.beam(u+s*5.9,11.46,-.36,.77,4.45,5.21,'cyan')
            f.beam(u,11.46,4.32,12.58,4.49,.8,'cyan')
        arch.parapet(g,z+20.22,'clad')
        for k in range(11):f.beam((k-5)*l/11,0,20.25,.13,18.5,.29,'trim')
        register(g,'North 12 / '+str(x),6,20.83)
    # Across the open gap, link the recessed ground floors. The roof
    # continues under both overhangs. Keep the yard-facing bays open.
    f=Front(-182.7,900.5,z,pi/2)
    f.beam(0,0,-.35,26.48,5.04,.54,'stone')
    f.beam(0,0,3.61,26.53,5.7,.34,'clad')
    f.beam(0,0,3.95,26.12,5.04,.13,'zinc')
    for s in (-1,1):
        f.beam(0,2.52*s,3.18,26.56,.52,.64,'cyan')
        for i in range(6):
            f.beam(-10.8+4.32*i,s*2.14,.16,.47,.54,3.53,'cyan')
            if s>0 and i not in (2,3):f.beam(-10.8+4.32*i,2.14,.22,.54,.61,.37,'stone')
    glass(f,0,-2.21,.23,21.59,2.94,18,3,'sea','alum')
    for i in range(6):f.beam(-10.8+4.32*i,0,3.46,.32,4.55,.19,'edge')
    for v in (-8.8,-13.5):planter(f,0,v,18.8,3.35,.34)
    arch.footprint(corners(f,-13.24,-2.85,13.24,2.85),4.08)
    # Projecting turquoise entrance at the courtyard end of the covered
    # path. Planted bank and the red-and-gold marker by the south gable.
    for u in (-5.2,5.2):
        f.beam(u,6.09,-.2,.89,8.3,4.41,'cyan')
        f.beam(u,9.79,.13,.96,.27,4.09,'teal')
    f.beam(0,6.12,4.19,11.32,8.34,.73,'cyan')
    f.beam(0,10.34,4.24,11.52,.28,.75,'teal')
    for i in range(7):f.beam((i-3)*1.44,6.35,4,.19,7.56,.19,'steel')
    for u in (-3.91,0,3.91):f.beam(u,6,.06,.3,.37,4.13,'steel')
    f.letters(0,10.55,4.6,5.27,.49,'萃园十二幢','navy')
    f.beam(-1.2,5.49,-.22,15.84,9.92,.35,'pavers')
    f.beam(-12.6,14.61,-.31,14.27,8.52,.71,'stone')
    f.beam(-12.6,14.61,.4,13.86,8.14,.14,'lawn')
    for i in range(8):crown(*f.pt(-6.8-1.63*i,16,.73),1.33,.62,'leaf',8)
    for i,h in enumerate([2.93,4.5,5.17,3.6]):
        f.beam(-12.84+(i-1.5)*.76,14.66,.52,.66,.73,h,'wine')
        f.beam(-12.84+(i-1.5)*.76,15.06,h+.15,.45,.13,.46,'gold')
    # Edge of the garden between the gate and the covered path.
    for k in range(6):
        crown(*f.pt(-15.44+k*1.84,12.2,1.12),1.05,.87,'olive',8)
    for k in range(3):
        f.beam(-8.92+k,14.64,.56,.16,4.22,.026,'stone')
    f=Front(-140,921,z)
    f.beam(0,-.45,.03,14,18.5,19.98,'reveal')
    glass(f,0,8.96,.22,13.79,19.59,7,12,'sea','eave')
    f.beam(-.3,10.7,5.61,14.58,3.83,.91,'cyan')
    for u in [-6.84,6.28]:f.beam(u,10.69,-.2,.98,3.84,5.83,'cyan')
    glass(f,0,9.27,.13,11.56,4.38,8,2,'smoke','post')
    f.beam(0,10.34,3.88,12.01,3.94,.46,'steel')
    arch.footprint(box(-147,912,-133,930),20)
    for u in (-213,-193,-159,-136):
        tree(u,864,3.61)
        hedge(u,866,7,1.22)

def build():
    with section('North12'):north12()
    groups={'CuiDorm':[467733220,467729320,467733221,467729321,467729322,*range(467729324,467729329)],
            'RunDorm':list(range(467733897,467733908))}
    for k,ids in groups.items():
        with section(k):
            for i in ids:dorm(i,k=='CuiDorm')
    return set(sum(groups.values(),[]))

