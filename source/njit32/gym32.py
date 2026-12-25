"""Tianjian. The two broad faces look at the stadium (NW) and Gate 4 (SE)."""
from detail30 import *
from sports32 import X,Y,axis,xy,pad,hall,annex
mesh.palette.update(rib31='a6b0ba', fold31='ebedef', blade31='d3d8df', pool31='758e9f',
    iron31='303b4a', vent31='1d2b39', cap31='cbd4da', dark31='47505e', rim31='637281',
    truss31='8b554a', ring31='724337', ringedge31='a36948', gasket31='344354', main31='b8c2ce', rail31='8098a3')

def edge(u,v,z,quarter):
    return Front(*xy(u,v),z,axis+quarter*pi/2)

def roof(f,u,v,width,depth,base,rows,small=False):
    """Standing seams, perpendicular banks of raised continuous monitors, end caps."""
    side='rim31' if small else 'cap31'
    color='dark31' if small else 'main31'
    f.beam(u,v,base,width,depth,.22,color)
    top=base+.22
    pitch=.82 if not small else .93
    n=math.floor(width/pitch)
    for i in range(1,n):
        f.beam(u+width*(i/n-.5),v,top,.074,depth,.083,'iron31' if small else 'blade31')
    for i in (-1,1):
        f.beam(u,v+i*(depth/2-.087),top,width,.29,.31,side)
        f.beam(u+i*(width/2-.12),v,top,.3,depth,.28,side)
        f.beam(u+i*(width/2-.64),v,top,.29,depth-.51,.052,'gasket31' if small else 'rib31')
    # Higher outlet on a darker continuous curb, with a hairline centre channel.
    length=width*(.802 if small else .752)
    for i in range(rows):
        y=v+((i+.5)/rows-.5)*depth*.861
        f.beam(u,y,top+.072,length+.27,2.21,.188,'vent31')
        f.beam(u,y,top+.26,length,1.82,.53,'pool31')
        f.beam(u,y,top+.79,length+.31,2.23,.13,'blade31')
        f.beam(u,y,top+.92,length+.19,.133,.045,'rim31')
        for k in (-1,1):
            f.beam(u+length*k/2,y,top+.21,.17,2.11,.63,'dark31')
        for j in range(17):
            x=u+length*(j/16-.5)
            f.beam(x,y,top+.25,.113,2,.57,side)
            f.beam(x,y,top+.921,.055,2.16,.025,'rib31')
    for offset in (-width*.327,width*.327):
        f.beam(u+offset,v,top+.115,.49,depth-.49,.123,side)

def pleat(f,u,width,h,top,light=True):
    side,tint,fin=('rib31','fold31','blade31') if light else ('iron31','dark31','rim31')
    f.beam(u,.824,h,width,1.45,top-h,side)
    f.beam(u,1.56,h+.06,width-.123,.094,top-h-.067,tint)
    for j in range(1,10):
        f.beam(u+(j*.1-.5)*width,1.646,h+.095,.045,.082,top-h-.116,fin)
    f.beam(u,1.51,h-.061,width,.29,.133,'iron31' if not light else 'rib31')
    f.beam(u,1.46,top-.077,width,.423,.115,tint)

