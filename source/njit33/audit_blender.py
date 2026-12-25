"""Reopen and verify the local GLB. Run in the dedicated, empty or factory Blender session."""
from pathlib import Path
import bpy, json, hashlib, math, gzip, sys
from mathutils import Vector

root=Path(__file__).resolve().parents[2]
manifest=root/'assets/campus-v33/manifest.json'
data=json.loads(manifest.read_text())
updated='--njit34' in sys.argv
version=34 if updated else 33
glb=root/f'NJIT-{version}.glb'
output=root/f'NJIT-{version}.blend'
if updated:
    sys.path.insert(0,str(root/'source/njit34'))
    import unpack,zhicheng
    assert unpack.assemble()==glb.read_bytes()
    data.update(json.loads((unpack.FOLDER/'manifest.json').read_text()))
else:
    assert gzip.decompress(b''.join((manifest.parent/name).read_bytes() for name,size in data['parts']))==glb.read_bytes()
assert hashlib.sha256(glb.read_bytes()).hexdigest()==data['sha256']
scene=bpy.context.scene
# Do not clear unrelated work in an interactive Blender session.
assert (not bpy.data.filepath and {o.name for o in scene.objects}<={'Cube','Camera','Light'}) or (
       bpy.data.filepath==str(output) and scene.get(f'campus{version}_owned')==True)
for ob in list(scene.objects):bpy.data.objects.remove(ob,do_unlink=True)
for collection in list(bpy.data.collections):bpy.data.collections.remove(collection)
bpy.data.orphans_purge(do_recursive=True)
scene[f'campus{version}_owned']=True
assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(glb),merge_vertices=False)
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='METERS'
objects=[o for o in scene.objects if o.type=='MESH']
names={o.name for o in objects}
assert {'CY_Library_Stacks','Faculty','CY_Xuehai_Seminar','Residence','Terrain','CY_Boundary_Road',
        'CY_Bay_Atrium','CY_Design_bone','CY_Square_Paving'}<=names,sorted(names)[:8]
assert all(any(n.startswith('CY_Gate%d_'%j) for n in names) for j in range(1,6))
assert sum(len(o.data.polygons) for o in objects)==data['triangles']
assert data['ringClosed'] and data['gateCount']==5 and data['version']==version
# Verify the imported coordinates, including the east/north conversion from glTF.
def extent(key):
    vs=[o.matrix_world@Vector(p) for o in objects if o.name.startswith('CY_'+key+'_') for p in o.bound_box]
    assert vs,key
    return [(min(v),max(v)) for v in zip(*vs)]
bpy.context.view_layer.update()
west,east=extent('WestGarden'),extent('EastGarden')
stairs,hall,annex=extent('SouthSteps'),extent('SportsCentre'),extent('Annex')
seats,roof,walk=extent('Seats'),extent('Canopy'),extent('Ramp')
assert west[1][1]<-380 and -430<east[1][0]<-395 and east[1][1]<-300
assert sum(west[0])<sum(east[0]) and sum(west[1])<sum(east[1])
assert 'timber' not in names  # old pier cap was a global timber mesh
# Measure on the diagonal axis of the north-up sports-park reference, not
# the bounding rectangles of the rotated buildings. Positive depth faces SW.
def depths(prefix):
    values=[(290-p.x+468-p.y)/math.sqrt(2) for o in objects if o.name.startswith('CY_'+prefix)
            for v in o.data.vertices for p in [o.matrix_world@v.co]]
    return min(values),max(values)
front=depths('SouthSteps_')
assert front[0]>39 and front[1]>56 and depths('Annex_night')[1]<-39
# V frames must be on the east terrace at the junction of the two halls.
truss=depths('Annex_truss31')
assert -62<truss[0]<-59 and -22<truss[1]<-19,truss
assert all(sum(stairs[k])<sum(hall[k])-45 for k in (0,1))
# The landing is west of the east-facing seats, under the return of the canopy.
assert walk[0][1]<seats[0][0] and walk[0][0]<roof[0][0]<walk[0][1]
assert roof[0][1]>seats[0][1] and seats[1][0]<roof[1][0]<roof[1][1]<seats[1][1]
assert roof[1][0]>hall[1][1]+45 and walk[1][0]>hall[1][1]+7
deck=bpy.data.objects['CY_Ramp_concrete']
# Sample the walking surface through the full ramp, excluding the edge parapet.
deck_top=max((deck.matrix_world@v.co).z for v in deck.data.vertices
             if (deck.matrix_world@v.co).x>108)
assert abs(deck_top-roof[2][0])<.01 and abs(deck_top-3.97)<.01
assert all('CY_Seats_'+m in names for m in ('seatred','seatblue','seatyellow'))
# Sample the imported mesh itself, including the patches removed for paving.
def elevation(key,x,y):
    o=bpy.data.objects[key]
    origin=o.matrix_world.inverted()@Vector((x,y,60))
    direction=o.matrix_world.inverted().to_3x3()@Vector((0,0,-1))
    hit,co,_,_=o.ray_cast(origin,direction)
    return (o.matrix_world@co).z if hit else None
def terrain(x,y):
    for name in ('Terrain','CY_Square_Paving','CY_Boundary_Road','CY_Boundary_Verge',
                 'CY_Paving30_Gym','CY_Paving30_Avenue','CY_Paving30_Arts','CY_Paving30_LabRoad','CY_Paving30_Fork','CY_Paving30_Engineering'):
        h=elevation(name,x,y)
        if h is not None:return h
    raise ValueError((x,y))
control={'clinic':((320,163),(344,163)), 'shops':((486,4),(486,-17)),
         'runDining':((316,69),(338,69)), 'south':((-15,111),(-15,146)),
         'northStreet':((-15,540),(-15,515)), 'teaching':((-15,381),(-15,344)),
         'labs':((-223,156),(-223,190)), 'admin':((-306,-371),(-306,-397)),
         'sports':((190,602),(290,468)), 'bridge':((-10,-29),(-47,-35)),
         'gate4':((420,471),(420,450)), 'labEast':((-184,261),(-144,262)),
         'labCourt':((-184,310),(-144,310)), 'bellStair':((-15.5,246),(-15.5,277)),
         'monitor':((105,638),(105,676)), 'basement':((78,97),(78,108))}
for district,pair in control.items():
    h=[terrain(*xy) for xy in pair]
    assert h[1]-h[0]>.6 and all(abs(a-b)<.012 for a,b in zip(h,data['relief'][district])),(district,h)
# Check slopes on the imported surfaces, independently of the generator.
for y in (540,555,571,588,603,618,634):
    height=elevation('CY_Ramp_concrete',105,y)
    target=3.97-max(0,602.86876-y-32)*4.905/40
    assert abs(height-target)<.016,(y,height,target)
assert walk[1][1]<636
def surface_height(material,x,y):
    levels=[elevation(name,x,y) for name in material]
    return max(h for h in levels if h is not None)
