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
        for k in range(floors):
            h=.38+k*t
            for s in [-1,1]:
                f.beam(s*l*.322,4.994,h+.12,l*.289,.086,2.46,'smoke')
                f.beam(s*l*.322,5.14,h,l*.299,.51,.149,'bone')
                for r in (.49,.92):f.beam(s*l*.322,5.31,h+r,l*.293,.067,.073,'clad')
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
            for j in range(9):front.beam((j/8-.5)*(l-.4),.39,4.12,.4,.91,16.65,'clad')
            end=Front(*f.pt(l*side/2,0,0),a+side*pi/2)
            end.beam(0,-.2,4.32,19.2,.4,16.51,'clad')
            for u in (-6.05,4.67):
                for j in range(5):
                    end.beam(u,.04,4.55+3.18*j,2.71,.12,2.45,'smoke')
                    end.beam(u,.31,4.33+3.18*j,3.02,.72,.19,'bone')
                    end.beam(u,.64,5.32+3.18*j,2.76,.11,.09,'zinc')
            if side==1 and x==-201:
                for j,c in enumerate('萃园十二幢'):end.letters(.16,.11,18.1-j*1.52,1.16,1.19,c,'gold')
        if x==-175:
            legend(f,-6,9.77,3.04,37,.96,'萃园北区  校园生活服务','962c25','fbd992')
        if x!=-201:
            u=17 if x==-175 else -10
            for s in (-1,1):f.beam(u+s*5.9,11.46,-.36,.77,4.45,5.21,'cyan')
            f.beam(u,11.46,4.32,12.58,4.49,.8,'cyan')
        arch.parapet(g,z+20.22,'clad')
        for k in range(11):f.beam((k-5)*l/11,0,20.25,.13,18.5,.29,'trim')
        register(g,'North 12 / '+str(x),6,20.83)
    f=Front(-140,921,z)
    f.beam(0,-.45,.03,14,18.5,19.98,'reveal')
    glass(f,0,8.96,.22,13.79,19.59,7,12,'sea','eave')
    f.beam(-.3,10.7,4.23,14.58,3.83,.91,'cyan')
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