def main_hall(z):
    f=Front(X,Y,z,axis)
    block(hall,z-1.6,z+19.62,'iron31','main31')
    roof(f,0,0,62.34,79.11,19.62,7)
    # The back wall faces a sunken link rather than another ribbed long facade.
    b=edge(0,-39.6,z,2)
    b.beam(0,.18,-.39,61.92,.42,16.45,'iron31')
    b.beam(0,.28,16.06,62.72,.79,4.16,'blade31')
    glass(b,0,.51,13.7,58.24,2.24,33,2,'inkglass','night')
    for k in (-1,1):
        b.beam(k*29.78,.6,.06,1.96,.95,16.58,'rim31')
        doors(b,k*18,.54,.093,7.62,6,3.62)
    for s in (-1,1):
        flank=edge(s*31,0,z,s)
        n,pitch=18,79.2/18
        # The west end makes a full-depth drop. The east screen passes behind the V truss.
        glass(flank,0,.2,4.46,79.18,14.36,54,6,'inkglass','iron31',.129)
        flank.beam(0,.64,4.18,79.2,1.47,.58,'dark31')
        for i in range(n):
            u=(i+.5-n/2)*pitch
            drop=s<0 and i>=n-4
            h=.18 if drop else 9.31
            pleat(flank,u,3.65,h,20.29)
            if i%3==1:flank.beam(u,1.701,17.91,.51,.099,.76,'cap31')
            if not drop:
                if i%5==2:doors(flank,u,.228,.05,pitch-.31,4,4.11)
                else:glass(flank,u,.19,.29,pitch-.51,3.68,3,2,'spandrel','gasket31',.07)
                flank.beam(u-pitch/2,.49,-.51,.56,.87,9.83,'dark31')
                flank.beam(u-pitch/2,1.01,4.38,.17,.26,4.96,'iron31')
        flank.beam(0,1.09,9.12,79.4,.74,.16,'iron31')
        flank.beam(0,.71,19.63,79.48,1.47,.57,'blade31')
        if s==-1:
            flank.beam(-4.4,1.18,4.31,61.88,2.68,.41,'dark31')
            flank.rail(-35.29,26.44,2.41,4.72,38)
            # Stone portal facing the west garden.
            flank.beam(-6,1.4,3.63,12.42,3.61,.72,'dark31')
            for k in (-1,1):
                flank.beam(-6+k*5.89,1.14,-.89,.66,2.94,4.55,'dark31')
            doors(flank,-6,.48,.05,9.22,6,3.56)
        else:
            flank.beam(.035,2.44,4.01,79.27,4.88,.76,'dark31')
            # A clear corner links the wide stair to the east terrace.
            flank.rail(-39.6,19.82,4.68,4.77,37)
            for i in range(11):flank.beam(-37+i*7.28,3.89,-.91,.73,.91,4.96,'dark31')