red=['CY_Monitor_redpave','CY_Monitor_border']
levels=[surface_height(red,105,y) for y in range(640,675)]
assert all(b>a for a,b in zip(levels,levels[1:])) and levels[-1]-levels[0]>1.38
assert min(surface_height(red,105,y)-terrain(105,y) for y in range(640,675))>.01
ramp=[elevation('CY_Clinic_pavers',327.57,171.82+i) for i in range(17)]
assert all(a>b for a,b in zip(ramp,ramp[1:]))
assert abs(elevation('CY_Clinic_pavers',327.57,188.05)-terrain(327.57,188.05))<.055
assert abs(elevation('CY_North12_zinc',-182.7,900.5)-3.28)<.01
assert elevation('CY_Dining_step',-62,423.1)>5.2
assert elevation('CY_Dining_step',-52.15,427.4) is None
assert elevation('CY_CuiDining_pavers',-194,423.33)>1.7
assert elevation('CY_RunTwo_concrete',322,62.46)>3.11
# Read the actual surfaces along the front stair and both of its returns.
for dx,dy in [(1,0),(0,-1),(0,1)]:
    for k in range(10):
        x=317.36+.41*(k+.5) if dx else 325.71
        y=62.46+dy*(10.705-.41*(k+.5))
        step=elevation('CY_RunTwo_concrete',x,y)
        assert abs(step-(1.52+.18*k))<.007 and step-terrain(x,y)>.13,(x,y,step,terrain(x,y))
# Four clear rows separated by ochre lintels in front of the side tower.
screen=bpy.data.objects['CY_RunTwo_ryyellow']
for y in (59.02,62.46,65.9):
    for h in (6.3,8.76,11.25,13.55,7.48,9.94,12.36,15.13):
        start=screen.matrix_world.inverted()@Vector((322,y,h+2.83))
        direction=screen.matrix_world.inverted().to_3x3()@Vector((1,0,0))
        hit=screen.ray_cast(start,direction,distance=1.55)[0]
        assert hit==(h in (7.48,9.94,12.36,15.13)),(h,y,hit)
assert elevation('CY_RunDining_pavers',370,-32.02)>2.59
assert 'CY_Labs_pavers' not in names
# The four outer corners of the crown must form a square centered on
# the single gallery, and all four dark shafts must land below grade.
roofblock=bpy.data.objects['CY_Skywalk_darkstone']
verts=[roofblock.matrix_world@v.co for v in roofblock.data.vertices]
for d,center in [(0,-15.5),(1,263.1)]:
    a,b=min(p[d] for p in verts),max(p[d] for p in verts)
    assert abs(b-a-10.2)<.001 and abs((a+b)/2-center)<.001
for x in (-58.5,27.5):assert elevation('CY_Skywalk_darkstone',x,263.1) is None
assert elevation('CY_Skywalk_darkstone',-15.5,263.1) is None
assert elevation('CY_Skywalk_roofglass30',-15.5,263.1)>16.6
for x in (-16.78,-14.22):assert elevation('CY_Skywalk_darkstone',x,263.1)>16.8
# Direct tests of the user's two red alignments. Intersect the actual mesh,
# including all kerbs and supports where the old X marks were drawn.
sky=[n for n in names if n.startswith('CY_Skywalk_')]
for x in (-41.25,10.25):
    for i in range(79):
        y=229.55+.5*i
        assert abs(elevation('CY_Skywalk_span30',x,y)-7.30)<.002,(x,y)
    for y in (243.7,246.3,248.91):
        assert elevation('CY_Skywalk_pier30',x,y) is None
        assert 6.69-terrain(x,y)>4.6
for s in (-1,1):
    for dx in (17,45):
        for y in (235,241,247,251):
            for n in sky:
                assert elevation(n,-15.5+s*dx,y) is None,(n,s,dx,y)
    for j in (28.05,34,43,53,61,69,74):
        for n in sky:
            assert elevation(n,-15.5+s*j,263.1) is None,(n,s,j)
    for y in (258.8,263,266.84):
        assert all(elevation(n,-15.5+s*69,y) is None for n in sky)
    for dx in (6,10,15,20,22,23.64,23.68,24.55,25.75):
        assert abs(elevation('CY_Skywalk_span30',-15.5+s*dx,263.1)-7.3)<.002
    for y in (243.75,246.35,248.85):
        for k in range(45):
            assert elevation('CY_Skywalk_pier30',-15.5+s*k,y) is None
def flight(key,x,y,n,run,z0,rise):
    hs=[elevation('CY_'+key,x,y+(i+.5)*run) for i in range(n)]
    assert all(h is not None and abs(h-(z0+rise*(1-i/n)))<.012 for i,h in enumerate(hs)),(key,hs)
    assert abs(terrain(x,y+n*run)-z0)<.042,(key,terrain(x,y+n*run))
flight('Skywalk_stair30',-15.5,268.2,35,.396,2.51,4.79)
flight('SouthHall_tread30',-15.5,233.79,12,.38,1.58,1.86)
flight('GateBank_basalt30',420.4,456.8417,7,.452,1.18,1.22)
for s in (-1,1):
    x=-15.5+s*82.7
    toe=19.6 if s<0 else 21.58
    levels=[elevation('CY_ClassEntry_landing30',x+s*d,312.6) for d in (10.12,12,14,17,19,toe)]
    assert all(a>b for a,b in zip(levels,levels[1:])),levels
    assert abs(levels[-1]-terrain(x+s*toe,312.6))<.07,(x,levels[-1],terrain(x+s*toe,312.6))
for name,(peak,crossfall) in data['roadGrades'].items():
    assert peak<7 and crossfall<3,(name,peak,crossfall)
for y in (261,309.7):
    heights=[terrain(x,y) for x in range(-184,-144)]
    assert all(a<=b+.01 for a,b in zip(heights,heights[1:])) and max(heights)-min(heights)>1.24
assert max(abs(terrain(x,y)-2.4) for x in (412,448,503) for y in (275,336,395,450))<.016
for x in (-20.01,-10.99):
    for y in (258.59,267.61):
        assert elevation('CY_Skywalk_basalt29',x,y)>14
        assert min((bpy.data.objects['CY_Skywalk_basalt29'].matrix_world@v.co).z for v in bpy.data.objects['CY_Skywalk_basalt29'].data.vertices if abs(v.co.x-x)<.61 and abs(v.co.y-y)<.61)<terrain(x,y)
# The pairs of avenue trees must start north of the new stair and the cross path.
trunks=bpy.data.objects['trunk']
assert not any(-25.2<a.x<-5.8 and 262<a.y<286 for v in trunks.data.vertices for a in [trunks.matrix_world@v.co])
# Sample the imported geometry, not the construction dimensions.
assert abs(data['bellNorth']-263.1)<.001
assert all(elevation('CY_Skywalk_span30',-15.5+s*12,254.8) is None for s in (-1,1))
assert elevation('CY_Skywalk_bell30',-15.5,263.1)>12
assert elevation('CY_Skywalk_bell30',-15.5,254.8) is None
assert elevation('CY_Skywalk_stair30',-15.5,262) is None
for s,label in [(1,'EastLinks'),(-1,'WestLinks')]:
    group_names=[n for n in names if n.startswith('CY_'+label+'_')]
    for lo,hi in [(282.35,305.75),(319.45,344.15)]:
        for i in range(1,23):
            y=lo+(hi-lo)*i/23
            x=-15.5+s*25.75
            assert abs(elevation('CY_'+label+'_walk31',x,y)-7.41)<.012
            assert surface_height(group_names,x,y)<7.45
            assert abs(elevation('CY_'+label+'_tar31',-15.5+s*82.1,y)-19.709)<.012
        for dx in (37.2,76.4):
            for t in (.22,.5,.78):
                p=(-15.5+s*dx,lo+t*(hi-lo))
                assert all(elevation(n,*p) is None for n in names if n.startswith(('CY_Towers_','CY_'+label+'_'))),(label,p)
