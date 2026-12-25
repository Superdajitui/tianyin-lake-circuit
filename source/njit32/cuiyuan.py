"""Cuiyuan dining hall, Zhixin service building, link and parcel centre.
OSM fixes plan dimensions. Storeys and facade spacing are photographic estimates.
"""
import math
from shapely import box, union_all
from mesh import bar, wall, cap, block, face
from architecture import footprint, record, parapet
from world import ground, polys
from cykit import Front, section, pier, tube, finishes, finish_atlas

RIGHT=math.pi/2
REPLACED={432338104,432338102,1001912225,1001912243,551671148,1001927679,1001912242}

def mast(x,y,h,scale=1):
    t=h+scale*5.5
    tube((x,y,h),(x,y,t+.9),.085,'steel')
    tube((x,y,t-.84),(x,y,t+.28),.154,'bone')
    for j in range(3):
        a=2*math.pi*j/3
        u,v=math.cos(a),math.sin(a)
        tube((x+u*1.5,y+v*1.5,h),(x,y,t-1.9),.041,'shade',5)
        bar(x+u*.41,y+v*.41,t-2.9,.36,.22,1.08,'chalk',v,-u)

def tower(x,y,z,w,depth,high,side=0):
    # Protruding salmon tiled stairwell, vertical glazed stair landings and
    # the two nine-light groups seen from the plaza and the east lawn.
    f=Front(x,y,z,side)
    f.beam(0,-depth/2,-.62,w,depth,high+.62,'bone',False)
    f.beam(.57,.08,-.22,w*.52,.22,high+.22,'clay')
    for d in [high-4,high-9.6]:
        for i in range(-1,2):
            for j in range(3):
                u=.57+i*1.19
                f.beam(u,.216,d+j*1.14,.57,.09,.56,'chalk')
                f.beam(u,.275,d+.063+j*1.14,.445,.05,.435,'dusk')
    for i in range(4):
        h=.42+i*(high-.8)/4
        for u,l in [(-w*.325,w*.27),(w*.425,w*.118)]:
            f.panel(u,.05,h,l,(high-.8)/4-.66,'w4')
    f.beam(0,-depth/2,high,w+.18,depth+.18,.17,'chalk')
    for s in (-1,1):
        end=Front(*f.pt(w*s/2,-depth/2,0),side+s*RIGHT)
        end.beam(0,.05,-.27,depth*.69,.18,high-.51,'clay')
        for level in range(3):
            for j in range(-1,2):
                end.beam(j*1.03,.169,high-2-level,.46,.085,.48,'bone')
                end.beam(j*1.03,.23,high-1.95-level,.36,.052,.37,'dusk')

