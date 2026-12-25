"""Register the photo-referenced precincts with the original campus terrain before baking."""
import numpy as np
import shapely as sh
from nkit import *
from nkit import pads

# Each adjustment modifies the shared surface. Hold grade at the control polygon
# and feather onto the old mesh using the actual distance to its outer edge.
def bench(g,z,feather=12):
    x,y,a,b=g.bounds
    local=(w.X>x-feather)&(w.X<a+feather)&(w.Y>y-feather)&(w.Y<b+feather)
    dist=sh.distance(g,sh.points(w.X[local],w.Y[local]))
    w.H[local]+=(z-w.H[local])*(1-w.smooth(dist/feather))
def grade():
    import library28
    library28.grade(bench)
    # Northern service street is below the retail arcade. Keep the south plaza.
    bench(box(-89,535,55,545),.55,9)
    bench(box(-90,506,53,523),2,10)
    bench(box(-192,415,-139,453),1.48)
    bench(box(-204,408,-198,452),.82,8)
    bench(box(-231,868,-81,937),-.8,16)
    # The stair at the head of the teaching axis joins a planted elevated walk.
    bench(box(-87,264,57,366),2.51,17)
    bench(box(-46,373,15,387),1.24,9)
    bench(box(-75,216,40,247),1.58)
    bench(box(-264,178,-181,341),2.95,21)
    bench(box(-284,156,-173,159),1.33,21)
    bench(box(-268,171,-177,180),2.95,14)
    # Eastern clinics, raised dining courts, and cut in front of the shop row.
    bench(box(309,125,333,191),1.34,10)
    bench(box(337,139,394,185),3.32,8)
    bench(box(328,119,395,132),1.34,10)
    bench(box(318,44,407,51),1.61,11)
    bench(box(325,57,403,110),2.83,9)
    bench(box(311,48,321,107),1.35,5)
    # Keep the lateral returns of the west entrance stair clear of the
    # five-metre paving grid. The grade change starts inside the building.
    bench(box(318,49,330.1,76.1),1.35,5)
    bench(box(356,-74,449,-20),2.57,11)
    bench(box(365,-9,448,-3),1.26,10)
    bench(box(455,-41,551,-12),3.05)
    bench(LineString([(453,3),(482,5),(536,-3),(551,-4)]).buffer(4),1.24,12)
    bench(box(188,98,258,151),3.46)
    bench(box(224,68,279,75),1.72,12)
    bench(box(157,1,219,17),.78,10)
    # Move the cut to the western end of the art institute. Keep a level
    # approach to the stairs and grade beneath the exposed garage ramp.
    from academic32 import art_front
    g=art_front()
    bench(corners(g,-47,-12,30,1),1.72,8)
    bench(corners(g,-15,6,32,26),-.12,11)
    # The five-metre ground lattice needs the next vertex below the slab
    # too. The final strip returns to the forecourt at v = 12.
    bench(corners(g,14,-3,26,4.7),-1.84,5.3)
    import gatecourt
    gatecourt.grade(bench)
    # Bay shore and approaches. A channel passes all the way under the bridge.
    bench(box(-40,125,8,130),.19,8)
    bench(box(-63,143,29,154),1.56,16)
    bench(box(-33,104,5,112),-1.55,9)
    # Seat the full 16.6 m deck on bank returns, including both outside corners.
    abutments=union_all([box(-58,-52,-42,-25),box(21,-49,38,-20)])
    bench(abutments,.09,12)
    w.lake=w.lake.difference(abutments.buffer(1.5))
    # Eliminate both shoulders as well as the carriageway before computing
    # street buffers, tree exclusions, and the final baked terrain colours.
    from sports32 import mesh_lines
    crossing=box(-42,-48,21,-13)
    for wid,routes in w.roads.items():
        routes[:]=[p for ln in routes for p in mesh_lines(ln.difference(crossing))]
    assert not any(ln.intersects(crossing.buffer(-.1)) for ls in w.roads.values() for ln in ls)
    channel=box(-36,-52,15,-10)
    w.lake=w.lake.union(channel)
    bench(channel,-1.55,8)
    exclusions.append(box(-56,-50,34,-10))
    # Retain the curved lawns between road and administration centre.
    bench(box(-353,-408,-246,-386),.38,15)
    bench(box(-350,-375,-255,-364),-.43,12)
    bench(box(-337,-446,-288,-430),-.13,12)
    # Keep the pond and Tianyin Lake horizontal.
    wet=sh.contains_xy(w.lake.buffer(-1),w.X,w.Y)
    w.H[wet&(w.X<460)&(w.Y<135)]=-1.55
    w.H[wet&(w.X>470)&(w.Y>4)&(w.Y<66)]=-.25
    # A ground-floor passage replaces the obsolete service-road stub at block 12.
    for wid,paths in w.roads.items():
        if wid==5.5:
            paths[:]=[p for route in paths for p in mesh_lines(route.difference(box(-141,898,-121,945)))]