assert not any(n.endswith('_Atrium') and n.startswith('CY_Towers_') for n in names)
# Probe the exported solids, including horizontal section lines underneath roofs.
def hits(group,origin,vector,length):
    found=set()
    for n in names:
        if not n.startswith('CY_'+group+'_'):continue
        obj=bpy.data.objects[n]
        inv=obj.matrix_world.inverted()
        if obj.ray_cast(inv@Vector(origin),inv.to_3x3()@Vector(vector),distance=length)[0]:
            found.add(n)
    return found
if updated:zhicheng.audit(elevation,hits)
for z in (2.93,4,5.56):
    for y in (259.4,262.9,266.2):
        assert not hits('Skywalk',(-23.1,y,z),(1,0,0),15.2)
    for x in (-18.5,-15.5,-12.5):
        assert not hits('Skywalk',(x,256.6,z),(0,1,0),11.47)
for s in (-1,1):
    for y in (275.5,312.6,351):
        x=-15.5+s*26.43
        assert 'CY_Towers_oxide32' in hits('Towers',(x,y+6.1,12.12),(0,-1,0),2)
        assert 'CY_Towers_oxide32' in hits('Towers',(x,y-6.1,12.12),(0,1,0),2)
# Check push bar centre lines against both interior walks and both long spans.
for s,hall in [(-1,'WestLinks'),(1,'EastLinks')]:
    x=-15.5+s*25.75
    for group,y in [('Skywalk',270.566),('SouthHall',231.774),(hall,280.674),(hall,307.426),(hall,317.774),(hall,345.826)]:
        obj=bpy.data.objects['CY_'+group+'_turquoise30']
        points=[obj.matrix_world@v.co for v in obj.data.vertices]
        xs=[p.x for p in points if abs(p.x-x)<2.32 and abs(p.y-y)<.25 and 8.1<p.z<8.6]
        assert xs and abs((max(xs)+min(xs))/2-x)<.005,(group,y,x,xs)
    for y in (234,241,249,257,262.8,267.8,269.65):
        assert abs(elevation('CY_Skywalk_deck30',x,y)-7.328)<.005
        assert not hits('Skywalk',(x,y,7.42),(0,0,1),2.4)
    assert elevation('CY_Skywalk_span30',-15.5+s*23,249) is None
    # The stair-side shoulders at both piers have a floor and no inner rail,
    # post or plinth. The two rails on the opposite drop must remain intact.
    shoulder=-15.5+s*4.978
    for v in (3.02,3.25,3.43,3.6,3.81,3.88):
        assert abs(elevation('CY_Skywalk_clad',shoulder,263.1+v)-7.30)<.005
        assert not hits('Skywalk',(shoulder,263.1+v,7.32),(0,0,1),1.44)
        assert elevation('CY_Skywalk_iron29',shoulder,263.1-v)>8.5
    # Continuous cap and steel guard rails at both stair returns.
    for j in range(20):
        y=265.98+j*.12
        a=-15.5+s*8.27
        assert elevation('CY_Skywalk_terrace27',a,y)>8.075
        assert elevation('CY_Skywalk_iron29',a,y)>8.55
        # The existing square bell columns separate the centre aisle from both returns.
        for start,span in [(-19.25,7.50),(-15.5+s*5.23,2.8*s)]:
            assert not hits('Skywalk',(start,y,7.59),(1 if span>0 else -1,0,0),abs(span))
for south,north in [(198,226),(246,275),(296,323)]:
    y=(south+north)/2
    # Front walks stay open. Rear buildings match the four-storey roof.
    assert abs(elevation('CY_Labs_labroof32',-184,y)-7.875)<.01
    for z in (4.2,6.45,9.9):
        assert not hits('Labs',(-189.5,y,z),(1,0,0),11)
    for b in (south-5,south+4,y,north-4,north+5):
        assert abs(elevation('CY_Labs_roof',-249,b)-19.09)<.012
    assert elevation('CY_Labs_labroof32',-249,y) is None
    for i in range(4):
        for s in (-1,1):
            z=3.33+i*3.94+1.51
            assert 'CY_Labs_Lab' in hits('Labs',(-249+s*6.5,y-6,z),(-s,0,0),3)
for x in (-46.35,15.09):
    for y in (187,195,204):
        assert abs(elevation('CY_Bay_walkway32',x,y)-1.68)<.01
        assert abs(elevation('CY_Bay_ridge32',x,y)-5.52)<.05
        for z in (2.19,4.7,7.65):
            assert not hits('Bay',(x-3,y,z),(1,0,0),6)
# South Hall. Measure from the first-floor portico northward and upward.
assert 'CY_Bay_down32' not in names
for x in (-18.78,-15.5,-12.22):
    levels=[elevation('CY_Bay_stone',x,180.79)]
    for j in range(19):
        y=180.975+(j+.5)*.35
        levels.append(elevation('CY_Bay_stair33',x,y))
        assert not hits('Bay',(x,y,levels[-1]+.04),(0,0,1),2.21)
    levels.append(elevation('CY_Bay_deck33',x,187.68))
    assert len(levels)==21 and all(abs(h-(4.111+3.199*i/20))<.005 for i,h in enumerate(levels)),levels
    for j in range(41):
        y=187.74+j*.564
        assert abs(elevation('CY_Bay_deck33',x,y)-7.31)<.004
        assert not hits('Bay',(x,y,7.33),(0,0,1),2.36)
for y in (190,195,200.91,207.47):
    for z in (2.3,3.41,5.99):
        assert not hits('Bay',(-18.97,y,z),(1,0,0),6.94)
    for x in (-19.36,-11.64):
        assert elevation('CY_Bay_rail33',x,y)>8.35
assert 'CY_Bay_smoke' in hits('Bay',(-15.5,209.55,8.87),(0,1,0),1.6)
assert 'CY_Bay_smoke' not in hits('Bay',(-15.5,209.55,3.61),(0,1,0),1.6)
assert 'CY_NorthLabs_ochre32' in hits('NorthLabs',(-558.59,85,1.15),(0,1,0),5)
assert not hits('NorthLabs',(-543.37,96,1.3),(0,1,0),10)
assert elevation('CY_Dining_asphalt',-62,423.07)>16.5
assert elevation('CY_Dining_asphalt',-95,422.39)>16.5
assert not hits('Dining',(-64,423,8),(1,0,0),8)
# An uninterrupted turn and thirty-two treads, measured on the local SW axis.
def gymxy(u,v):
    return (290+(u-v)/math.sqrt(2),468-(u+v)/math.sqrt(2))
for u in (-5.82,14.11,34.51):
    for i in range(32):
        q=gymxy(u,44.76+(i+.5)*.388)
        assert abs(elevation('CY_SouthSteps_gymstone32',*q)-(6.27-4.81*i/32))<.009
for u in (32.34,34.51):
    for v in (32,39.5,39.72,43.81):
        group='SportsCentre' if v<39.6 else 'SouthSteps'
        q=gymxy(u,v)
        deck_mat='dark31' if v<39.6 else 'gymstone32'
        h=elevation('CY_'+group+'_'+deck_mat,*q)
        assert h is not None and abs(h-6.27)<.02,(u,v,h)
        assert not hits(group,(*q,6.35),(0,0,1),1.91)
