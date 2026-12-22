"""Make pavement and asphalt independently selectable, without drawing a second ground plane."""
from io import BytesIO
from PIL import Image,ImageDraw,ImageChops
import numpy as np
import shapely as sh
import world as w,mesh,perimeter as rim
def plaza():
    # Re-use shadows at the edge of the patch. All imprinted lines follow the plan in metres.
    pic=Image.open(BytesIO(mesh.images['Terrain'][1]))
    left,top=-134,1100-104*w.step
    right,bottom=106,1100-138*w.step
    scale=11
    detail=pic.crop((round((left-w.WEST)*2),round((w.NORTH-top)*2),round((right-w.WEST)*2),round((w.NORTH-bottom)*2)))
    detail=detail.resize((round((right-left)*scale),round((top-bottom)*scale)),Image.Resampling.BICUBIC)
    d=ImageDraw.Draw(detail)
    m=Image.new('L',detail.size,255)
    md=ImageDraw.Draw(m)
    def pt(x,y):return round((x-left)*scale),round((top-y)*scale)
    def grid(l,b,r,t):
        for x in np.arange(l,r,.999):
            md.line([pt(x,b),pt(x,t)],fill=223)
        for y in np.arange(b,t,1.497):
            md.line([pt(l,y),pt(r,y)],fill=223)
    grid(-54,408,5.4,506)
    grid(-26,397,-6,408)
    grid(5.5,493,53,506)
    grid(31,405,71,435)
    for x in [-28.84,-3.9]:
        for y in np.arange(408,505,.54):
            md.line([pt(x,y),pt(x+.245,y)],fill=79,width=2)
    for x in (-22.5,-8.7):
        for k in range(-4,5):
            d.line([pt(x-1.8,393.45+k*.86),pt(x+1.8,393.45+k*.86)],fill='#f5f1e4',width=5)
    mesh.save_image('CY_Square_Paving',ImageChops.multiply(detail,m.convert('RGB')),True)
    name,p,uv,ix,n=mesh.meshes[0]
    center=p[ix,:2].mean(axis=1)
    mask=(center[:,0]>=left)&(center[:,0]<right)&(center[:,1]>bottom)&(center[:,1]<=top)
    ids,inv=np.unique(ix[mask],return_inverse=True)
    tc=np.stack(((p[ids,0]-left)/(right-left),(top-p[ids,1])/(top-bottom)),axis=1)
    mesh.meshes[0]=name,p,uv,ix[~mask],n
    mesh.meshes.append(('CY_Square_Paving',p[ids],tc.astype('f'),inv.reshape(-1,3),n[ids]))

def roads():
    # Intersect the triangular height field with the actual outer road boundary.
    # Retained and detached faces share the same endpoints and texture coordinates.
    name,p,uv,ix,n=mesh.meshes[0]
    shape=rim.asphalt
    centers=p[ix,:2].mean(axis=1)
    near=sh.contains_xy(shape.buffer(6),centers[:,0],centers[:,1])
    cells=sh.polygons(p[ix[near],:2].astype(float))
    ash=sh.intersection(cells,shape)
    earth=sh.difference(cells,shape)
    mesh.meshes[0]=(name,p,uv,ix[~near],n)
    for key,shapes in [('CY_Boundary_Road',ash),('CY_Boundary_Verge',earth)]:
        polys=sh.get_parts(shapes)
        polys=polys[sh.area(polys)>.000001]
        tris=sh.get_parts(sh.constrained_delaunay_triangles(polys))
        v=sh.get_coordinates(tris).reshape(-1,4,2)[:,:3]
        coord,j=np.unique(v.reshape(-1,2),axis=0,return_inverse=True)
        x,y=coord.T
        z=[w.ground(a,b) for a,b in coord]
        pos=np.column_stack([x,y,z]).astype('f')
        tc=np.column_stack([(x-w.WEST)/w.SPAN,(w.NORTH-y)/w.SPAN]).astype('f')
        tri=j.reshape(-1,3)
        flip=~sh.is_ccw(sh.get_exterior_ring(tris))
        tri[flip]=tri[flip,::-1]
        mesh.meshes.append((key,pos,tc,tri,np.tile(np.float32([0,0,1]),(len(coord),1))))
        mesh.images[key]=mesh.images['Terrain']

