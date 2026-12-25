"""Zhixing engineering precinct. Block numbers use the east access road and satellite north."""
from detail30 import *
from solar32 import laminate,rows
mesh.palette.update(wnLight='93a7af',shadow31='455864',vent31='1d2b39',iron31='303b4a')
mesh.palette.update(college31='e6e7e3',soffit31='c8c7bd',sunshade31='e9eae5',post31='dde0dd',
                    ac31='faf8f0',logo31='273743',anodized31='96a5aa',tent31='ebe7dc',wnBlue31='657e96',
                    tile31='b5aa99',poolside31='3a7594',turq31='4c8b94',pillar31='e6e7e6')
# Main strips, then connectors. The lower volumes are independently set back.
BARS=[(-557.1,-283.6,-487.4,-261.7),(-597.72,-248.1,-510.4,-225.45),
      (-637.45,-207.23,-533.1,-187.6),(-699.34,-171.25,-574.38,-147.64),
      (-761.9,-133.4,-573.5,-112.35)]
LINKS=[(-554.6,-534.6,-499.81,-487.33),(-586.72,-575.9,-557.47,-546.75,-523.65,-510.48),
       (-637.29,-625.98,-588.55,-584.23,-546.62,-533.2),(-678.83,-668.94,-638.98,-627.36)]