# The two balcony stacks appear on both faces of each residence connector.
# Read floors and gaps back from the plan rather than the generator.
ways={i:(t,p) for i,t,p in json.loads((root/'assets/campus23.json').read_text(encoding='utf8'))['ways']}
dorm_checks=0
for key,ids in [('CuiDorm',[467733220,467729320,467733221,467729321,467729322,*range(467729324,467729329)]),
                ('RunDorm',range(467733897,467733908))]:
    for i in ids:
        tags,pts=ways[i]
        xx,yy=zip(*pts)
        y0,y1=round(min(yy)),round(max(yy))
        count=3 if i in (467733220,467729320,467733221,467733906,467733903) else 2
        d=16.1 if y1-y0<60 or count==3 else 19.4
        pitch=(y1-y0-d)/(count-1)
        for j in range(count-1):
            mid=y0+d/2+(j+.5)*pitch
            candidates=(614,) if i==467733903 else (round(min(xx))+5,round(max(xx))-5)
            shell_mat='clad' if key=='CuiDorm' else 'tiles'
            x=next(x for x in candidates if elevation('CY_'+key+'_'+shell_mat,x,mid) is not None)
            for s in (-1,1):
                for edge in (-1,1):
                    y=mid+edge*(pitch-d-.09)*.322
                    top=elevation('CY_'+key+'_smoke',x+s*5,y)
                    assert top is not None,(key,i,x,y)
                    for k in range(6 if key=='CuiDorm' else 5):
                        assert 'CY_'+key+'_smoke' in hits(key,(x+s*5.62,y,top-1-k*3.14),(-s,0,0),.8)
            dorm_checks+=1
assert dorm_checks==26
# Every rack top is two triangles. No panels or roofs cover either 06 courtyard.
solar=[o for o in objects if o.name.endswith('_solar32')]
assert len(solar)==3 and sum(len(o.data.polygons) for o in solar)==2*sum(data['solarTables'].values())
for x0,y0 in [(-596,9),(-632,-36)]:
    for dx in (-5,0,5):
        for dy in (-5,0,5):
            # Trees are intentional. The top of a canopy remains well below the roof.
            for n in names:
                if n.startswith('CY_Engineering_'):
                    z=elevation(n,x0+dx,y0+dy)
                    assert z is None or (z<10 and n.endswith(('_olive','_cypress','_leaf','_fern','_trunk','_chalk'))),(n,x0+dx,y0+dy,z)
for obj in solar:
    assert obj.data.uv_layers.active and obj.data.polygons[0].normal.z>.96
for x,y in [(-596,-122),(-600,-155),(-603,-53),(-708,-79)]:
    assert any(elevation(o.name,x+dx,y+dy) is not None for o in solar for dx in (-1.5,0,1.5) for dy in (-1.6,0,1.6))
def roof_sample(k,u,v):
    x=290+(u-v)/math.sqrt(2)
    y=468-(u+v)/math.sqrt(2)
    return surface_height([n for n in names if n.startswith('CY_'+k+'_')],x,y)
for name,u,v,step,num in [('SportsCentre',0,0,79.11*.861/7,7),('Annex',3,-68,34.35*.861/5,5)]:
    for j in range(num):
        a=v+(j-(num-1)/2)*step
        assert roof_sample(name,u,a)-roof_sample(name,u,a+2)>.78
assert roof_sample('Annex',36,-46)>16.5
assert all(elevation(n,290+(36-46)/math.sqrt(2),468-(36+46)/math.sqrt(2)) is None
           for n in names if n.startswith('CY_Annex_'))
assert roof_sample('SportsCentre',0,0)-roof_sample('Annex',3,-68)>5.1
wenli=[n for n in names if n.startswith('CY_Wenli_')]
assert surface_height(wenli,233,145)-surface_height(wenli,277,153)>2.9
assert surface_height(wenli,188,112.29)>33 and surface_height(wenli,192,112.29)>33
assert surface_height(wenli,191.9,136.84)<25
assert 'CY_Wenli_slate' not in names and 'CY_Wenli_pavers' not in names
a=math.pi+math.atan2(2.05,93.74)
def art(u,d):return (98+math.cos(a)*u+math.sin(a)*d,95.39+math.sin(a)*u-math.cos(a)*d)
for u in (16.3,19.75,23.2):
    depths=[1.51+.25*k for k in range(32)]
    garage=[elevation('CY_ArtEntry_slate',*art(u,d)) for d in depths]
    assert all(a<b for a,b in zip(garage,garage[1:]))
    err=min(z-terrain(*art(u,i)) for i,z in zip(depths,garage))
    assert err>0,(u,err)
    assert abs(elevation('CY_ArtEntry_pavers',*art(u,13.02))-terrain(*art(u,13.02)))<.05
heights=[elevation('CY_ArtEntry_pavers',*art(9,13.34-(k+.5)*.38)) for k in range(15)]
assert all(.15<b-a<.18 for a,b in zip(heights,heights[1:]))
assert .14<heights[0]-terrain(*art(9,13.34))<.21 and heights[-1]>2.34
# Independent row lengths and the covered span, sampled from the exported seats.
rows={}
for tint in ('seatred','seatblue','seatyellow'):
    ob=bpy.data.objects['CY_Seats_'+tint]
    for v in ob.data.vertices:
        p=ob.matrix_world@v.co
        rows[round(p.x,1)]=max(rows.get(round(p.x,1),0),abs(p.y-602.86876))
for x0,count,depth in [(135.6,6,.88),(127.6,13,.92)]:
    half=[max(r for x,r in rows.items() if abs(x-x0+depth*(i+.56))<.33) for i in range(count)]
    assert half[-1]<half[0]-(15 if count==13 else 1) and all(b<=a for a,b in zip(half,half[1:])),half
assert 65<roof[1][1]-roof[1][0]<68
for key,x,y in [('LakeEast',605.82,-353.68),('LakeWest',515.18,-376.25),('LakeLobby',541.17,-310.41)]:
    bounds=extent(key)
    assert abs(sum(bounds[0])/2-x)<3 and abs(sum(bounds[1])/2-y)<3
    assert (bounds[2][1]<16 if key=='LakeLobby' else bounds[2][1]>25)
assert elevation('CY_RunTwo_ryroof',381,78)-elevation('CY_RunTwo_ryconcrete',345,74)>4.1
assert elevation('CY_RunDining_ivory',407,-28)>elevation('CY_RunDining_ryroof',407,-48)+1.33
for side,j,u,d,going,rest in [('SW',0,-1,55.1,.54,2.25),('NE',2,0,53.92,.431,1.68),('NW',3,-3,58.65,.397,1.83)]:
    ang=math.radians(-33.25+90*j)
    def sample(v):return (-181+math.cos(ang)*u+math.sin(ang)*v,4+math.sin(ang)*u-math.cos(ang)*v)
    toe=d+32*going+rest
    heights=[elevation('CY_Lib'+side+'_concrete',*sample(toe-(k+.5)*going-(rest if k>=16 else 0))) for k in range(32)]
    assert all(.165<b-a<.185 for a,b in zip(heights,heights[1:])),(side,heights)
    assert .13<heights[0]-terrain(*sample(toe))<.22 and heights[-1]>6.65