def south_entrance(z):
    """Front view from the SW plaza. All dimensions use the hall's own axes."""
    f=Front(X,Y,z,axis)
    mesh.palette.update(gymstone32='bba98e',gymedge32='d6c5ac',gymglass32='536677',
                        fins32='c59a52',word32='82453f',return32='575964',riser32='89755f')
    # Rim, full-height west jamb and recessed, charcoal-coloured service core.
    f.beam(0,42.1,16.32,63.39,5.24,3.87,'fold31')
    for j in range(10):
        f.beam(0,44.736,16.49+.372*j,63.35,.038,.034,'rib31')
    f.beam(-30.97,42.12,-.6,1.29,5.19,16.92,'fold31')
    for u in (-29.25,-28.06):
        f.beam(u,42.04,-.25,.39,4.57,16.57,'rib31')
    f.beam(-24.43,40.61,-.82,6.31,2.41,17.14,'return32')
    for h in range(1,16):f.beam(-24.44,41.832,h,6.27,.023,.019,'dark31')
    f.beam(31.12,42.09,9.09,1.12,5.24,7.23,'fold31')
    for j in range(18):f.beam(-29.7+j*3.51,43.81,16.256,.45,.41,.068,'brass')
    # Three banks of framed entry doors, two upstairs exits. The lower west bay
    # stays exposed below the glazing, where the landing stops at the stair.
    glass(f,4.82,39.96,4.37,52.23,11.92,32,5,'gymglass32','iron31',.103)
    glass(f,-14.39,39.95,.19,13.76,4,8,2,'spandrel','iron31')
    for j in range(4):f.beam(-21.06+j*4.53,40.07,-.75,.52,1.16,5.24,'dark31')
    f.beam(-14.4,40.23,4.14,14.32,1.4,.43,'dark31')
    for u in (4.48,13.76,23.04):
        doors(f,u,40.25,4.77,7.47,4,3.74)
        f.beam(u,40.37,8.45,7.72,.23,.156,'edge')
    for u in (13.92,25.48):doors(f,u,40.24,9.84,3.74,2,3.14)
    # The gold screen begins after the dark core. Only the east half projects.
    for j in range(86):
        f.beam(-21.12+.377*j,40.65,9.88,.106,.84,6.41,'fins32')
    f.beam(-15.07,40.43,9.11,12.38,1.79,.77,'blade31')
    f.beam(11.31,42.15,9.08,40.11,5.18,.76,'fold31')
    for j in range(3):f.beam(11.31,44.758,9.21+.235*j,40.09,.036,.028,'rib31')
    f.rail(-8.55,30.62,44.42,9.84,24)
    for u in (-8.55,30.62):edge(u,42.28,z,-1 if u<0 else 1).rail(-2.14,2.14,0,9.84,3)
    f.letters(15.33,44.84,18.24,24.15,1.86,'天健苑·体育中心','word32')

    left,right=-7.18,35.88
    mid,width=(left+right)/2,right-left
    # Meet the 4.77 m flank deck exactly at v=39.6, extending right of the
    # main volume. Rail only the perimeter, never the turning line.
    f.beam(mid,42.18,-.68,width,5.16,5.28,'dark31')
    f.beam(mid,42.18,4.60,width,5.16,.17,'gymstone32')
    for j in range(1,12):
        f.beam(left+width*j/12,42.73,4.77,.027,3.98,.008,'riser32')
    edge(left,42.18,z,-1).rail(-2.54,2.54,.005,4.77,4)
    edge(right,42.18,z,1).rail(-2.54,2.54,-.16,4.77,4)
    # Continuous granite flight, staggered joints, projecting noses, sloping
    # guard panes and steel top rails. The plinth closes beneath the return.
    n,run,start,rise=32,.388,44.76,4.81
    for i in range(n):
        h=4.77-i*rise/n
        v=start+(i+.5)*run
        f.beam(mid,v,-.42,width,run,h+.42,'gymstone32',False)
        f.beam(mid,v+run*.5,h-.118,width-.03,.023,.079,'riser32')
        f.beam(mid,v+.193,h-.037,width,.064,.04,'gymedge32')
        for j in range(1,13):
            f.beam(left+(j-.48*(i%2))*width/13,v-.023,h,.021,run-.059,.009,'riser32')
    for u in (left+.16,right-.16):
        outer=1 if u>mid else -1
        for i in range(9):
            v=start+4*run*i
            h=4.77-i*rise/8
            f.beam(u,v,h-.13,.091,.092,1.23,'silver30')
            if i==8:continue
            face('dark31',[f.pt(u,v,h),f.pt(u,v+4*run,h-rise/8),
                           f.pt(u,v+4*run,h+.22-rise/8),f.pt(u,v,h+.22)])
            face('pool31',[f.pt(u,v,h+.22),f.pt(u,v+4*run,h+.22-rise/8),
                           f.pt(u,v+4*run,h+.93-rise/8),f.pt(u,v,h+.93)])
        for dh,r,col in ((.17,.095,'dark31'),(1.08,.067,'edge')):
            tube(f.pt(u,start,4.77+dh),f.pt(u,start+n*run,4.77+dh-rise),r,col,8)
        for j in range(4):
            f.beam(u+.16*outer,40.33+j*1.13,-.64,.038,.071,5.28,'iron31')