NAMES=[None,None,'机械工程学院','自动化学院','材料科学与工程学院']
def strips():
    base=[]
    for number,(x0,y0,x1,y1) in enumerate(BARS,1):
        g=box(x0,y0,x1,y1)
        z=w.ground(x1,(y0+y1)*.5)
        base.append(z)
        lower=(5.04,5.01,5.12,5.46,8.31)[number-1]
        upper=lower+4.84
        inset=(4.6,6.4,8.7,5.4,39.92)[number-1]
        mid=(y0+y1)/2
        length=x1-x0
        width=y1-y0
        box0=box(x0,y0,x1-inset,y1)
        box1=box(x0,y0,x1-2.06,y1)
        arch.base(box0,z,z+.28)
        wall(box0,z+.28,z+lower-.41,'Faculty',2 if number==5 else 1,4.28)
        block(g,z+lower-.41,z+lower,'college31','soffit31',True)
        wall(box1,z+lower,z+upper-.24,'Class',1,4.71)
        block(arch.grow(g,.39),z+upper-.24,z+upper,'college31','roof',True)
        arch.parapet(arch.grow(g,.31),z+upper+.014,'college31',.27,.36)
        f=Front(x1,mid,z,pi/2)
        # The longitudinal sides have deep pier shadows, continuous sills and short windows.
        for k in (-1,1):
            side=Front((x1+x0)/2,mid+k*width*.5,z,pi if k>0 else 0)
            m=round((length-inset)/6.55)
            for j in range(m+1):
                u=k*(length/2-.14-(length-inset-.29)*j/m)
                side.beam(u,.115,-1,.34,.48,lower+.61,'post31')
            side.beam(k*inset/2,.14,1.11,length-inset,.39,.17,'sunshade31')
            for j in range(1,round(length/7.4)):
                u=length*(j/round(length/7.4)-.5)
                if j%4==0:side.pipe(u,.15,upper,.77)
                if j%3==1:
                    side.beam(u,.27,lower,4.25,.84,4.66,'college31')
                    for q in (-1.1,.0,1.1):side.beam(u+q,.716,lower+1.53,.47,.081,1.59,'bay30')
                else:
                    side.beam(u,.25,lower,.41,.67,4.64,'college31')
            side.beam(0,.43,upper-.32,length+1.26,1.25,.46,'college31')
            side.beam(0,.28,lower-.46,length+.89,.78,.42,'ribbon31')
            if number==5:
                for j in range(6):
                    at=k*(-length*.5+2.62+j*7.3)
                    side.beam(at,-1.01,-1,1.02,1.36,lower+.8,'pillar31')
                    side.beam(at,-width*.25,lower-.89,.59,width*.53,.49,'soffit31')
                    if j in (1,3,5):side.rail(at-2.1,at+2.1,.76,lower,5)
        f.beam(0,-inset+.08,-.8,width-.2,.36,lower+.43,'soffit31')
        glass(f,0,-inset+.31,.34,width-1.48,lower-.92,12,3,'mist30','anodized31')
        doors(f,0,-inset+.52,.17,6.74,4,3.53)
        f.beam(0,-1.86,lower-.01,width-.34,.47,4.71,'soffit31')
        glass(f,0,-1.54,lower+.14,width-1.27,4.27,12,3,'mist30','anodized31',.092)
        for k in (-1,1):
            if number!=5:
                f.beam(k*(width*.5-1.08),-1.34,-1,1.34,1.43,lower+.63,'pillar31')
            f.beam(k*(width*.5-.47),-1.22,lower,.94,2.41,4.71,'college31')
            f.rail(*sorted([k*(width*.5-.5),k*2.9]),-.11,lower,8)
        f.beam(0,-.25,upper-.54,width+.92,1.67,.81,'ribbon31')
        f.beam(0,-.14,lower,5.81,.42,4.54,'college31')
        if number>2:f.letters(0,.12,lower+2.49,1.73,.91,'%02d'%number,'logo31')
        # Door numbering on the projecting parapet faces the entry road.
        if number>2:
            legend(f,0,.244,lower+(.06 if number==4 else -.17),9.52 if number==5 else 7.83,1.74,NAMES[number-1],'edeeea','1e3341')
        if number==2:
            f.beam(2.8,.021,lower,16.93,.47,4.59,'college31')
            f.letters(8.21,.28,lower+1.04,2.22,1.24,'02','logo31')
        if number==1:
            f.beam(5.19,0,lower-.63,11.49,.41,5.17,'college31')
            for i in range(4):f.beam(2.18+1.91*i,.223,lower+2.97,.67,.089,.79,'reveal')
            f.letters(9.17,.32,lower+.36,1.68,1.14,'01','logo31')
            for i,label in enumerate(('智能制造学院','机械工程学院')):
                legend(f,4.48,.304,lower+.08+i*1.13,6.21,1.13,label,'edeeea','1e3341')
        if number==4:
            # Stair across the yard, along the outside edge of the extended second-floor walk.
            f.beam(0,2.45,lower-.49,width+.11,5.12,.49,'college31')
            f.beam(-width*.5+.65,2.41,-.49,.87,4.6,lower+.16,'college31')
            f.rail(-width/2+.44,2.06,4.88,lower,10)
            f.rail(6.54,width/2-.44,4.88,lower,4)
            low=w.ground(x1+5.01+35*.38,mid+4.31)-z
            stair(f,4.31,5.01,4.39,low-.024,lower-low+.024,35,'slate31',True)
            for k in range(35):
                f.beam(4.31,5.366+k*.38,lower+(low-lower)*k/35-.033,4.38,.046,.046,'silver30')
            for u in (-7.65,1.39,7.1):
                f.beam(u,4.21,-.73,.66,.62,lower+.3,'pillar31')
            for t in (5.2,8.96):
                f.beam(t,-1.19,.2,.65,1.93,4.85,'pillar31')
        elif number==5:
            # Shaded stair and slim head beams behind the row of freestanding columns.
            for j in range(4):
                f.beam(-width/2+1.44+j*6,-19.57,lower-.93,.43,39.14,.56,'soffit31')
            stair(f,-1.13,-35.39,4.67,0,lower,53,'slate31',True)
            f.beam(-1.13,-37.6,lower-.38,4.76,4.42,.38,'slate31')
            for k in (-1,1):f.beam(-1.13+k*1.92,-35.41,-.74,.44,.46,lower+.36,'pillar31')
        elif number!=1:
            f.beam(-4.55,-inset*.51,-1,.56,inset-.42,lower+.6,'post31')
            for j in range(4):f.beam(2.4+j*1.45,-.26,lower+.38,.53,.23,.61,'shadow31')
        # Slightly cantilevered roof. Four rows, with wider service breaks on No. 05.
        if number==5:
            rows(5,g,(x0+.72,y0+.65,x1-.72,y0+10.51),z+upper+.014,2,banks=3)
            for a,b in [(x0+.85,-718),(-711,-673),(-667,-629),(-622,x1-.71)]:
                rows(5,g,(a,y0+10.55,b,y1-.64),z+upper+.014,2)
            for x in (-714.4,-670.3,-625.5):
                bar(x,mid+5.09,z+upper+.014,3.82,7.98,.82,'slate31')
                for j in range(7):bar(x,mid+2.5+j*.82,z+upper+.842,3.54,.32,.19,'anodized31')
        else:
            rows(number,g,(x0+.78,y0+.58,x1-.64,y1-.58),z+upper+.014,4,banks=2 if length>80 else 1)
        paved(box(x1-inset,y0-1,x1+9.56,y1+1),'#c3bcab')
        register(g,'College %02d'%number,2 if number<5 else 3,upper+1.52)
    for i,spans in enumerate(LINKS):
        lo=BARS[i][3]
        hi=BARS[i+1][1]
        for a,b in zip(spans[::2],spans[1::2]):
            # Some satellite returns overhang a corner. Continue their last bay to a pier.
            bridge=box(a,lo,b,hi)
            z=base[i]+(5.04,5.01,5.12,5.46)[i]
            block(bridge,z-.53,z,'post31','soffit31',True)
            wall(bridge,z,z+3.87,'Atrium',1,3.4)
            block(arch.grow(bridge,.18),z+3.87,z+4.39,'college31','slate31',True)
            for x in (a+.47,b-.47):
                for y in (lo+1.05,hi-1.05):
                    h=w.ground(x,y)
                    bar(x,y,h-.54,.47,.49,z-h+.04,'post31')
            arch.footprint(bridge,9.6)