assert data['roadChecks']['after']==0 and data['roadChecks']['channelSamples']==165
for x in range(-31,13,3):
    for y in (-35,-30,-25):assert abs(terrain(x,y)+1.55)<.01
assert elevation('CY_Bridge_asphalt27',-10,-29)>terrain(-10,-29)+2.7
for x in (-47.99,27.99):
    for offset in (-8.,0,8.):
        y=-28.55-.0061*(x+8)**2+offset
        surface=elevation('CY_Bridge_pavers' if offset else 'CY_Bridge_asphalt27',x,y)
        assert abs(surface-terrain(x,y))<.06,(x,y,surface,terrain(x,y))
labels={'Library':'05  逸夫图书馆','Lanterns':'05  逸夫图书馆','Xuehai':'03  学海苑教学组团',
        'Towers':'03  学海苑教学组团','Athletics':'06a  田径场设施','SportsCentre':'06b  天健苑体育中心主馆',
        'SouthSteps':'06c  南侧广场与西南向大台阶','Annex':'06d  副馆与双层连廊','SportsPark':'06e  体育公园',
        'Stand':'06f  西看台','Seats':'06g  西看台座席','Canopy':'06h  西看台挑棚','Ramp':'06i  西看台背坡',
        'WestGarden':'01b  映天路西侧阶梯园','EastGarden':'01c  映天路东侧林园',
        'Bay':'04  学海湾南馆与临水平台','Zhixin':'02a  至馨苑综合服务楼','Link':'02b  二层连廊',
        'Dining':'02c  萃园一食堂','Parcel':'02d  快递服务中心','Square':'02e  萃园广场与学海路',
        'Boundary':'08  校界围墙与外围道路','Design':'07  至美苑设计楼','Yingtian':'01a  天印湖映天路'}
labels.update({'Gate'+str(i):'09'+chr(96+i)+'  '+str(i)+' 号门' for i in range(1,6)})
extra={'Pavilion':'06j  北田径场红砖广场配楼','Clinic':'12  校门诊部与坡道','North12':'13a  萃园十二幢','CuiDorm':'13b  萃园公寓',
       'RunDorm':'13c  润园公寓','CuiDining':'02f  萃园二食堂','RunDining':'14a  润园一食堂','RunTwo':'14b  润园二食堂',
       'Monitor':'06k  体质监测中心与下坡','LibSW':'05a  图书馆西南大楼梯','LibNE':'05b  图书馆东北大楼梯',
       'LibNW':'05c  图书馆西北大楼梯','LibSE':'05d  图书馆临湖入口','LibFronts':'05e  图书馆幕墙与花窗',
       'PondStreet':'15  润园小吃街','NStreet':'02g  北区商街','Bridge':'04b  学海湾南桥',
       'Wenli':'07b  至和苑文理楼','Labs':'16  基础实验中心','Admin':'17  湖畔行政楼',
       'WestLabs':'18  工程实践区','Skywalk':'03b  教学楼架空连廊',
       'Information':'19  信息楼','Business':'20  商学院'}
assert all(any(n.startswith('CY_'+k+'_') for n in names) for k in extra)
extra.update(ArtEntry='07c  艺术与设计学院入口',LakeEast='09f  5 号门湖畔东楼',
             LakeWest='09g  5 号门湖畔西楼',LakeLobby='09h  5 号门湖畔前厅',LakeCourt='09i  湖畔连廊',
             RunSquare='14c  润园广场')
extra.update(Paving30='00b  学海苑、至行苑、艺设楼、基础实验楼和四号门铺装',SouthHall='03c  南馆双塔与大堂',ClassEntry='03d  东西馆外侧门廊',GateBank='09j  四号门与田径场边坡')
extra.update(WestLinks='03e  西馆二层步道与四层连廊',EastLinks='03f  东馆二层步道与四层连廊',
             NorthLabs='18b  至行苑 07 至 10 号楼',Engineering='18c  06 号楼与内院',WestPlaza='18d  至行苑前场与停车',
             ParkRings='06l  运动草坪与环形雕塑')
labels.update(extra)
groups={}
def group(label):
    if label not in groups:
        col=bpy.data.collections.new(label)
        scene.collection.children.link(col)
        groups[label]=col
    return groups[label]
def relocate(ob,label):
    for c in list(ob.users_collection):c.objects.unlink(ob)
    group(label).objects.link(ob)
for o in objects:
    assert o.data.materials and len(o.data.vertices)>0
    mat=o.active_material
    assert mat and mat.node_tree
    key=o.name.split('_')[1] if o.name.startswith('CY_') else ''
    label=labels.get(key,'00  地形与水面' if o.name=='Terrain' else '10  校园其余建筑与绿化')
    relocate(o,label)
    if o.name=='Terrain':assert len(o.data.uv_layers)==1 and o.dimensions.z>6
    imgs=[node for node in mat.node_tree.nodes if node.type=='TEX_IMAGE']
    for node in imgs:assert node.image and node.image.size[0]>0 and o.data.uv_layers.active
    shader=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not shader:continue
    mat.diffuse_color=shader.inputs['Base Color'].default_value
    if o.name.rsplit('_',1)[-1] in ('sea','glass','mirror','spandrel','bayblue','inkglass','blueglass','frost','vitreous','mist30','ice30','wnLight','artBlue','artglass','roofglass30','bay30'):
        shader.inputs['Roughness'].default_value=.235
        shader.inputs['Metallic'].default_value=.24
    if o.name.endswith('_solar32'):
        shader.inputs['Roughness'].default_value=.29
        shader.inputs['Metallic'].default_value=.41
    if o.name.endswith(('_fold31','_main31','_blade31','_pvEdge','_cap31')):
        shader.inputs['Roughness'].default_value=.34
        shader.inputs['Metallic'].default_value=.36
    if o.name=='CY_Skywalk_edgeLED':
        shader.inputs['Emission Color'].default_value=(1,.51,.12,1)
        shader.inputs['Emission Strength'].default_value=.39
    if o.name=='Terrain':
        # Projected reflections on the web, physical glossy water for Cycles.
        graph=mat.node_tree
        def new(kind,x,y):
            n=graph.nodes.new(kind);n.location=(x,y);return n
        xyz=new('ShaderNodeSeparateXYZ',-950,-540)
        graph.links.new(new('ShaderNodeNewGeometry',-1170,-540).outputs['Position'],xyz.inputs[0])
        level=new('ShaderNodeMath',-765,-540);level.operation='LESS_THAN'
        level.inputs[1].default_value=-1.42
        graph.links.new(xyz.outputs[2],level.inputs[0])
        col=new('ShaderNodeSeparateColor',-950,-870)
        graph.links.new(imgs[0].outputs['Color'],col.inputs[0])
        diff=new('ShaderNodeMath',-765,-830);diff.operation='SUBTRACT'
        graph.links.new(col.outputs[2],diff.inputs[0]);graph.links.new(col.outputs[0],diff.inputs[1])
        blue=new('ShaderNodeMath',-550,-750);blue.operation='GREATER_THAN';blue.inputs[1].default_value=.035
        graph.links.new(diff.outputs[0],blue.inputs[0])
        fac=new('ShaderNodeMath',-340,-540);fac.operation='MULTIPLY'
        graph.links.new(blue.outputs[0],fac.inputs[0]);graph.links.new(level.outputs[0],fac.inputs[1])
        water=new('ShaderNodeBsdfPrincipled',-93,-600)
        water.inputs['Base Color'].default_value=(.024,.114,.099,1)
        water.inputs['Metallic'].default_value=.26
        water.inputs['Roughness'].default_value=.1
        mix=new('ShaderNodeMixShader',379,-120)
        graph.links.new(fac.outputs[0],mix.inputs[0]);graph.links.new(shader.outputs[0],mix.inputs[1])
        graph.links.new(water.outputs[0],mix.inputs[2])
        end=next(n for n in graph.nodes if n.type=='OUTPUT_MATERIAL')
        end.location=(601,0);graph.links.new(mix.outputs[0],end.inputs['Surface'])