def service():
    z=2.0
    f=Front(-16,506.4,z)
    # Only the upper storeys span the 19 m opening. Larger mass of the central
    # wing, shorter side wings and inset ground-floor retail are separate solids.
    upper=box(-89,506.4,52.8,532)
    footprint(upper,16.95)
    for s in [-1,1]:
        a,b=(-73,-9.5) if s<0 else (9.5,68.8)
        g=box(-16+a,509.7,-16+b,532)
        wall(g,z-.72,z+7.2,'bone')
        # Arcaded shop floor, foundation and three steps with an open centre.
        f.beam((a+b)/2,-2.16,-.78,b-a,4.75,1.21,'step',False)
        f.steps((a+b)/2,b-a,-.03,.43,3,.215)
        for j in range(1,5):
            pier(-16+s*6.6,506.25+j*5.54,z-.42,z+7.21,.405)
        tower_x=-83.5 if s<0 else 47.24
        tower(tower_x,504.95,z,10.68,8.9,19.85)
        # Shorter upper return at each end.
        g=box(-89 if s<0 else 18,506.4,-50 if s<0 else 52.8,532)
        block(g,z+7.2,z+15.9,'chalk','asphalt',True)
        wing=box(-78 if s<0 else 18.1,512,-50.1 if s<0 else 41.8,531.85)
        wall(wing,z+15.9,z+18.74,'Seminar',1,4.25)
        parapet(wing,z+18.74)
        l,r=(-61.55,-34.03) if s<0 else (34.03,57.35)
        f.rail(l,r,-.3,15.9,10)
        f.rail(l,r,-5.81,19.36,10)
        f.beam((l+r)/2,-4.78,15.9,r-l,1.97,2.38,'bone',False)
        f.windows(l,r,6,16.3,1.33,-3.795,4)
    # Bronze fascia and deep-set doors behind the round posts.
    shops=[(-61,-53,'超 市','22539a'),(-53,-46,'库迪咖啡','342f30'),(-46,-38,'文 印','5c4239'),
           (-38,-31,'图 文','644a3d'),(-31,-24,'沪上阿姨','654734'),(-24,-17,'数码照相','563c31'),
           (-17,-10,'甜蜜','604537'),(10,17,'萃园超市  入口','197449'),(17,26,'校园生活','2a6959'),
           (26,36,'雪碧  Sprite','25854a'),(36,46,'萃园超市','228555'),(46,57,'生活服务','375d65')]
    for a,b,text,bg in shops:
        mid=(a+b)/2
        f.panel(mid,-3.24,.47,b-a-.21,2.88,'w5')
        f.sign(mid,-3.0,3.35,b-a-.12,1.18,text,bg)
        f.panel(mid,-3.245,4.77,b-a-.24,1.91,'w4')
        f.beam(a,-3.06,.44,.22,.58,6.72,'bone')
        if -52<a<-10:
            for j in range(3):
                f.beam(mid,-2.91,4.57+j*.075,b-a-.18,.075,.035,'sienna')
    for u in [-60,-55,-50,-45,-40,-35,-30,-25,-20,-15,15,20,25,30,35,40,45,50,55]:
        pier(*f.pt(u,-.36,.43),z+7.2,.39)
    g=box(-50,506.4,18,532)
    block(g,z+7.2,z+16.84,'chalk','asphalt',True)
    back=Front(-16,532,z,math.pi)
    for left,right,n in [(-61.45,-34,6),(-34,34,15),(34,57.45,5)]:
        for h in [8.42,12.56]:
            f.windows(left,right,n,h,2.62)
        for h in [7.25,11.33,15.48]:
            f.beam((left+right)/2,.115,h,right-left,.48,.24,'bone')
        back.windows(-right,-left,n,8.44,2.43,style=4)
        back.windows(-right,-left,n,12.55,2.49)
    for a,b in [(-72,-10),(10,68)]:
        back.windows(-b,-a,12,1.21,4.77,style=4)
    for side,x in [(RIGHT,52.8),(-RIGHT,-89)]:
        end=Front(x,519.2,z,side)
        for h in [2.2,8.5,12.56]:end.windows(-12,12,6,h,2.51)
    for u in [-59,-54,-47,-46,-41,-35,-31,-28,-23,-22,-17,-12,13,18,23,31,36,42,51,55]:
        f.ac(u,7.65)
        if u%3==0:f.ac(u,11.73)
    for u in [-61,-43.1,-33.8,-20.46,20.46,33.8,48.2]:
        f.pipe(u,1,15.75,.46)
    # Colonnaded roof walk. No slab over the openings at the two ends.
    deck=box(-40,512.7,8,530)
    wall(deck,z+16.84,z+20.05,'Atrium',1,4.2)
    cap(deck,z+20.05,'roof')
    for u in range(-33,34,3):
        if u%6==0 or abs(u)==33:pier(*f.pt(u,-.74,16.84),z+20.05,.24)
        f.beam(u,-12.83,19.96,.48,27.74,.35,'bone')
    f.beam(0,.72,20.30,71.6,2.35,.39,'chalk')
    f.beam(0,-25.69,20.30,71.6,2.11,.39,'chalk')
    f.beam(0,-12.7,20.31,49.3,24.57,.19,'trim')
    f.rail(-33.5,33.5,-.14,16.84,30)
    for u in [-33.96,33.96]:
        f.beam(u,-12.62,20.29,1.2,26.78,.44,'chalk')
    for u in [-6,-2,2,6]:
        f.beam(u,-9.82,20.5,.57,6.12,2.18,'bone')
    f.beam(0,-9.82,22.68,12.58,6.12,.41,'chalk')
    for u in [-18,-14,14,18]:f.beam(u,-16,20.5,2.5,3.7,1.41,'grille')
    # Raised lettering and a recessed ground-level LED header.
    for s in [-1,1]:
        pier(*f.pt(6.61*s,1.02,-.13),z+11.35,.52)
        f.beam(9.88*s,.43,-.23,.86,1.54,11.68,'chalk',False)
    f.beam(0,1.02,11.26,21.1,2.45,1.82,'chalk')
    f.letters(0,2.29,12.2,17.31,1.09,'全国创业孵化示范基地','redtype')
    f.beam(0,.97,7.05,19.5,1.86,1.52,'bone')
    f.letters(.57,1.947,7.8,17.14,.9,'国家级众创空间·天印梦工场','redtype')
    f.sign(0,.81,6,12.11,1,'宁 才 驿 站 欢 迎 您！','362f2c','ff653e')
    f.sign(11.78,.56,2.35,4.54,1.61,'至馨苑 综合服务楼','e8e2d2','332e29')
    f.beam(11.78,-1.48,.43,4.72,3.8,6.76,'bone')
    for j in range(5):
        f.beam(0,-2-j*5.42,6.75,19.04,.62,.45,'shade')
    for x,y in [(-81,510),(-76,521),(47,510)]:mast(x,y,z+20.02)
    record('Zhixin',4,21)