def engineering():
    # 06 is a pair of perforated blocks with a tall street wing, not a solid extrusion.
    z=-.69
    east=box(-622.1,-13.6,-560,34.54).difference(box(-610.1,-.36,-573.8,21.15))
    west=box(-665.84,-57.01,-595.89,-6.66).difference(box(-654.11,-44.2,-609.96,-20.07))
    bar6=box(-609.96,-101.14,-595.89,-18.17)
    # The taller street mass steps up from the roof over the two lower courts.
    high=union_all([east,bar6,box(-609.96,-20.5,-595.89,-8)])
    low=west.difference(high)
    roof=envelope(high,z,6,3.85,'Class',4.65,blank=22)
    top=envelope(low,z,4,4.08,'Class',4.14,blank=10)
    register(high,'Engineering practice centre 06',6,roof+1.24)
    register(low,'Engineering practice centre west court',4,top+1.24)
    # Four storeys of translucent laminated glazing over two levels of punched windows.
    f=Front(-595.89,-101.14,z,pi/2)
    f.beam(43.77,.41,-.52,87.55,.5,24.36,'college31')
    f.beam(24.03,.73,7.91,46.81,.41,15.02,'slate31')
    glass(f,24.02,1.05,8.1,46.69,14.55,31,12,'mist30','anodized31',.083)
    for j in range(12):
        for k in range(31):
            a=(7*j+11*k+j*k+5)%23
            if a<12:continue
            u=.67+(k+.5)*46.69/31
            h=8.1+14.55*(j+.5)/12
            mat=('ice30','frost','bay30','wnLight','silver30','anodized31','mist30')[a%7]
            face(mat,[f.pt(u+p*.702,1.074,h+q*.554) for p,q in ((-1,-1),(1,-1),(1,1),(-1,1))])
    for i in range(4):
        for j in (0,1,2,3):
            u=5.15+j*11.93+1.91*(i%2)
            h=8.24+i*3.64
            glass(f,u,1.187,h+.32,4.29,1.81,3,2,'bay30','anodized31',.054)
            f.ac(u+2.83,h+.12,1.24)
    for h in (.53,4.37):
        for j in range(9):
            u=9.23+4.32*j
            glass(f,u,.79,h+.81,2.61,1.98,3,2,'bay30','anodized31',.071)
            if h>1 and j%3!=1:f.ac(u+.48,h-.11,.93)
    for u in (3.41,4.32,5.23,6.14):
        f.beam(u,.72,.35,.27,.08,7.12,'bay30')
    f.letters(1.69,.724,6.67,1.44,.84,'06','logo31')
    f.beam(49.56,.98,7.88,4.16,.78,15.24,'ribbon31')
    for j,c in enumerate('至行苑·工程实践中心'):
        if c=='·':
            f.beam(49.56,1.435,21.82-j*1.22,.24,.09,.24,'logo31')
        else:
            f.letters(49.56,1.424,21.45-j*1.22,.94,1.05,c,'logo31')
    f.beam(48.48,1.405,9.52,.077,.14,13.02,'logo31')
    for k in range(6):
        h=.38+k*3.85
        glass(f,69.5,.817,h+.47,35.39,2.93,23,2,'mist30','silver30',.088)
        for j in range(8):
            a=52.57+4.54*j
            f.beam(a,.93,h+.35,.36,.55,3.21,'college31')
            if k and (j+2*k)%5<2:f.ac(a+1.17,h+.04,1.12)
        if k:
            f.beam(69.47,1.12,h-.12,35.8,2.27,.34,'ribbon31')
            f.rail(51.85,87.28,2.12,h+.19,25)
    # South return, piloti below the reading rooms and a white screen on the top floor.
    b=Front(-577.9,-13.61,z)
    for i in range(5):
        h=.38+i*3.85
        b.beam(0,.67,h-.08,35.9,2.53,.37,'ribbon31')
        glass(b,0,.56,h+.66,35.51,2.73,27,2,'mist30','anodized31')
        for k in range(9):
            u=(k-4)*4.11
            b.beam(u,1.09,h,.42,1.36,3.82,'college31')
            if i and k%2:b.ac(u+1.01,h+.61,1.32)
        if i:b.rail(-17.21,17.21,1.96,h+.26,24)
    b.beam(0,.98,19.51,36.29,2.37,4.21,'college31')
    for j in range(15):
        u=(j-7)*2.41
        b.beam(u,2.21,20.13,.53,.13,3.12,'bay30')
        b.beam(u+.33,2.32,20.07,.14,.61,3.28,'ribbon31')
    for k in (-1,1):b.beam(k*17.37,2.04,-.95,.86,1.37,24.82,'college31')
    # The short return is the traffic engineering entrance. Keep the lettering in
    # the break in the balcony rail and stand the canopy clear of the upper sill.
    b.beam(-15.14,2.17,.03,3.08,.83,17.28,'college31')
    for j,c in enumerate('交通工程学院'):
        b.letters(-15.14,2.61,12.03-j*1.34,1.11,1.08,c,'logo31')
    b.beam(-4.19,1.48,.06,11.38,1.89,3.81,'soffit31')
    doors(b,-4.19,2.48,.11,7.82,6,3.29)
    b.beam(-4.19,2.56,3.66,12.04,4.41,.39,'ribbon31')
    legend(b,-4.19,4.79,3.48,8.23,1.26,'交通工程学院','edece8','263743')
    b.beam(11.9,2.16,-.39,10.58,1.81,23.79,'college31')
    for i in range(6):
        for j in range(3):
            glass(b,8.7+j*3.19,3.17,1.37+i*3.85,1.24,2.31,1,2,'mist30','silver30',.074)
    for x,y in [(-603,29),(-562.79,23.76),(-619.11,5.9)]:
        for k in range(3):
            bar(x+.9*k,y,z+roof,.59,1.21,2.3-k*.21,'ribbon31')
            bar(x+.9*k,y,z+roof+2.3-k*.21,.72,1.34,.17,'slate31')
    # PV strips on all four sides of both courts, retaining the roof access corridor.
    for limits,n in [((-609.14,-100.34,-596.71,-14.64),14),((-621.19,-12.46,-560.92,-1.33),2),
                     ((-621.19,-.44,-611.1,21.1),4),((-572.86,-.33,-561,21),4),
                     ((-621.2,22.44,-561.03,33.59),2)]:
        x0,y0,x1,y1=limits
        if y0>22:x0,x1=-598.72,-565.12
        if x1==-611.1:x0=-617.84
        rows(6,high,(x0,y0,x1,y1),z+roof,n,spacing=1.16)
    for limits,n in [((-665.1,-56.04,-610.98,-45.17),2),((-665.1,-44,-655.21,-20.19),4),
                     ((-665.1,-19.09,-623.22,-7.5),2)]:
        rows(6,low,limits,z+top,n)
    paved(box(-596,-102,-551,-14),'#bfb39b')
    paved(box(-669,-101,-610,-56.1),'#b9ae99')
    # The two uncovered courts and the approach trees are distinct elements.
    for x,y in [(-593,7),(-602,14),(-632,-34),(-643,-32),(-627,-26)]:
        tree(x,y,3.27)
    for i in range(6):
        tree(-577.1,-90+10.03*i,4.32)
        tree(-573.1,-96.3+10.16*i,3.83)
    hedge(-575.17,-68.1,6.4,57.48,.61)
    # Plinths and access aisles each have their own clearance.
    exclusions.extend([box(-607,-102,-551,-12),box(-580,-182,-550,-114)])
    # Fabric canopy and the rectangular pool, next to the forecourt.
    pool=Front(-563.94,-71.4,z,pi/2)
    pool.beam(0,0,-.82,26.1,7.91,1.37,'poolside31')
    pool.beam(0,0,.55,25.37,7.23,.033,'turq31')
    for s in (-1,1):
        pool.beam(0,s*3.82,.55,26.35,.32,.17,'college31')
        pool.beam(13.02*s,0,.55,.3,7.62,.17,'college31')
    pool.beam(21.84,0,-.74,17.78,6.19,1.84,'wnBlue31')
    pool.beam(21.84,0,1.1,17.99,6.41,.42,'poolside31')
    pool.beam(21.84,0,1.52,17.58,5.98,.037,'turq31')
    for i in range(7):
        u=12.6+3.06*i
        for s in (-1,1):
            pool.beam(u,s*3.73,-.47,.092,.092,3.72,'anodized31')
            tube(pool.pt(u,s*3.74,3.22),pool.pt(u,0,4.67),.066,'college31',6)
            if i<6:
                for a in (0,3.06):
                    tube(pool.pt(u+a,s*3.79,1.34),pool.pt(u+3.06-a,s*3.79,3.16),.049,'anodized31',5)
                def pt(d,t):return pool.pt(u+d,s*t*4.07,4.76-1.71*t*t-.08*math.sin(d*pi/3.06))
                for k in range(6):
                    face('tent31',[pt(d,t/6) for d,t in ((0,k),(3.06,k),(3.06,k+1),(0,k+1))])
                for q in range(6):
                    def skirt(j,dy):return pool.pt(u+j*.51,s*4.06,3.058-dy*(.22+.25*math.sin(pi*j/6)))
                    face('tent31',[skirt(q,0),skirt(q+1,0),skirt(q+1,1),skirt(q,1)])