for ob in list(scene.objects):
    if ob.type=='EMPTY' and not ob.children:bpy.data.objects.remove(ob,do_unlink=True)
scene['map_credit']='© OpenStreetMap contributors, ODbL 1.0'
scene['model_source']=f'NJIT V{version} · Jiangning · 118.877° E 31.9248° N · elevations and architectural details are estimates'
scene['web_sha256']=data['sha256']
scene['ring_length_m']=data['ringMetres']
scene['camera_help']='时间轴标记可切换视角，1 全校，2 学海湾，3 萃园，4 图书馆，5 设计楼，6 体育中心，7 天印湖，8 教学楼，9 至 13 校门，14 映天路俯视，15 体育公园俯视，16 跑道望主馆，17 西看台，18 坡道，19 看台背面'
scene.timeline_markers.clear()
def camera(label,xyz,look,lens=34,scale=None):
    cam=bpy.data.objects.new(label,bpy.data.cameras.new(label));group('11  相机与日光').objects.link(cam)
    cam.location=xyz
    cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.clip_end=7800;cam.data.clip_start=.26;cam.data.lens=lens
    if scale:
        cam.data.type='ORTHO'
        cam.data.ortho_scale=scale
    frame=len(scene.timeline_markers)+1
    scene.timeline_markers.new(label,frame=frame).camera=cam
    cam.hide_set(True)
    return cam
allcam=camera('01 全校',(-400,-1230,1980),(-53,60,0),scale=2860)
camera('02 学海湾',(-15.5,-6,4.47),(-15.5,162,4.78),27.2)
camera('03 萃园广场',(-16,388,4.55),(-16,506,10.05),26)
camera('04 图书馆',(-304,-160,59),(-181,4,13.5),38)
camera('05 设计楼',(179,-52,5.1),(180,21,8.4),31)
camera('06 体育中心南入口',(223.05,395.61,7.07),(259,437,11.69),26.8)
camera('07 映天路南段双园',(11,-512,207),(11,-409,.2),27)
camera('08 公共教学组团',(-15.5,407,5.46),(-15.5,352,11.58),27)
for k,(x,y,a,d) in enumerate([(271.93,-691.54,.47,50),(-456.92,-393.07,-.63,63),
               (-.36,870.93,2.69,36),(423.25,515.36,2.438,49),(648,-314.25,1.305,48)],1):
    camera('%02d 校门 %d'%(8+k,k),(x+d*math.sin(a),y-d*math.cos(a),7.8),(x,y,3.1),26)
camera('14 映天路正北俯视',(-10,-361,940),(-10,-361,0),scale=926)
camera('15 体育公园正北俯视',(226,542,800),(226,542,0),scale=623)
camera('16 跑道望体育中心',(212,620.3,2.35),(299,490,11.17),27)
x,y,yaw,pitch,d,h=(123,616,-0.902,-0.204,68,15.07)
a=x+math.cos(yaw)*math.cos(pitch)*d
b=y-math.sin(yaw)*math.cos(pitch)*d
z=terrain(x,y)+h
camera('17 西看台座席',(a,b,max(terrain(a,b)+1.7,z+d*math.sin(pitch))),(x,y,z),26)
camera('18 西看台上坡',(102.3,536.9,2.1),(113,581,9.61),26)
camera('19 西看台背面',(20,538,61),(119,600,6),27)
# (east, north, yaw, pitch, radius, target above grade) matches the web view.
local_views=[
    ('南馆小桥',-10,-30,1.05,0.27,73,3.1),
    ('学海苑连廊',-15.5,263.1,0.982,0.033,27.69,7.564),
    ('萃园十二幢',-166,905,0.664,0.201,61,7.25),
    ('北区商街',-18,534,-0.82,-0.101,24,6.92),
    ('萃园二食堂',-189,424,2.653,-0.098,30,6.62),
    ('润园一食堂',372,-33,-2.93,-0.09,44,7.53),
    ('润园二食堂',323,62,2.56,-0.17,31.45,7.46),
    ('润园小吃街',505,-10,-1.04,0.29,66,5.1),
    ('门诊部',333,164,-2.895,-0.096,32,4.73),
    ('商学院',-339,-172,0.31,0.01,56,9.11),
    ('信息楼',-211,-225,0.5,0.05,56,8.92),
    ('文理楼',222,155,-1.72,0.18,68,7),
    ('工程实践区',-570,-120,0.53,0.53,148,6.84),
    ('基础实验中心',-221,195,1.15,0.42,110,6.9),
    ('行政楼',-310,-418,1.22,0.459,131,7.09),
    ('体育中心副馆连廊',333,480,0.68,0.023,48,7.78),
    ('图书馆主入口',-211,-42,2.03,-0.132,54,10.21),
    ('学海湾临水台阶',-15.5,157,1.4,0.21,103,8.2),
    ('北田径场红砖广场',110,699,2.243,.075,31,2.79),
    ('萃园一食堂侧梯',-58,431,1.04,0.169,35,6.02),
    ('图书馆东北楼梯',-153,49,-0.843,0.049,49,10.64),
    ('图书馆西北楼梯',-230,36,-2.4,0.116,70,9.23),
    ('图书馆临湖入口',-129,-24,0.87,-0.108,57,9.16),
    ('体质监测中心',108,637,-1.704,0.038,40,6.09),
    ('南馆桥下',-11,-29,1.15,0.038,38,1.87),
    ('5 号门湖畔路口',540,-244,1.87,1.105,177,2),
    ('润园宿舍支路',521,-239,0.71,0.08,45,2.41),
    ('学海苑 · 连廊俯视',-15.5,253,3.141592653589793,1.29,156,4.8),
    ('西看台 · 正面全景',123,603,0.035,0.226,132,6),
    ('艺术与设计学院 · 西端楼梯',91.25,101,-1.969,-0.174,23.83,5.82),
    ('艺术与设计学院 · 车库坡道',78.35,101,-1.483,0.038,14.86,4.48),
    ('艺术与设计学院 · 文理楼对照',148,127,-2.155,0.389,163,6.8),
    ('5 号门 · 湖畔三栋',557,-348,-1.75,0.205,135,6.5),
    ('5 号门 · 湖畔院落俯视',563,-352,-1.28,1.09,197,6.8),
    ('润园 · 东区双食堂',380,20,3.14,0.434,177,4.47),
    ('润园二食堂 · 转角全景',337,58,2.234,-0.121,47.95,8.21),
    ('学海苑 · 方亭夜景',-15.5,263.1,0.982,0.033,27.69,7.564),
]
for i,(name,x,y,yaw,pitch,d,h) in enumerate(local_views,20):
    z=terrain(x,y)+h
    a=x+math.cos(yaw)*math.cos(pitch)*d
    b=y-math.sin(yaw)*math.cos(pitch)*d
    camz=max(terrain(a,b)+1.7,z+d*math.sin(pitch))
    camera('%02d %s'%(i,name),(a,b,camz),(x,y,z),26 if d<110 or i>=47 else 20)
