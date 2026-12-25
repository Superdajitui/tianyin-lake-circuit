"""Re-UV the original ground triangles in the survey areas. No offset road meshes."""
from io import BytesIO
from PIL import Image,ImageDraw,ImageChops
import numpy as np
from shapely import box,union_all
import mesh,world as w

def finish():
    image=Image.open(BytesIO(mesh.images['Terrain'][1])).convert('RGB')
    lanes=union_all([p for width,p in w.paths.items() if width>=5])
    # Bounds are snapped to complete cells. Each face is in exactly one batch.
    for key,(a,b,c,d),scale,courts in [
        ('Avenue',(-125,229,97,359),10,
            [(-90,229,60,268,1.2),(-30,266,-1,361,1.3),
             (-52,277,-28,348,1.22),(-3,277,20,348,1.22),(-125,282,-104,344,1.1),(75,282,96,344,1.1)]),
        ('Arts',(58,94,202,159),14,[(70,102,106,118,1.35),(157,96,190,153,.56)]),
        ('Engineering',(-646,-197,-512,2),8,
            [(-595,-101,-551,-15,1.35),(-641,-99,-611,-58,1.48),
             (-573,-182,-551,-113,1.32),(-637,-146,-575,-134,1.46)]),
        ('LabRoad',(-224,201,-123,343),11,[]),
        ('Gym',(192,367,300,475),13,[]),
        ('Fork',(373,430,463,493),15,[(413,454,426,468,.82)])]:
        mat='CY_Paving30_'+key
        left,right=[w.WEST+round((x-w.WEST)/w.step)*w.step for x in (a,c)]
        bottom,top=[w.NORTH-round((w.NORTH-y)/w.step)*w.step for y in (b,d)]
        width,height=round((right-left)*scale),round((top-bottom)*scale)
        def pt(x,y):return (round((x-left)*scale),round((top-y)*scale))
        def pts(g):return [pt(x,y) for x,y in g.coords]
        area=box(left,bottom,right,top)
        extent=((left-w.WEST)*2,(w.NORTH-top)*2,(right-w.WEST)*2,(w.NORTH-bottom)*2)
        base=image.transform((width,height),Image.Transform.EXTENT,extent,Image.Resampling.BICUBIC)
        result=base.copy()
        # Different pavement modules on the academic axis and Wenli court.
        joints=Image.new('L',base.size,255)
        pen=ImageDraw.Draw(joints)
        for x0,y0,x1,y1,span in courts:
            for i,y in enumerate(np.arange(y0,y1,span*.79)):
                pen.line([pt(x0,y),pt(x1,y)],fill=224)
                for x in np.arange(x0+span*(i%2)*.5,x1,span):
                    pen.line([pt(x,y),pt(x,min(y+span*.79,y1))],fill=226)
            if x1-x0>21:
                for x in (x0+.28,x1-.28):
                    pen.line([pt(x,y0),pt(x,y1)],fill=186,width=2)
        result=ImageChops.multiply(result,joints.convert('RGB'))
        if key=='Gym':
            # Stone bands follow the gym axes. Preserve the terrain and road profile.
            from sports32 import xy
            def floor(u,v):
                return pt(*xy(u,v))
            paving=result.copy()
            stone=ImageDraw.Draw(paving)
            for i in range(16):
                for j in range(11):
                    u,v=-27.9+4*i,44.4+4*j
                    tone=['#adaeaa','#b3b4b1','#a9aaa5','#b8b8b3'][(i+3*j+i*j)%4]
                    stone.polygon([floor(u,v),floor(u+4,v),floor(u+4,v+4),floor(u,v+4)],tone)
                    for k in range(4):
                        col='#707473' if k==0 else '#959691'
                        stone.line([floor(u+k,v),floor(u+k,v+4)],col,5 if k==0 else 1)
                        stone.line([floor(u,v+k),floor(u+4,v+k)],col,5 if k==0 else 1)
            result=Image.blend(result,paving,.88)
        # Sharpen the asphalt against its original shadowed shoulders.
        # Leave the pedestrian gait, speed strips and low-contrast kerbs intact.
        mask=Image.new('L',base.size,0)
        pen=ImageDraw.Draw(mask)
        local=lanes.intersection(area.buffer(1))
        for offset,tone in [(1.01,95),(.27,170),(0,255)]:
            for poly in mesh.parts(local.buffer(offset)):
                pen.polygon(pts(poly.exterior),tone)
                for ring in poly.interiors:pen.polygon(pts(ring),0)
        grey=base.convert('L')
        tex=Image.merge('RGB',tuple(grey.point(lambda x:round(min(255,offset+.411*x))) for offset in (40,47,50)))
        painted=Image.composite(tex,result,mask)
        edge=ImageDraw.Draw(painted)
        for poly in mesh.parts(local):
            for ring in (poly.exterior,*poly.interiors):
                edge.line(pts(ring),'#aca99b',max(1,round(scale*.134)),joint='curve')
        if key=='Avenue':
            for x in (-18.32,-17.27,-16.22,-15.17,-14.12,-13.07):
                edge.line([pt(x,243.94),pt(x,248.55)],'#d3d2c7',5)
            for x in (-24.24,-6.76):
                edge.line([pt(x,282.62),pt(x,357.6)],'#998877',3)
        elif key=='LabRoad':
            for y in (261.69,309.73):
                for s in (-1,1):
                    edge.line([pt(-152,y+s*.23),pt(-155.7,y+s*.23)],'#c1a36d',1)
        # Fade the enhanced texture into the original bake at cell boundaries.
        alpha=Image.new('L',base.size,0)
        draw=ImageDraw.Draw(alpha)
        for i in range(4*scale):
            draw.rectangle([i,i,width-1-i,height-1-i],round(255*i/(4*scale-1)))
        mesh.save_image(mat,Image.composite(painted,base,alpha),True)
        name,p,uv,ix,n=mesh.meshes[0]
        center=p[ix,:2].mean(axis=1)
        keep=(center[:,0]>left)&(center[:,0]<right)&(center[:,1]>bottom)&(center[:,1]<top)
        ids,inv=np.unique(ix[keep],return_inverse=True)
        tc=np.column_stack(((p[ids,0]-left)/(right-left),(top-p[ids,1])/(top-bottom)))
        mesh.meshes[0]=name,p,uv,ix[~keep],n
        mesh.meshes.append((mat,p[ids],tc.astype('f'),inv.reshape(-1,3),n[ids]))