def northern():
    # The secondary wings keep the service yards open on the west of 07.
    plans={7:[(-791.25,-97.33,-677.04,-61.57,6),(-765.23,-50.79,-677.04,-13.74,6),
              (-733.1,-1.9,-677.04,30.91,6),(-691.84,-61.57,-677.04,-50.79,2),(-694.21,-13.74,-677.04,-1.9,2)],
           8:[(-715.61,51.44,-582.84,73.31,4)],9:[(-696.01,89.61,-545.72,111.8,4)]}
    for i,parts in plans.items():
        z=-1.19 if i==7 else -.83
        buildings=union_all([box(*r[:4]) for r in parts])
        h=envelope(buildings,z,3,4.12,'Class',4.71,blank=9)
        register(buildings,'College %02d'%i,3,h+1.41)
        for x,y,a,b,n in parts:
            rows(i,buildings,(x+.77,y+.66,a-.77,b-.66),z+h,n,banks=2 if a-x>85 else 1)
            if a-x<28:continue
            f=Front(a,(y+b)/2,z,pi/2)
            length=b-y
            glass(f,0,.48,.42,length-1.43,11.66,round(length/1.62),7,'mist30','anodized31',.071)
            for k in (-1,1):
                f.beam(k*(length/2-1.13),.51,-1,2.24,1.39,h+1.42,'college31')
            for j in range(4):
                f.beam(0,.7,.08+4.12*j,length,.93,.48,'college31')
            f.letters(-length/2+1.15,1.25,11.37,1.12,.61,'%02d'%i,'logo31')
            if i==8:
                f.beam(-3.77,1.08,7.26,12.85,1.61,5.5,'college31')
                legend(f,-3.86,1.92,9.18,10.68,1.73,'电力工程学院   沈国荣学院')
                f.beam(-3.77,2.0,3.82,11.68,4,.41,'college31')
                f.beam(-3.77,.93,4.24,10.95,.51,3.04,'iron31')
                doors(f,-3.77,1.35,4.24,7.43,4,2.98)
                bottom=w.ground(*f.pt(-3.77,14.26,0)[:2])-z
                stair(f,-3.77,4.01,10.18,bottom-.04,4.28-bottom,27,'slate31')
                for k in range(27):f.beam(-3.77,4.36+k*.38,4.18-(4.28-bottom)*k/27,10.22,.059,.061,'navy')
                paved(corners(f,-13,0,12,22))
            if i==9:
                # DSC 2490. At the east end of the SOUTH long wall, facing 08.
                # Keep the numbered east curtain wall uninterrupted.
                mesh.palette.update(ochre32='e4bd83',powder32='ede8dc')
                door=Front(a-7.63,y,z)
                door.beam(0,1.46,3.79,12.13,3.32,.49,'powder32')
                for u in (-5.24,5.24):
                    door.beam(u,1.49,-.54,.88,2.53,4.42,'ochre32')
                    door.beam(u,1.53,-.34,.94,2.63,.55,'slate31')
                # Two lines of lettering on a deep pale metal fascia.
                door.beam(0,3.03,3.72,11.56,.34,1.74,'powder32')
                door.letters(0,3.23,4.89,9.54,.68,'能源与动力工程学院','logo31')
                door.letters(0,3.23,4.17,9.21,.29,'SCHOOL OF ENERGY AND POWER ENGINEERING','logo31')
                doors(door,0,.69,.12,9.54,6,3.54)
                door.beam(0,2.22,-.48,10.09,3.29,.60,'stone')
                for j in range(2):door.beam(0,4.08+.38*j,-.52,10.08,.38,.54-.12*j,'step')
                paved(corners(door,-9.4,0,7.73,9.26))
    for x,xx in [(-644.18,-634.07),(-587.8,-583)]:
        g=box(x,73.31,xx,89.61)
        block(g,3.32,3.83,'post31','slate31',True)
        wall(g,3.83,7.17,'Atrium',1,3.08)
        block(g,7.17,7.68,'ribbon31','roof',True)
        arch.footprint(g,8.5)
    for p in [(-670.61,111.8,-645.04,132.22),(-599.65,111.8,-545.79,124.02)]:
        envelope(box(*p),-.89,2,4.71,'Faculty')
        arch.footprint(box(*p),10)
    g=w.polys[467733234]
    h=envelope(g,-1.24,2,4.49,'Study',5.76,blank=11)
    register(g,'College 10',2,h+.63)
    f=Front(-520,177.1,-1.24,pi/2)
    doors(f,0,.38,.18,6.32)
    legend(f,0,.81,4.26,8,1.18,'至行苑  10')