scene['camera_help']+='，'+ '，'.join('%d %s'%(i,row[0]) for i,row in enumerate(local_views,20))
survey=[
    ('南馆与东西馆 · 两条直廊',(-15.5,338,129),(-15.5,246,6),31),
    ('南馆 · 双塔与入口',(-15.5,249.15,3.53),(-15.5,229.7,12.19),13.85),
    ('学海苑 · 大台阶望钟亭',(-15.5,309.8,4.32),(-15.5,265.3,10.06),27),
    ('钟亭 · 悬钟与天窗',(-15.5,244.1,3.56),(-15.5,263.1,9.23),19.21),
    ('西馆 · A 与 B 之间',(-12.4,288.3,4.42),(-41.27,293.92,10.09),20.3),
    ('东馆 · B 与 C 之间',(-21.3,344.6,4.4),(10.25,333,10.47),20.6),
    ('东馆 · 入口全景',(114.65,312.66,4.38),(70.24,312.6,10.28),24.2),
    ('西馆 · 双层柱廊与坡道',(-126.1,314.57,4.69),(-100.22,311,9.26),17.5),
    ('文理楼 · 玻璃连廊与花窗',(146.7,125.7,4.97),(187.61,124.49,14.89),21.5),
    ('文理楼 · 建筑工程学院入口',(159,129,5.19),(179.21,102.41,13.42),19.5),
    ('艺术与设计学院 · 遮阳与玻璃体',(104.18,132.73,2.46),(102,97.68,9.72),22.3),
    ('艺术与设计学院 · 主阶与车库',(98.21,117.56,1.69),(86.12,99.75,7.14),19.7),
    ('基础实验楼 · 林荫下坡',(-139.42,261.88,5.98),(-182.4,261.2,5.02),27.6),
    ('基础实验楼 · 连廊和坡脚',(-147.42,310.49,5.96),(-184.11,309.67,5.8),24.2),
    ('四号门 · 看球场台阶',(396.51,486.99,2.95),(412.84,457.35,3.24),24.2),
    ('四号门 · 岔路与高台',(373.23,511.42,23.07),(410,460.9,1.98),27.4),
    ('学海苑 · 大台阶侧面',(-31.8,278.7,11.21),(-15.5,268.8,7.18),18.3),
    ('学海苑 · 两端通行检查',(-15.5,249.6,191),(-15.5,249.4,0),42.2),
    ('钟亭北移 · 由东向西看横廊',(4.7,273.0,18.3),(-15.5,265.28,7.65),18.7),
    ('东馆 · 西低东高',(38.4,199,123),(38.4,314.3,8),46.6),
    ('西馆 · 西高东低',(-69.4,199,123),(-69.4,314.3,8),46.6),
    ('体育中心 · 北田径场侧',(276,633,62),(309,484,8),33),
    ('体育中心 · 四号门侧',(373,313,74),(306,488,11.6),39.5),
    ('体育中心 · 副馆外梯',(253,593,27.6),(307,505,7),31.4),
    ('至行苑 · 04、05 号楼屋顶',(-405,-161.2,82.9),(-625,-142,3.1),39.2),
    ('至行苑 · 06 号楼与庭院',(-470.12,-107.19,65.45),(-603,-43.1,9.49),35.1),
    ('至行苑 · 05 号架空与交通梯',(-500.7,-150.62,33.18),(-585.13,-143,5.36),38.4),
    ('文理楼 · 从北向南看湖面',(288.1,303.2,59),(220.41,136.15,14.75),40),
    ('文理楼 · 从东向西看内院',(407.1,105.01,54.79),(217.55,110.36,10.27),34.2),
    ('学海苑 · 两馆庭院镜像俯看',(-15.5,311.93,273),(-15.5,312,0),40),
    ('东馆 · 二层步道与四层廊',(65,294.11,31.67),(24,294.4,11.57),24.2),
    ('至行苑 · 06 号楼玻璃幕墙',(-544.71,-99.97,15.67),(-594.91,-51.43,11.7),23),
    ('文理楼 · 东翼与窗格',(313.6,209,39.71),(253.97,148.42,11.98),39),
    ('体育中心 · 金属屋面与采光带',(192,350,155),(300,478,13),31.2),
    ('体育中心 · 正面与东侧平台',(229.47,391.63,3.53),(265.34,433.86,10.8),21.2),
    ('体育中心 · 东侧台阶转角',(285.05,381.03,29.5),(275.86,420.62,7.1),27),
    ('学海苑 · 北入口红墙',(-15.52,398.25,3.56),(-15.5,345,11.39),22.3),
    ('学海苑 · 教学楼端塔',(-10.32,380.1,3.78),(9.7,352.54,11.87),25.35),
    ('东馆 · 二层连廊',(-8.62,310.12,18.34),(9.78,294.35,7.56),20.7),
    ('钟亭 · 底层架空',(-8.84,249.77,3.92),(-15.5,263.1,6.03),18.9),
    ('工程训练中心 · 一层通廊',(-131.83,244,30.32),(-184,260.5,7.12),19.4),
    ('萃园一食堂 · 南立面外梯',(-41.81,396.7,13.5),(-78.15,423.5,9.55),22.8),
    ('能源与动力工程学院 · 侧门',(-540.24,76.7,2.91),(-553.35,89.61,4.18),20.4),
    ('萃园四幢 · 内院',(-155.73,579.61,16.13),(-182.01,579.5,10.35),23.8),
    ('润园三幢 · 内院',(531,-176.66,13.6),(563.8,-177,7.34),24.2),
    ('南馆 · 一楼望二层中央连廊',(-17.12,173.51,8.31),(-15.5,187.68,7.37),22.4),
    ('南馆 · 西侧敞廊',(-32.7,192.49,3.26),(-46.34,197.55,3.71),19.79),
    ('南馆 · 临湖门廊',(-22.3,129.9,3.25),(-15.5,169.53,9.57),26.7),
    ('南馆 · 中庭三廊',(8.57,193.85,54.4),(-15.5,196.37,4.15),20.04),
    ('工程训练中心 · 后排四层楼房',(-211,260.4,10.34),(-244.35,260.5,11.01),28.6),
    ('南馆 · 二楼向南下楼',(-15.98,188.54,9.02),(-15.5,182.32,5.55),17.85),
    ('南馆 · 二层连廊侧面',(1.7,190.5,7.71),(-15.5,194.22,6.29),15.75),
    ('南馆 · 二楼走廊与入口',(-14.91,190.04,8.95),(-15.5,209.96,8.98),22.57),
    ('学海苑 · 东西馆长廊门对位',(-15.5,233.81,31.89),(-15.5,266.03,11.6),19.6),
    ('钟亭 · 楼梯平台围栏',(4.1,271.96,16.3),(-14.57,265.13,9.46),22.73),
    ('工程训练中心 · 四层楼与前廊',(-48.17,260.7,86.26),(-217.3,260.5,10.74),29.76),
    ('学海苑 · 三馆连廊俯视',(-15.5,234.3,138.6),(-15.5,269.17,6.64),22.88),
]
if updated:
    survey.append(('至诚苑经管楼 · 后排楼体与中庭',(-296,-263,112),(-368,-170,8),25.8))