def link():
    # OSM way 1001912243 is the crossing, 1001912225 is the east stair tower.
    x0,y0,x1,y1=polys[1001912243].bounds
    z=2.1
    g=box(x0,490.46,x1,506.4)
    block(g,z+6.65,z+11.58,'chalk','roof',True)
    footprint(g,11.58)
    for x,s in [(x1,1),(x0,-1)]:
        f=Front(x,498.43,z,RIGHT*s)
        f.windows(-6.92,6.92,3,8.03,2.15,style=2)
        f.beam(0,.07,11.43,15.97,.32,.29,'bone')
        for u in [-6.7,6.7]:
            f.beam(u,-.28,-.39,.64,.67,7.05,'bone',False)
            f.pipe(u,.07,11.4,.24)
    for y in (492,498,505.6):
        bar(-74,y,z+6.24,8.77,.47,.41,'shade')
    record('Skybridge',1,11.72)

def dining():
    z=2.23
    front=Front(-54,455,z,RIGHT)
    g=box(-110.6,425.5,-54,490.46)
    # Ground course, recessed main doors, and a separate east-facing entrance.
    plinth=g.difference(box(-57,445,-53,456))
    wall(plinth,z-.79,z+4.89,'chalk')
    block(g,z+4.89,z+14.4,'chalk','asphalt',True)
    footprint(g,14.4)
    for x,y,a,l,n in [(-82.3,425.5,0,56,12),(-110.6,458,-RIGHT,64,14),(-82.3,490.46,math.pi,55,12)]:
        f=Front(x,y,z,a)
        for h in [1.17,5.68,10.25]:
            f.windows(-l/2,l/2,n,h,2.93,style=4 if h<2 else 2)
    for l,r,n in [(-29,-10,4),(-10,7,4),(20.8,35.1,3)]:
        for h in [5.62,10.2]:
            front.windows(l,r,n,h,2.98,style=2)
        for j in range(n+1):
            u=l+(r-l)*j/n
            if u==-10 and l==-10:continue
            front.beam(u,.13,4.97,.39,.4,9.3,'chalk')
        if l!=-10:
            front.windows(l,r,n,1.01,3.01,style=5)
    # Three poster bays next to the link, with blue steel jambs.
    for j in range(3):
        u=23.27+j*4.65
        for k in range(3):
            front.panel(u+(k-1)*1.29,.116,1.1,1.22,1.67,'poster'+str((j+k)%3))
        front.panel(u,.112,2.94,3.84,.95,'poster'+str(j))
    front.beam(-4.5,-.87,-.6,11,4.25,1.02,'step',False)
    front.steps(-4.5,11,-.05,.42,3,1.255)
    front.panel(-4.5,-2.92,.47,10.65,3.52,'w5')
    front.sign(-4.5,-.13,3.11,10.93,1.29,'萃 园 一 食 堂','941924','ffdfa1')
    # Braced lattice canopy with independent upper and lower chords.
    for u in [-10.5,2.1]:
        front.beam(u,1.26,4.73,.18,3.66,.18,'steel')
    front.beam(-4.2,1.45,4.94,13.1,3.63,.13,'enamel')
    for h in (4.19,4.9):
        front.beam(-4.2,3.16,h,13.11,.14,.12,'dusk')
    for j in range(20):
        tube(front.pt(-10.72+j*.65,3.15,4.25+.68*(j%2)),
             front.pt(-10.07+j*.65,3.15,4.93-.68*(j%2)),.05,'dusk',5)
    for u in [-8.5,-4.5,-.5]:
        tube(front.pt(u,0,6.2),front.pt(u,3.15,4.98),.041,'shade')
    # East stair enclosure is the protruding part of the mapped outline.
    tower(-46.35,469,z,12.84,9.38,19.2,RIGHT)
    tf=Front(-46.35,469,z,RIGHT)
    tf.sign(.57,.47,3.7,4.34,1.32,'无名餐厅','e5af44','972f21')
    tf.panel(.57,.26,.22,4.04,3.27,'w5')
    footprint(box(-54,462.58,-46.1,475.42),19.4)
    # South extension, with a two-storey cut-out for the stair flight and
    # landing. The entire upper storey returns above the recess. Keep the
    # original colonnade on its surveyed line, in front of the new windows.
    from nkit import corners,paved
    from landmarks import stair,glass
    side=Front(-54,425.5,z)
    lower=box(-110.6,421.58,-68.87,425.56)
    upper=box(-110.6,421.58,-54,425.56)
    block(lower,z-.71,z+9.09,'chalk','bone')
    block(upper,z+9.09,z+14.39,'chalk','asphalt',True)
    footprint(upper,14.39)
    for j in range(3):
        h=(1.17,5.68,10.25)[j]
        n=8 if j<2 else 11
        for k in range(n):
            u=-52.50+5*k
            side.windows(u-2.4,u+2.4,1,h,2.91,3.93,4 if j==0 else 2)
            # Air conditioners hang under the upper windows, clear of the stair.
            if j and k in (1,3,5,6):side.ac(u+.82,h-1.02,3.94)
        width=41.73 if j<2 else 56.6
        side.beam(-56.6+width/2,4.02,h+3.11,width,.48,.24,'bone')
    for k in range(9):
        side.beam(-55+k*5,3.97,-.53,.36,.34,14.86,'chalk')
    for k in (9,10,11):side.beam(-55+k*5,3.97,9.12,.36,.34,5.2,'chalk')
    for j in range(3):Front(-110.6,423.5,z,-RIGHT).windows(-1.75,1.79,1,1.17+4.54*j,2.91)
    Front(-54,423.5,z,RIGHT).windows(-1.77,1.77,1,10.25,2.9)
    side.beam(-7.435,2,8.86,14.87,4,.23,'bone')
    # Roof beams, white circular supports and high parapet.
    for x in range(-109,-53,5):
        pier(x,420.65,z-.65,z+14.34,.4)
        bar(x,422.93,z+14.32,.71,6.12,.54,'bone')
    for x in [-109.55,-55.05]:
        for j in range(5):
            y=428.5+j*5.1
            bar(x,y,z+14.4,2.36,.57,2.6,'bone',bottom=False)
        bar(x,437.12,z+17.01,2.41,25.9,.48,'chalk')
    for y in (420.13,425.06):
        bar(-82.15,y,z+14.29,57.9,.66,.64,'chalk')
    for i in range(10):
        x=-107.7+i*5.62
        for y in (422.4,427.6):
            bar(x,y,z+14.78,.83,5.04,2.2,'bone',bottom=False)
    for y in [419.69,430.3]:
        bar(-82.35,y,z+16.94,58.1,.73,.55,'chalk')
    for x in [-110.77,-53.73]:
        bar(x,425,z+16.94,.74,9.85,.55,'chalk')
    for j in range(7):
        x=-105.68+j*7.38
        bar(x,425,z+16.92,1.57,9.96,.54,'bone')
    # South-side stair under the colonnade. Approach from the east plaza,
    # then ascend west along the short return to the upper doorway.
    p=Front(-64.67,423.07,z,RIGHT)
    stair(p,0,0,3.26,-.065,4.995,28,'step',True,'steel')
    p.beam(0,-1.86,4.59,3.28,3.74,.34,'concrete')
    for j in (-.45,-3.35):
        for v in (-1.37,1.37):p.beam(v,j,-.79,.29,.29,5.4,'chalk')
    side.rail(-14.34,-10.66,4,4.93,3)
    glass(side,-12.49,.35,4.94,3.25,3.13,4,2,'smoke','edge')
    side.beam(-12.49,1.98,8.2,4.03,3.96,.24,'bone')
    # Return the wall behind the stair without clipping its upper nosings.
    side.beam(-7.38,.21,-.51,14.76,.52,4.92,'chalk')
    side.windows(-10.81,-.62,3,1.15,2.94,.48,4)
    side.beam(-12.52,.69,4.7,3.33,1.04,.23,'concrete')
    paved(corners(side,-15.5,0,3.4,5.7))
    for u in [-28.8,-10.5,6.7,33.81]:front.pipe(u,.23,14.19,.51)
    front.rail(-28.9,6.8,-.43,14.4,18)
    front.rail(20.6,35,-.43,14.4,7)
    front.rail(-29,35,-56,14.4,27)
    for y in [426,489.9]:
        Front(-82.25,y,z).rail(-27.8,27.8,0,14.4,24)
    for i in range(4):
        bar(-62.6-i*4.14,469,z+14.4,2.96,11,.42,'trim',bottom=False)
        bar(-62.6-i*4.14,469,z+14.82,2.53,10.54,.12,'skylight',bottom=False)
    for x in (-102,-94):
        block(box(x-2,476,x+2,484),z+14.4,z+16.27,'grille','concrete')
        for j in range(2):
            tube((x,478+j*3,z+16.27),(x,478+j*3,z+16.7),1.21,'asphalt',12)
    mast(-51,472,z+19.37,.84)
    record('Cuiyuan dining 1',3,19.37)