def parking():
    from detail30 import strip
    mesh.palette.update(carPearl='eceee8',carOcean='495e75',carGraphite='475059',carWhite='dadcdf',rubber31='283037')
    def sedan(x,y,i,angle):
        z=w.ground(x,y)
        f=Front(x,y,z,angle)
        col=('carPearl','carGraphite','carWhite','carOcean','carPearl')[i%5]
        # Tapered shoulders and windscreens. Tyres follow the terrain at each axle.
        def pt(k,s):
            u,v,h=[(-2.31,.78,.76),(-1.51,.93,.91),(-.81,.78,1.46),(.66,.77,1.46),(1.28,.9,.92),(2.23,.83,.79)][k]
            return f.pt(u,s*v,h)
        f.beam(-.04,0,.24,4.54,1.73,.52,col)
        for k in range(5):
            face('inkglass' if k in (1,3) else col,[pt(k,-1),pt(k+1,-1),pt(k+1,1),pt(k,1)])
            for s in (-1,1):
                def below(j):return (*pt(j,s)[:2],z+.72)
                face(col if k in (0,4) else 'vent31',[pt(k,s),pt(k+1,s),below(k+1),below(k)])
        for s in (-1,1):
            f.beam(.14,.828*s,.84,.105,.065,.62,col)
            for k in (-1,1):
                u=1.44*k
                x,y,p=f.pt(u,.88*s,0)
                h=w.ground(x,y)-z+.292
                tube(f.pt(u,.785*s,h),f.pt(u,.962*s,h),.322,'rubber31',10)
                tube(f.pt(u,.966*s,h),f.pt(u,.988*s,h),.192,'anodized31',8)
                f.beam(2.25*k,s*.61,.55,.15,.39,.17,'claret' if k<0 else 'snow')
    for x,y,n in [(-586.1,-98.3,11),(-592.38,-69.1,6),(-567.12,-97.99,4),
                  (-618.18,-97.4,12),(-656.3,-93.44,11),(-563.87,-181,5)]:
        for j in range(n+1):
            a=y+j*2.74
            strip([(x-2.59,a),(x+2.59,a)],.091,.031,'ribbon31',.004)
            if j<n and (int(x)*7+j*13)%11 not in (0,3,4,6):
                sedan(x,a+1.33,j+int(x),0 if j%4 else pi)
    # Additional perpendicular bays at 05, beside the 04 stair and around the L-shaped drive.
    for x,y,n in [(-579.3,-130.9,6),(-555.3,-148.3,9),(-592.2,-49.3,9),(-567.5,-134.8,9)]:
        for j in range(n+1):
            a=y+j*2.62
            strip([(x-2.48,a),(x+2.48,a)],.08,.038,'ribbon31',.002)
            if j<n and j not in (2,6,9):sedan(x,a+1.31,int(abs(x))+j,0 if j%2 else pi)
    for i in range(7):
        x=-590.1+3.25*i
        if i!=4:sedan(x,-21.92,i,pi/2)
        strip([(x-1.51,-24.41),(x-1.51,-19.47)],.08,.038,'ribbon31',.002)
    for j in range(11):
        p=-549.97,-177.2+j*6.63
        if abs(p[1]+155.14)>4.4 and w.street.distance(Point(*p))>1.62:
            tree(*p,3.12+.36*math.cos(j*1.71),True)
    for x,y in [(-693,-133.38),(-546.42,-207.42),(-577.33,-148.26)]:
        for j in range(3):
            p=(x+7.57*j,y-2.01)
            if w.street.distance(Point(*p))>1.42:tree(*p,3.03)
    for i in range(10):
        p=(-555.36,-99+8.25*i)
        if w.street.distance(Point(*p))>1.5:tree(*p,3.8,True)
    for j,(x,y) in enumerate([(-566,-146),(-583,-73),(-583,-92),(-614,-66),(-562,-116)]):light(x,y,0,False,5.67)
    paved(box(-574,-182,-550,-119),'#c6bdad')
    paved(box(-603,-224,-513,-209),'#c3bdad')
    paved(box(-641,-184,-578,-171),'#c3bdad')
    paved(box(-695,-147.17,-573,-134.54),'#bbb6ac')

def all_blocks():
    laminate()
    with section('WestLabs'):strips()
    with section('Engineering'):engineering()
    with section('NorthLabs'):northern()
    with section('WestPlaza'):parking()

