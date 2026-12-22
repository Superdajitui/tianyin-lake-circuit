"""Geometry in metres, east/north/up. Export indexed Y-up meshes grouped by finish."""
import io, math, struct, json
from collections import defaultdict
import numpy as np
from PIL import Image, ImageDraw
from shapely import Polygon, MultiPolygon, constrained_delaunay_triangles, orient_polygons

buffers = defaultdict(lambda: ([], [], []))
images = {}
meshes = []
palette = dict(limestone='d9d1bb', porcelain='e7e6db', concrete='b5b5a9', step='b4aea0',
               steel='58656d', basalt='41494c', zinc='96a4aa', roof='50565b', brick='a05139',
               terracotta='c66444', timber='996445', blue='5b89ae', darkblue='466d8e',
               amber='e29d3c', pine='335945', leaf='4a744c', willow='76954c', fern='64864f',
               lime='8b9e59', cherry='d99a97', red='a54233', trackblue='376394',
               glass='476872', skylight='6b909f', trunk='584634', dark='2d373d', gold='c89352')


def parts(g):
    if g.is_empty:
        return
    if g.geom_type == 'Polygon':
        if g.area > .015:
            yield g
    elif hasattr(g, 'geoms'):
        for child in g.geoms:
            yield from parts(child)


def face(mat, pts, uv=None):
    vs, ts, fs = buffers[mat]
    i = len(vs)
    vs.extend(pts)
    if uv is not None:
        ts.extend(uv)
    fs.append((i, i+1, i+2))
    if len(pts) == 4:
        fs.append((i, i+2, i+3))


def cap(g, z, mat, flip=False):
    for poly in parts(g):
        for t in constrained_delaunay_triangles(poly).geoms:
            p = [(x, y, z) for x, y in list(t.exterior.coords)[:3]]
            face(mat, p[::-1] if flip == t.exterior.is_ccw else p)


def edges(g):
    for poly in parts(orient_polygons(g)):
        for ring in [poly.exterior, *poly.interiors]:
            p = list(ring.coords)
            for (x,y),(u,v) in zip(p, p[1:]):
                d = math.hypot(u-x, v-y)
                if d > .015:
                    yield x, y, (u-x)/d, (v-y)/d, d


def wall(g, z, h, mat, floors=1, bay=4.1):
    for x,y,a,b,L in edges(g):
        material = mat
        uv = None
        if mat in images:
            if L < 2.35:
                material = 'concrete'
            else:
                n = max(1, round(L/bay))
                uv = [(0,floors),(n,floors),(n,0),(0,0)]
        face(material, [(x,y,z),(x+a*L,y+b*L,z),(x+a*L,y+b*L,h),(x,y,h)], uv)


def block(g, z, h, mat, roof=None, bottom=False):
    wall(g, z, h, mat)
    cap(g, h, roof or mat)
    if bottom:
        cap(g, z, mat, True)


def bar(x,y,z, length,width,height,mat, a=1.,b=0., bottom=True):
    """Oriented beam. (a,b) is a unit vector along its long axis."""
    u,v = length/2,width/2
    ring = [(x+a*i-b*j,y+b*i+a*j) for i,j in [(-u,-v),(u,-v),(u,v),(-u,v)]]
    base = [(*p,z) for p in ring]
    high = [(*p,z+height) for p in ring]
    face(mat, high)
    if bottom:
        face(mat, base[::-1])
    for i in range(4):
        face(mat, [base[i-1],base[i],high[i],high[i-1]])


def save_image(name, image, jpeg=False):
    data = io.BytesIO()
    if jpeg:
        image.save(data, 'JPEG', quality=93, subsampling=0, optimize=True)
    else:
        image.save(data, 'PNG')
    images[name] = ('image/jpeg' if jpeg else 'image/png', data.getvalue())