def side_hall(z):
    f=Front(X,Y,z,axis)
    block(annex,z-1.63,z+14.24,'night','dark31')
    roof(f,3,-68,58.39,34.35,14.24,5,True)
    # End facing the boundary road. The deep fins wrap down over this hall only.
    north=edge(3,-85,z,2)
    glass(north,0,.18,.48,57.99,13.74,41,6,'spandrel','iron31')
    for i in range(14):
        u=(i-6.5)*58/14
        pleat(north,u,3.48, .19 if i<4 or i>10 else 6.17,14.85,False)
        north.beam(u,.83,-.68,1.95,1.19,6.63,'dark31')
    west=edge(-26,-68,z,-1)
    glass(west,0,.24,.11,33.93,14.12,25,6,'spandrel','iron31',.097)
    west.beam(-1.91,.44,4.91,29.75,.64,5.26,'dark31')
    for s in (-1,1):
        west.beam(16.76*s,.79,-1.09,.99,1.62,15.89,'dark31')
        for h in (4.87,9.79):west.beam(s*13.11,.79,h,6.79,1.43,.44,'rim31')
    west.beam(0,.94,12.67,34.5,2.07,2.14,'dark31')
    for j in range(6):west.beam(0,1.987,12.94+.295*j,34.51,.076,.033,'rim31')
    for j in range(9):
        west.beam(4.11*j-16.44,2.03,-1,.61,4.29,5.67,'dark31')
    west.beam(12.69,.95,6.21,6.83,1.51,.61,'cap31')
    # Broad terrace joins both halls while keeping the central passage open at grade.
    f.beam(-28.87,-68,4.04,6.13,34.07,.78,'dark31')
    f.beam(-21.96,-45.29,4.04,19.94,11.49,.78,'dark31')
    f.beam(-28.87,-68,4.82,6.06,34.07,.071,'trim')
    f.beam(-21.96,-45.29,4.82,19.94,11.49,.071,'trim')
    f.beam(-19.22,-45.29,10.52,13.05,11.49,3.06,'iron31')
    for k in (-1,1):
        a=edge(-19.22,-45.29,z,k)
        glass(a,0,6.57,10.97,11.34,1.96,7,1,'pool31','gasket31')
        f.beam(-28.95,-45.29+k*4.62,-.74,.73,.84,4.81,'dark31')
    west.rail(-16.92,14.84,5.79,4.89,22)
    west.rail(16.81,28.32,5.79,4.89,8)
    west.rail(14.84,16.78,9.85,4.89,2)
    edge(-33.84,-51.18,z,0).rail(-2.12,2.12,0,4.89,3)
    # One open stair, with half-landing and a continuous inclined balustrade.
    a=edge(-33.84,-53.15,z,2)
    ground=w.ground(*xy(-33.84,-66.85))-z-.014
    rise=4.89-ground
    a.beam(-.17,-.99,4.31,4.7,2.06,.58,'rim31')
    a.beam(.0,-1.86,-.95,.64,.71,5.27,'dark31')
    for flight in range(2):
        v0=flight*7.42
        for i in range(16):
            h=4.89-rise*(16*flight+i)/32
            v=v0+(i+.5)*.386
            a.beam(0,v,-1.12,4.14,.386,h+1.12,'rim31')
            a.beam(0,v+.177,h-.027,4.17,.043,.054,'trim')
        if not flight:a.beam(0,6.798,-1.12,4.14,1.244,1.12+4.89-rise/2,'rim31')
        for k in (-1,1):
            u=2.04*k
            h=4.89-rise*flight/2
            for dh in (.44,1.08,.02):
                tube(a.pt(u,v0,h+dh),a.pt(u,v0+6.176,h-rise/2+dh),.057,'cap31',6)
                if flight==0:a.beam(u,6.798,h-rise/2+dh,.09,1.244,.091,'cap31')
            for i in range(5):
                a.beam(u,v0+i*1.544,h-rise*i/8-.11,.087,.087,1.22,'cap31')
    # The long street canopy ties the two masses into one entrance on the east.
    east=edge(32,-68,z,1)
    glass(east,0,.184,.39,34,13.06,24,6,'blueglass','iron31')
    for i in range(6):
        east.beam((i-2.5)*5.54,.33,4.68,5.12,.51,1.05,'cap31')
        east.beam((i-2.5)*5.54,.35,9.03,5.12,.48,.93,'cap31')
    for i in range(7):east.beam((i-3)*5.54,1.71,-.68,.81,3.39,14.41,'iron31')
    east.beam(-16.72,2.34,-.62,.99,5.31,15.74,'dark31')
    # Positive distance on this face points toward the annex, opposite the plan depth.
    street=edge(31,0,z,1)
    assert math.dist(street.pt(68,1,0)[:2],xy(32,-68))<.001
    street.beam(52.43,3.53,12.91,65.47,7.94,2.12,'dark31')
    street.beam(52.43,3.58,15.03,65.61,7.98,.18,'rim31')
    for i in range(6):street.beam(52.43,7.53,13.08+.337*i,65.31,.12,.042,'rim31')
    street.beam(62.35,3.12,3.98,45.7,7.49,.82,'dark31')
    street.beam(29.71,5.73,3.98,19.62,2.16,.82,'dark31')
    street.beam(44.8,-2.84,8.51,12.69,11.58,4.57,'iron31')
    glass(street,45.21,3.01,8.67,11.38,3.86,9,3,'spandrel','iron31')
    street.rail(20.2,83.56,6.71,4.8,43)
    for j in range(4):
        u=25.76+10.05*j
        street.beam(u,5.97,-1,.73,.86,5.01,'dark31')
        for k in (-1,1):
            tube(street.pt(u,6.24,4.8),street.pt(u+k*4.98,6.24,12.92),.17,'truss31',8)
        street.beam(u,6.21,4.75,.89,.72,.41,'iron31')
        street.beam(u+4.98,6.18,12.63,.96,.59,.35,'rim31')
    for i in range(3):street.beam(78-i*6.04,5.84,-.91,.68,.78,13.99,'dark31')
    arch.footprint(pad(-36,-67,-26,-50),4.93)
    arch.footprint(pad(31,-85,38.5,-19.7),15.21)