for i,(name,p,q,lens) in enumerate(survey,57):
    camera('%02d %s'%(i,name),p,q,lens)
    scene['camera_help']+='，%d %s'%(i,name)
scene.camera=allcam;scene.frame_start=1;scene.frame_end=len(scene.timeline_markers);scene.frame_set(1)
sun=bpy.data.objects.new('东南日光',bpy.data.lights.new('日光','SUN'))
group('11  相机与日光').objects.link(sun)
sun.location=(415,-350,715)
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
sun.data.energy=2.65;sun.data.angle=.07;sun.data.color=(1,.945,.858)
sun.hide_set(True)
scene.world=bpy.data.worlds.new('天印湖晴空')
scene.world.use_nodes=True
bg=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs['Color'].default_value=(.54,.716,.91,1);bg.inputs['Strength'].default_value=.73
# The two views of the pavilion share a lens. Frame 56 alone is
# lit at dusk. All other cameras keep the same daylight and white balance.
def day_night(prop,key,day,night):
    for frame,value in ((55,day),(56,night),(57,day)):
        setattr(prop,key,value)
        prop.keyframe_insert(data_path=key,frame=frame)
day_night(sun.data,'energy',2.65,.088)
day_night(bg.inputs['Color'],'default_value',(.54,.716,.91,1),(.115,.164,.31,1))
day_night(bg.inputs['Strength'],'default_value',.73,.47)
# Only the camera sees the graduated horizon. Keep the original daylight for reflections.
world=scene.world.node_tree
def sky_node(kind,x,y):
    n=world.nodes.new('ShaderNode'+kind)
    n.location=(x,y)
    return n
tc=sky_node('TexCoord',-1160,-190)
split=sky_node('SeparateXYZ',-941,-175)
remap=sky_node('MapRange',-735,-174)
remap.inputs[1].default_value=-.39
remap.inputs[2].default_value=.46
ramp=sky_node('ValToRGB',-487,-165)
ramp.color_ramp.interpolation='EASE'
a,b=ramp.color_ramp.elements
a.color=(.42,.54,.595,1)
b.color=(.198,.457,.876,1)
ramp.color_ramp.elements.new(.41).color=(1.22,1.37,1.5,1)
horizon=sky_node('Background',-148,-185)
day_night(horizon.inputs['Strength'],'default_value',1.03,.076)
light_ray=sky_node('LightPath',-198,380)
mix=sky_node('MixShader',114,72)
out=next(n for n in world.nodes if n.type=='OUTPUT_WORLD')
out.location=(381,78)
world.links.new(tc.outputs['Generated'],split.inputs[0])
world.links.new(split.outputs['Z'],remap.inputs[0])
world.links.new(remap.outputs[0],ramp.inputs[0])
world.links.new(ramp.outputs[0],horizon.inputs[0])
world.links.new(light_ray.outputs['Is Camera Ray'],mix.inputs[0])
world.links.new(bg.outputs[0],mix.inputs[1])
world.links.new(horizon.outputs[0],mix.inputs[2])
world.links.new(mix.outputs[0],out.inputs[0])
led=bpy.data.objects['CY_Skywalk_edgeLED'].active_material.node_tree
socket=next(n for n in led.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']
day_night(socket,'default_value',.06,8.8)
for i,(dx,dy,z,power,rgb) in enumerate([
        (0,0,12.3,560,(1,.53,.21)),(0,0,4.3,604,(1,.86,.65)),
        (6.7,-6.6,9.1,315,(1,.48,.14)),(-6.7,-6.6,9.1,315,(1,.48,.14)),
        (6.7,6.6,9.1,315,(1,.48,.14)),(-6.7,6.6,9.1,315,(1,.48,.14))]):
    light=bpy.data.lights.new('连廊灯光 %02d'%i,'POINT')
    ob=bpy.data.objects.new(light.name,light)
    group('11  相机与日光').objects.link(ob)
    ob.location=(-15.5+dx,263.1+dy,z)
    light.color=rgb
    light.shadow_soft_size=1.6
    day_night(light,'energy',0,power)
    ob.hide_set(True)
# Soft ceiling lighting over the otherwise deeply shadowed stair and gallery.
for i,(y,z,size,energy) in enumerate([(182.65,14.31,6.6,690),(189.64,10.78,3.13,137),
                                       (197.5,10.78,3.13,108),(205.36,10.78,3.13,97)]):
    lamp=bpy.data.lights.new('南馆廊灯 %02d'%i,'AREA')
    ob=bpy.data.objects.new(lamp.name,lamp)
    group('11  相机与日光').objects.link(ob)
    ob.location=(-15.5,y,z)
    lamp.energy=energy
    lamp.color=(1,.94,.84)
    lamp.size=size
    ob.hide_set(True)
initial=114 if updated else 102
scene.frame_set(initial)
scene.camera=next(m.camera for m in scene.timeline_markers if m.frame==initial)
assert scene.camera.name.startswith(f'{initial} ')
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1920;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
bpy.ops.object.select_all(action='DESELECT')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        s=area.spaces.active
        s.clip_end=12000;s.clip_start=.23;s.shading.type='SOLID';s.shading.color_type='TEXTURE'
        s.shading.show_cavity=True;s.shading.cavity_type='WORLD';s.shading.show_specular_highlight=False
        s.overlay.show_overlays=False
        s.use_local_camera=False
        s.camera=scene.camera
        v=s.region_3d
        v.view_location=Vector((-368,-170,8) if updated else (-15.5,187.68,7.37))
        v.view_distance=(scene.camera.location-v.view_location).length
        v.view_rotation=scene.camera.rotation_euler.to_quaternion()
        v.view_perspective='CAMERA'
        v.view_camera_zoom=14
        v.view_camera_offset=(0,0)
guide=bpy.data.texts.get('00  校园模型验收指引') or bpy.data.texts.new('00  校园模型验收指引')
guide.clear()
guide.write(f'南京工程学院江宁校区   /   V{version}\n\n')
guide.write('在时间轴的当前帧输入编号即可切换视角。小键盘 0 进入或退出相机视图。\n')
guide.write('默认打开第 114 帧，查看经管楼后排与中庭。' if updated else '默认打开第 102 帧。')
guide.write('南馆中央廊道在二层，向南下到一楼。第 107 帧俯看楼梯，第 108 帧看侧面，第 109 帧看二层入口。第 110、113 帧看长廊对位，第 111 帧看钟亭围栏，第 106、112 帧看工程训练中心后排四层楼房。第 57、74 帧南向朝上，第 76、77、86 帧北向朝上。第 21 和 56 帧为同机位日夜景，F12 可查看灯光。\n\n')
for m in sorted(scene.timeline_markers,key=lambda m:m.frame):
    guide.write(m.name+'\n')
guide.write('\n位置、高程和细部根据实拍及地图估算。© OpenStreetMap contributors · ODbL 1.0\n')
bpy.ops.file.pack_all()
assert all(img.packed_file for img in bpy.data.images if img.source=='FILE' and img.users>0)
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
data.update(blender=bpy.app.version_string,mesh_count=len(objects),views=len(scene.timeline_markers))
if not updated:manifest.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
print(f'NJIT{version} audited',len(objects),len(groups),len(scene.timeline_markers),output.stat().st_size)