def relief():
    samples={'clinic':((320,163),(344,163)), 'shops':((486,4),(486,-17)),
             'runDining':((316,69),(338,69)), 'south':((-15,111),(-15,146)),
             'northStreet':((-15,540),(-15,515)), 'teaching':((-15,381),(-15,344)),
             'labs':((-223,156),(-223,190)), 'admin':((-306,-371),(-306,-397)),
             'sports':((190,602),(290,468)), 'bridge':((-10,-29),(-47,-35)),
             'gate4':((420,471),(420,450)), 'labEast':((-184,261),(-144,262)),
             'labCourt':((-184,310),(-144,310)), 'bellStair':((-15.5,246),(-15.5,277)),
             'monitor':((105,638),(105,676)), 'basement':((78,97),(78,108))}
    result={k:[round(w.ground(*p),2) for p in pair] for k,pair in samples.items()}
    for k,(a,b) in result.items():assert b-a>.6,(k,a,b)
    return result

def bridge():
    # Bow north in plan and crown in section. Both approach ends meet the ground.
    def pt(x,d,h=0):
        y=-28.55-.0061*(x+8)**2+d
        t=(x+48)/76
        crown=math.sin(math.pi*t)
        z=.104+1.11*crown
        # The cross section stays level over open water. Only the curb height
        # falls at the two ramps into the approach pavements.
        if h==.17:h=.014+.156*w.smooth(min(x+48,28-x)/3.7)
        return (x,y,float(z+h))
    def strip(a,b,d,e,h,k,mat):
        face(mat,[pt(a,d,h),pt(b,d,h),pt(b,e,k),pt(a,e,k)])
    for i in range(38):
        a=-48+2*i;b=a+2
        strip(a,b,-5.4,5.4,0,0,'asphalt27')
        strip(a,b,-8.3,8.3,-.83,-.83,'slate')
        for s in (-1,1):
            strip(a,b,5.4*s,8.3*s,.17,.17,'pavers')
            strip(a,b,5.4*s,5.4*s,-.81,.17,'clad')
            strip(a,b,8.3*s,8.3*s,-.83,.17,'stone')
            strip(a,b,5.08*s,5.21*s,.015,.015,'railwhite')
            if i%3:strip(a,b,.06*s,.15*s,.016,.016,'flax')
            if i in (0,1,35,36):
                for j in range(6):strip(a,b,(.32+j*.83)*s,(.72+j*.83)*s,.028,.028,'railwhite')
            if i<2 or i>35:continue
            for r in (.48,.81,1.18):
                tube(pt(a,8*s,r),pt(b,8*s,r),.072 if r==1.18 else .042,'railwhite',6)
            for x in ([a,b] if i==35 else [a]):
                bar(*pt(x,8*s,.16),.19,.23,1.18,'railwhite')
                bar(*pt(x,8*s,1.33),.28,.29,.1,'railwhite')
            if i in (3,14,24,34):
                tube(pt(a,6*s,.17),pt(a,6*s,6.6),.114,'clad',8,.067)
                tube(pt(a,6*s,6.6),pt(a,4.23*s,7.14),.07,'clad',6)
                bar(*pt(a,4.11*s,7),.32,.92,.14,'railwhite')
    for x in (-44,24):
        bar(*pt(x,0,-2.42),1.5,16.58,1.61,'concrete')
    for x in (-41,-23,3,21):
        for d in (-6,0,6):
            tube((x,pt(x,d)[1],-2.7),pt(x,d,-.76),.61,'stone',10)
        bar(*pt(x,0,-1.25),1.55,15.51,.6,'concrete')
    for x in (-49,29):
        for d in (-7,7):
            a,b,h=pt(x,d)
            tube((a,b,h-.2),(a,b,h+.58),.19,'stone',8)
    arch.record('Xuehai Bay bridge',1,1.21)

def build():
    import housing32,academic32,halls30,gatecourt
    textures()
    # Open sight lines along the entrances and keep canopy edges clear of paths.
    exclusions.extend([box(-86,534,54,549),box(308,119,394,139),box(309,139,337,189),box(306,46,328,104),box(313,-47,379,-18),box(67,89,113,131),box(339,6,436,48),
                       box(-27,236,-4,286),box(204,381,241,423),box(204,47,274,91),
                       box(-154,843,-123,900),box(-305,-206,-286,-158)])
    with section('Bridge'):bridge()
    used=housing32.build()|academic32.build()|halls30.build()|gatecourt.build()
    finish()
    return used
def pave(pic):
    from landscape import fill,line
    for g,col in pads:fill(pic,g,col)
    import halls30
    halls30.plaza_finish(pic)
    for a,b in [(-55,-46),(26,35)]:
        def end(x,d=0):return (x,-28.55-.0061*(x+8)**2+d)
        for s in [-1,1]:
            fill(pic,Polygon([end(a,5.36*s),end(b,5.36*s),end(b,8.26*s),end(a,8.26*s)]),'#bdbdb1')
        fill(pic,Polygon([end(a,5.38),end(b,5.38),end(b,-5.38),end(a,-5.38)]),'#66686b')
    # Joint pattern baked directly into the terrain surface to follow each grade.
    d=ImageDraw.Draw(pic)
    for x0,y0,x1,y1 in [(-90,230,59,267),(311,136,329,185),(-217,867,-127,927),
                          (354,-44,372,-9),(314,52,326,101)]:
        for x in range(x0,x1,3):line(d,[(x,y0),(x,y1)],'#aaa99f',.27)
        for y in range(y0,y1,3):line(d,[(x0,y),(x1,y)],'#aaa99f',.27)