def redpath():
    for i in range(53):
        t=i/52
        yield -83+47*t,-52+52*t+7.1*math.sin(t*pi)

def west_lawn(z):
    # Five welded hoops set into the lawn to the north-west of the hall.
    f=edge(-57.4,-24.6,w.ground(*xy(-57.4,-24.6)),-1)
    for i,(u,v) in enumerate([(-3.92,0),(0,0),(3.92,0),(-1.96,2.56),(1.96,2.56)]):
        def p(j,r,dh):
            a=j*pi/18
            x,y,_=f.pt(u+r*math.cos(a),v+r*math.sin(a),0)
            return x,y,w.ground(x,y)+dh+.18*(i%2)
        for j in range(36):
            for a,b,h,t,m in [(2.13,2.13,-.26,.79,'ring31'),(2.13,1.45,.79,.79,'ringedge31'),(1.45,1.45,.79,-.26,'ring31')]:
                face(m,[p(j,a,h),p(j+1,a,h),p(j+1,b,t),p(j,b,t)])
    for u,v in [(-45,-74),(-44,-66),(-44,28),(-51,32),(-62,7),(-66,17),(-55,19),(-74,-10)]:
        tree(*xy(u,v),3.26,True)
    for u,v in [(-38,-71),(-38,-26),(-41,35),(-51,-5),(-67,-13)]:
        light(*xy(u,v),axis,False,4.97)
    # Slim groups of trees along the side road. Clear the long cantilever and the entrances.
    for i in range(5):
        for j in range(2):
            p=xy(41.92+2.15*j,1.32+6.58*i+2.69*j)
            if w.street.distance(Point(*p))>.81:tree(*p,3.45+.39*math.sin(i*13+j),True)
    for u,v in [(-42,-33),(-45,-29),(-41,-19),(-40,16),(-46,23),(-52,29),(-48,17),(-55,7),(-72,-41),(-62,-48)]:
        p=xy(u,v)
        if w.street.distance(Point(*p))>1.17:tree(*p,2.65+.41*math.sin(u*v))
    for j in range(6):
        tree(*xy(43,-76+j*11.43),3.46,True)
        light(*xy(40.85,-72+j*11.43),axis,False,5.67)
    exclusions.extend([pad(-75,-66,-32,29),pad(31,-86,44,-18)])