def facades():
    # The reveal, glazing and mullions occupy a single UV cell per structural bay.
    # Window highlights reduce to the average wall colour at long range via mipmaps.
    for name,base,frame,glass,window in [
        ('Faculty','d6d4c8','68787a','365465',(25,45,231,205)),
        ('Seminar','d9d9d0','8d9a9a','345965',(12,35,244,217)),
        ('Residence','e1d8c3','c9c5ae','446374',(42,48,211,188)),
        ('Workshop','b8b1a6','6b746f','4b636e',(13,76,243,183)),
        ('Stacks','ad9480','877e72','344958',(9,47,247,202)),
        ('Atrium','506571','9bacae','304c57',(2,3,254,253)),
        ('Cafe','c99b7c','76695d','44636b',(24,36,232,215)),
        ('Louvers','666e73','70848d','303e47',(6,6,250,250))]:
        pic=Image.new('RGB',(256,256),'#'+base)
        d=ImageDraw.Draw(pic)
        x,y,r,s=window
        d.rectangle([0,0,255,7],fill='#989389')
        d.rectangle([x-2,y-2,r+2,s+3],fill='#2b3437')
        d.rectangle([x+3,y+5,r-3,s-3],fill='#'+glass)
        d.rectangle([x+5,y+8,r-5,y+28],fill='#577480')
        d.polygon([(x+7,y+35),(r-6,y+35),(r-6,y+62),(x+7,y+102)],fill='#4b6975')
        if name in ('Residence','Cafe','Faculty'):
            d.rectangle([x+6,y+6,x+(r-x)//3-6,s-5],fill='#8a9690')
        for k in range(1,4):
            u=x+k*(r-x)//4
            d.rectangle([u-2,y,u+1,s],fill='#'+frame)
        d.rectangle([x,y+29,r,y+33],fill='#'+frame)
        d.rectangle([x,s,r,s+4],fill='#dad6c9')
        if name=='Louvers':
            for k in range(0,255,16):
                d.rectangle([0,k,255,k+6],fill='#869093')
        if name=='Residence':
            d.rectangle([190,179,247,220],fill='#83847d')
            d.rectangle([186,174,243,214],fill='#d7d4c4')
            d.ellipse([192,178,225,211],fill='#596363',outline='#aaa69e',width=2)
            for j in range(180,210,6):
                d.line([193,j,223,j],fill='#a4a79d',width=2)
        save_image(name,pic)


def export(path, generator='NJIT campus 24'):
    binary = bytearray()
    doc = dict(asset=dict(version='2.0', generator=generator), scene=0,
               scenes=[dict(nodes=[])],nodes=[],meshes=[],bufferViews=[],accessors=[],
               materials=[],images=[],textures=[],samplers=[dict(wrapS=10497,wrapT=10497,
               magFilter=9729,minFilter=9987)])
    def add(key,obj):
        doc[key].append(obj)
        return len(doc[key])-1
    def view(b):
        off=len(binary)
        binary.extend(b)
        binary.extend(bytes(-len(binary)%4))
        return add('bufferViews',dict(buffer=0,byteOffset=off,byteLength=len(b)))
    def acc(arr,kind):
        dtype=arr.dtype
        a=dict(bufferView=view(arr.tobytes()),type=kind,count=len(arr),
               componentType={'f':5126,'H':5123,'I':5125}[dtype.char])
        if kind=='VEC3':
            a.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
        return add('accessors',a)
    def yup(a):
        v=a[:,[0,2,1]].copy()
        v[:,2]*=-1
        return v
    for mat,(vs,uv,fs) in buffers.items():
        p=np.array(vs,dtype='f').round(3)
        ix=np.array(fs,dtype=np.uint32)
        tc=np.array(uv,dtype='f') if uv else None
        meshes.append((mat,p,tc,ix,None))
    shared_textures={}
    total=0
    for mat,p,uv,ix,normals in meshes:
        if not len(ix):
            continue
        assert np.isfinite(p).all() and ix.max()<len(p)
        assert (uv is None and mat not in images) or len(uv)==len(p)
        if mat!='Terrain':
            # Suppress sub-mm slivers and any coincident triangles in a batch.
            v,ids=np.unique(p,axis=0,return_inverse=True)
            ids=ids.reshape(-1)
            triangles=ids[ix]
            _,keep=np.unique(np.sort(triangles,axis=1),axis=0,return_index=True)
            ix=ix[np.sort(keep)]
            a,b,c=p[ix].transpose(1,0,2)
            ix=ix[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-5]
        attrs=dict(POSITION=acc(yup(p),'VEC3'))
        if normals is not None:
            attrs['NORMAL']=acc(yup(normals),'VEC3')
        if uv is not None:
            attrs['TEXCOORD_0']=acc(uv,'VEC2')
        idx=acc(ix.ravel().astype('H' if len(p)<65536 else 'I'),'SCALAR')
        pbr=dict(metallicFactor=0,roughnessFactor=.85)
        if mat in images:
            mime,b=images[mat]
            if b not in shared_textures:
                im=add('images',dict(bufferView=view(b),mimeType=mime,name=mat))
                shared_textures[b]=add('textures',dict(source=im,sampler=0))
            pbr['baseColorTexture']=dict(index=shared_textures[b])
        else:
            pbr['baseColorFactor']=[round((c/255)**2.2,5) for c in bytes.fromhex(palette[mat])]+[1]
        m=add('materials',dict(name=mat,doubleSided=True,pbrMetallicRoughness=pbr))
        mesh=add('meshes',dict(name=mat,primitives=[dict(attributes=attrs,indices=idx,material=m)]))
        doc['scenes'][0]['nodes'].append(add('nodes',dict(name=mat,mesh=mesh)))
        total+=len(ix)
    doc['buffers']=[dict(byteLength=len(binary))]
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(path,'wb') as out:
        out.write(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(binary)+28,len(js),b'JSON'))
        out.write(js)
        out.write(struct.pack('<I4s',len(binary),b'BIN\0'))
        out.write(binary)
    return total
