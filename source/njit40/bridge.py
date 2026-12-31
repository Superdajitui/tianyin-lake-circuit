"""Full-depth abutments and deck members under the single Campus_Roads sheet."""
import bpy,bmesh,math,numpy as np
from datum import level,cy
from structure import Shape
from roads import new_group
def build():
    group=new_group('Campus_Bridges')
    shell=Shape();rail=Shape();stone=Shape();concrete=Shape();light=Shape();gasket=Shape()
    def pos(x,d,z):
        return (x,cy(x)+d,float(level(x))+z)
    # Closed shell with CCW end rings in the local y-z plane. Top is
    # deliberately below the road datum, with its sides coming up to meet the verge.
    rings=[]
    for x in range(-48,29):
        ring=[pos(x,y,z) for y,z in [(-8.30,0),(-8.30,-.26),(-8.12,-.41),(-6.54,-.56),(-6.38,-.817),(6.38,-.817),(6.54,-.56),(8.12,-.41),(8.30,-.26),(8.30,0)]]
        if rings:shell.join(rings[-1],ring,0,range(len(ring)))
        rings.append(ring)
    shell.surface(rings[0][::-1],0);shell.surface(rings[-1],0)
    for x in (-47.32,27.32):
        base=float(level(x))
        concrete.cuboid(x,cy(x),-2.48,1.25,15.92,base+2.48-.403,0)
    for x in (-41,-23,3,21):
        base=float(level(x))
        concrete.cuboid(x,cy(x),base-1.41,1.55,15.52,.51,0)
        for d in (-6.,0.,6.):
            y=cy(x)+d
            concrete.tube((x,y,-3.04),(x,y,base-1.39),.598,0,16)
            concrete.tube((x,y,base-1.69),(x,y,base-1.405),.727,0,16)
            gasket.cuboid(x,y,base-.906,.89,.73,.141,0)
    for sign in (-1,1):
        d=sign*7.97
        for h,r in [(.28,.029),(.499,.029),(.73,.029),(1.012,.03),(1.322,.052)]:
            prev=None
            for x in [-47.72,*range(-47,28),27.72]:
                ring=[pos(x,d+r*math.cos(i*math.pi/4),h+r*math.sin(i*math.pi/4)) for i in range(8)]
                if prev:rail.join(prev,ring,0,range(8))
                else:rail.surface(ring[::-1],0)
                prev=ring
            rail.surface(prev,0)
        for x in range(-46,27,2):
            rail.cuboid(*pos(x,d,.153),.112,.121,1.19,0)
            rail.cuboid(*pos(x,d,.158),.235,.224,.074,0)
            for j in range(1,6 if x<26 else 5):
                a=x+j/3.
                rail.tube(pos(a,d,.278),pos(a,d,1.318),.016,0,5)
        for j in range(1,5):
            a=-46-j/3.
            rail.tube(pos(a,d,.278),pos(a,d,1.318),.016,0,5)
        for x in (-47.72,27.72):
            stone.cuboid(*pos(x,d,.149),.49,.529,1.255,0)
            stone.cuboid(*pos(x,d,1.392),.546,.582,.093,0)
        for x in (-42,-20,0,20):
            light.tube(pos(x,sign*7.48,.158),pos(x,sign*7.48,5.93),.081,0,10)
            light.tube(pos(x,sign*7.48,5.91),pos(x,sign*5.66,6.42),.049,0,8)
            light.cuboid(*pos(x,sign*5.62,6.38),.32,.91,.104,0)
            gasket.cuboid(*pos(x,sign*5.62,6.33),.27,.67,.052,0)
    # A visible bed for the bridge shafts, below the water and above all shaft bases.
    bed=Shape();bed.cuboid(-10,-32,-2.97,83,35,.48,0)
    for key,obj,color,rough,bevel in [
        ('slate',shell,'868683',.83,0),('concrete',concrete,'b1aca2',.84,.009),
        ('stone',stone,'b0a997',.8,.018),('railwhite',rail,'4f5658',.47,0),('clad',light,'4a5053',.46,0),
        ('bearing',gasket,'3f4140',.74,0),('bed',bed,'645d4f',.93,0)]:
        name='CY_Bridge_'+key
        mat=bpy.data.materials.new(name);mat.use_nodes=True
        mat.diffuse_color=[(int(color[i:i+2],16)/255.)**2.2 for i in (0,2,4)]+[1]
        m=obj.mesh(name,[mat],bevel)
        b=bmesh.new();b.from_mesh(m)
        bmesh.ops.remove_doubles(b,verts=list(b.verts),dist=.00005)
        bmesh.ops.recalc_face_normals(b,faces=list(b.faces))
        b.normal_update();b.to_mesh(m);b.free();m.update()
        if key=='slate':assert all(p.normal.z<0 for p in m.polygons if p.center.z<level(p.center.x)-.78 and abs(p.normal.z)>.65)
        o=bpy.data.objects.new(name,m);group.objects.link(o)
    print('bridge solids',len(group.objects))