def parcel():
    z=.61
    f=Front(49.85,435,z)
    shell=box(36.3,435,63.4,469.3)
    footprint(shell,7.75)
    footprint(box(31.24,435,36.3,469.3),6.95)
    # Two modules, set-back stair door and open west walkway.
    lower=shell.difference(box(46.9,434.5,49.35,438))
    wall(lower,z-.41,z+3.65,'aqua')
    block(shell,z+3.65,z+7.46,'cream','trim',True)
    f.beam(0,-17.15,7.46,27.65,34.9,.18,'grille',False)
    for u,l,v,t,col in [(-8.25,10.55,0,3.6,'aqua'),(3.93,8.8,0,3.6,'cream'),
                          (11.16,4.68,0,3.6,'aqua'),(1.14,10,3.65,3.8,'aqua'),
                          (-8.71,9.62,3.65,3.8,'cream'),(9.84,7.4,3.65,3.8,'cream')]:
        f.beam(u,.036,v-.1,l,.098,t,col)
        for i in range(int(l/.187)):
            f.beam(u-l/2+.11+.187*i,.105,v,.04,.068,t-.16,'enamel' if col=='aqua' else 'bone')
    for u in [-10.42,-6.23,7.58,11.43]:
        f.beam(u,.166,4.43,1.46,.17,1.5,'snow')
        f.panel(u,.27,4.53,1.28,1.31,'w4')
    f.beam(1.16,.23,3.94,7.45,.4,2.43,'grille')
    f.beam(1.16,.45,4.09,7.14,.085,2.15,'asphalt')
    for a,b,txt,bg in [(-13.55,-4.36,'学生事务与发展中心','de732d'),
            (-4.36,6.24,'好轻松工程学院快递服务中心','347aa1'),
            (6.24,13.55,'JD  京东派  工程学院店','e6752c')]:
        f.sign((a+b)/2,.41,6.47,b-a,1.3,txt,bg)
    for i in range(15):
        u=-6.52+i*1.16
        f.beam(u,-.42,7.64,.044,.059,1.5,'sienna')
        tube(f.pt(u,-1.27,7.64),f.pt(u,-.42,8.43),.032,'sienna',5)
    f.letters(1.6,-.31,8.79,16.83,.91,'南京工程学院大学生服务中心','sienna')
    for i,(a,b,txt,bg) in enumerate([(-13.55,-8.88,'网络思想政治工作中心','172e6b'),
            (-8.85,-4.55,'易班发展中心','1d3362'),(-4.5,-.56,'创新创业发展中心','162c58'),
            (-.5,4.93,'菜鸟驿站','2670ab'),(6.99,10.39,'中国电信  5G','1f4094'),
            (10.43,13.49,'luckin coffee','23282e')]):
        u=(a+b)/2
        f.sign(u,.4,2.48,b-a,.99,txt,bg)
        if i!=2:
            f.beam(u,.154,.03,b-a-.43,.043,2.44,'dusk')
            f.panel(u,.214,.07,b-a-.59,2.33,'w5')
            f.beam(u,.27,.04,.062,.086,2.37,'bone')
    f.panel(5.96,.18,.03,1.72,2.28,'w4')
    for j in range(9):
        f.beam(-1.73,-.33*j,.038+j*.18,2.32,.32,.18,'rust')
    f.beam(0,.53,3.57,28.06,1.34,.12,'grille')
    for i in range(21):f.beam(i*1.36-13.62,.63,3.47,.071,1.17,.095,'rust')
    # Exterior west gallery with separate step treads, raking beams and infill.
    side=Front(36.3,452.15,z,-RIGHT)
    for h in [.58,4.27]:
        side.windows(-16.7,16.7,8,h,1.96,style=4)
    side.beam(-.23,1.45,3.45,34.85,2.91,.25,'enamel')
    side.beam(-3.97,3.96,3.46,26.57,2.11,.24,'trim')
    for j in range(12):
        u=j*3.06-16.66
        side.beam(u,2.83,-.56,.155,.184,3.99,'enamel',False)
        side.beam(u,2.83,3.7,.126,.131,3.43,'rust')
        side.beam(u,2.61,7.06,.144,5.4,.156,'rust')
    for j in range(9):
        side.beam(-16.22+j*3.12,4.9,-.55,.186,.16,4.04,'enamel',False)
    for v in [.38,1.61,2.84,4.06,5.25]:side.beam(0,v,7.21,35.21,.085,.085,'rust')
    for j in range(23):
        side.beam(-16.87+1.534*j,2.71,7.315,1.474,5.29,.051,'teal')
    side.rail(-17.04,9.3,4.99,3.7,16)
    side.rail(9.32,17.05,2.93,3.7,6)
    for j in range(21):
        side.beam(16.65-.351*j,3.963,.079+j*.176, .368,1.985,.105,'rust')
    for v in (3.02,4.92):
        for h in [0,.98]:
            tube(side.pt(16.83,v,h-.045),side.pt(9.28,v,h+3.73),.112 if not h else .05,'steel')
        for j in range(7):
            u=16.83-j*1.08
            side.beam(u,v,j*.54,.071,.077,1.02,'trim')
            face('teal',[side.pt(u+du,v,.54*j+dh) for du,dh in
                         [(-.045,.2),(-1.035,.695),(-1.035,1.38),(-.045,.885)]])
    side.ac(8.29,1.41)
    east=Front(63.4,452.15,z,RIGHT)
    east.windows(-16.5,6.92,6,.73,1.7,style=4)
    east.windows(-16.5,16.5,8,4.54,1.5,style=3)
    north=Front(49.85,469.3,z,math.pi)
    for h in [.82,4.62]:north.windows(-12.5,12.5,6,h,1.73,style=4)
    # East annex is a single-storey sorting shed.
    annex=box(63.4,459.7,80.9,469.35)
    block(annex,z-.71,z+3.25,'trim','grille')
    bar(72.15,464.53,z+3.25,18.3,10.4,.23,'steel',bottom=False)
    Front(72.15,459.7,z).windows(-8.25,8.25,5,.15,2.8,style=5)
    footprint(annex,3.48)
    record('Parcel and student services',2,7.77)

def build(additions=None):
    finishes()
    with section('Zhixin'):service()
    with section('Link'):link()
    with section('Dining'):dining()
    with section('Parcel'):parcel()
    from precinct import streetscape
    with section('Square'):streetscape()
    extra=additions() if additions else set()
    finish_atlas()
    return REPLACED|extra
