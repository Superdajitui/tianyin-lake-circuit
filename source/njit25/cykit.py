"""Blender primitives and UV finishes for the three buildings north of Xuehai Road.
Local u runs along a facade, v points out of the wall. Heights are in metres.
"""
import math
from collections import defaultdict
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
import bpy
import bmesh
from PIL import Image, ImageDraw, ImageFont
from mathutils import Vector
import mesh
from mesh import bar, face, save_image

mesh.palette.update(chalk='efece3', bone='d6d3c9', clay='ce8367', dusk='394958',
                    shade='6d7477', trim='b2b9b5', rust='aa633c', sienna='814536',
                    redtype='b01d2f', brass='ffde9a', charcoal='292e33', asphalt='4c545b',
                    snow='f8f4ed', navy='203b73', aqua='58b8d5', cream='f6e2c1',
                    honey='dd792f', grille='7b858a', teal='7dacba', enamel='5c899d',
                    hedge='557133', sprouts='869640', tire='24262a', paint='a7afb4',
                    ash='596572', wine='893d37', jade='2c724e', cobalt='224d82')
FONT=next(p for p in [Path('C:/Windows/Fonts/msyhbd.ttc'),
     Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),
     Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')] if p.exists())
atlas=Image.new('RGB',(2048,2048),'#e3dfd5')
tiles={}
pen=[8,8,0]
@contextmanager
def section(name):
    # Give each building its own editable surfaces while still batching by material.
    prev=mesh.buffers
    mesh.buffers=defaultdict(lambda:([],[],[]))
    try:
        yield
        for mat,buf in mesh.buffers.items():
            key='CY_'+name+'_'+mat
            assert key not in prev
            prev[key]=buf
            if mat in mesh.palette:mesh.palette[key]=mesh.palette[mat]
            else:mesh.images[key]=mesh.images[mat]
    finally:
        mesh.buffers=prev

def tile(key,pic):
    w,h=pic.size
    if pen[0]+w+8>atlas.width:
        pen[0]=8;pen[1]+=pen[2]+16;pen[2]=0
    x,y=pen[:2]
    assert y+h+8<=atlas.height,(key,y,h)
    atlas.paste(pic,(x,y))
    pen[0]+=w+16
    pen[2]=max(pen[2],h)
    tiles[key]=[(a/atlas.width,b/atlas.height) for a,b in
                [(x+1,y+h-1),(x+w-1,y+h-1),(x+w-1,y+1),(x+1,y+1)]]

def sign_tile(label,bg,ink,w,h):
    key=(label,bg,ink,w,h)
    if key not in tiles:
        height=80 if len(label)>8 else 62
        width=min(995,max(100,round(w/h*height)))
        pic=Image.new('RGB',(width,height),'#'+bg)
        d=ImageDraw.Draw(pic)
        d.rectangle((1,1,width-2,height-2),outline='#'+ink,width=1)
        for n in range(round(.73*height),7,-1):
            font=ImageFont.truetype(str(FONT),n,index=2 if 'Noto' in FONT.name else 0)
            if d.textlength(label,font=font)<.945*width:break
        d.text((width/2,height*.47),label,anchor='mm',font=font,fill='#'+ink)
        tile(key,pic)
    return key

def finishes():
    # Draw the actual transom, seals, aluminium frames, curtains and sills into one
    # opaque window surface. This stays legible under mipmapping at aerial scale.
    for n in range(6):
        pic=Image.new('RGB',(384,208),'#334250')
        d=ImageDraw.Draw(pic)
        for j in range(4):
            x=j*96+5
            curtain=(n+j*3)%7<3 and n<4
            if curtain:
                d.rectangle([x,6,x+87,198],fill='#93a29f')
                for k in range(0,87,7):
                    d.rectangle([x+k,8,x+k+3,196],fill='#b9bbb1' if n%2 else '#a5b2b1')
                d.rectangle([x,6,x+87,38],fill='#768785')
            else:
                c=['#56717d','#647f8f','#3d5362','#789099','#29404f','#304957'][(j+n)%6]
                d.rectangle([x,6,x+87,198],fill=c)
                d.polygon([(x,50),(x+86,50),(x+86,91-j*9),(x,112-j*9)],fill='#708d9b' if n<4 else '#496876')
            d.line([x-3,0,x-3,201],fill='#9ba9a9',width=3)
            if n==5:
                d.rectangle((x+18,92,x+68,108),fill='#d9d5ca')
                d.rectangle((x+69,97,x+72,161),fill='#c9c8bd')
        d.rectangle([0,41,383,48],fill='#364855')
        d.line([0,46,383,46],fill='#98a5a8',width=2)
        d.rectangle([0,200,383,207],fill='#bac0be')
        tile('w'+str(n),pic)
    pic=Image.new('RGB',(128,88),'#d7d5c6')
    d=ImageDraw.Draw(pic)
    d.ellipse([6,5,83,82],fill='#3d4851',outline='#879590',width=5)
    for j in range(12,80,4):d.line([13,j,75,j],fill='#8b9390',width=1)
    d.ellipse([36,36,53,53],fill='#a2a29a')
    d.rectangle([93,12,115,21],fill='#37608e')
    tile('ac',pic)
    for i in range(3):
        pic=Image.new('RGB',(125,165),['#913528','#275964','#d0833e'][i])
        d=ImageDraw.Draw(pic)
        d.ellipse([8,39,117,148],fill='#f0ead5',outline='#cfc2a4',width=4)
        d.ellipse([18,49,107,138],fill=['#b46534','#cb9161','#ad4e2f'][i])
        for k in range(29):
            a=k*2.4;r=6+k*.98;x=64+r*math.cos(a);y=94+r*math.sin(a)
            d.ellipse([x-6,y-5,x+7,y+4],fill=['#d59b44','#70823c','#f1dbc0','#8d4125'][k%4])
        d.rectangle([19,14,107,20],fill='#f3ddb2')
        tile('poster'+str(i),pic)
    # Placeholder used while assigning per-building material slots. Fill after lettering.
    mesh.images['Atlas']=None

def finish_atlas():
    im=atlas.crop((0,0,2048,2048))
    save_image('Atlas',im)
    for name in list(mesh.images):
        if name.endswith('_Atlas'):mesh.images[name]=mesh.images['Atlas']

@lru_cache(None)
def ring(n):
    return [(math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n)) for i in range(n)]

def tube(p,q,r,mat,n=8,top=None):
    # A pair of orthonormal tangents keeps sloping handrails circular.
    a,b=Vector(p),Vector(q)
    t=(b-a).normalized()
    v=t.orthogonal().normalized()
    w=t.cross(v)
    base=[];end=[]
    for c,s in ring(n):
        radial=c*v+s*w
        base.append(tuple(a+r*radial));end.append(tuple(b+(r if top is None else top)*radial))
    for i in range(n):
        face(mat,[base[i-1],base[i],end[i],end[i-1]])
    for i in range(2,n):
        face(mat,[end[0],end[i-1],end[i]])
        face(mat,[base[0],base[i],base[i-1]])

@lru_cache(None)
def pier_mesh(radius,height):
    bm=bmesh.new()
    bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=radius,radius2=radius*.97,depth=height)
    rims=[e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co).z)<.001]
    bmesh.ops.bevel(bm,geom=rims,offset=.04,segments=2,affect='EDGES')
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
    out=[[tuple(v.co) for v in f.verts] for f in bm.faces]
    bm.free()
    return out

def pier(x,y,z,top,r=.39):
    foot=z+.19
    tube((x,y,z-.09),(x,y,foot),r*1.19,'asphalt',16)
    for pts in pier_mesh(r,round(top-foot,3)):
        face('chalk',[(x+a,y+b,(foot+top)/2+c) for a,b,c in pts])

@lru_cache(None)
def lettering(text):
    # Native Blender font outlines, evaluated and triangulated in Blender.
    data=bpy.data.curves.new('Lettering','FONT')
    data.body=text;data.font=bpy.data.fonts.load(str(FONT),check_existing=True)
    data.space_character=1.16;data.resolution_u=2;data.extrude=.022
    ob=bpy.data.objects.new('Lettering',data)
    bpy.context.scene.collection.objects.link(ob)
    deps=bpy.context.evaluated_depsgraph_get()
    ev=ob.evaluated_get(deps)
    m=ev.to_mesh()
    m.calc_loop_triangles()
    xs,ys,_=zip(*(v.co[:] for v in m.vertices))
    x0=(min(xs)+max(xs))/2;y0=(min(ys)+max(ys))/2
    verts=[((v.co.x-x0)/(max(xs)-min(xs)),(v.co.y-y0)/(max(ys)-min(ys)),v.co.z) for v in m.vertices]
    tris=[[verts[i] for i in t.vertices] for t in m.loop_triangles]
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(data)
    return tris

class Front:
    def __init__(self,x,y,z,angle=0):
        self.x,self.y,self.z=x,y,z
        self.a,self.b=round(math.cos(angle),6),round(math.sin(angle),6)
    def pt(self,u,v,h):
        return self.x+u*self.a+v*self.b,self.y+u*self.b-v*self.a,self.z+h
    def beam(self,u,v,h,l,d,t,col='chalk',bottom=True):
        bar(*self.pt(u,v,h),l,d,t,col,self.a,self.b,bottom)
    def panel(self,u,v,h,l,t,key):
        face('Atlas',[self.pt(u+i*l,v,h+j*t) for i,j in [(-.5,0),(.5,0),(.5,1),(-.5,1)]],tiles[key])
    def sign(self,u,v,h,l,t,txt,bg='253f68',ink='fff7e3'):
        self.beam(u,v-.06,h,l,.12,t,'dusk')
        self.panel(u,v+.022,h+.02,l-.04,t-.04,sign_tile(txt,bg,ink,l,t))
    def letters(self,u,v,h,l,t,txt,col):
        for tri in lettering(txt):
            face(col,[self.pt(u+x*l,v+d,h+y*t) for x,y,d in tri])
    def windows(self,left,right,n,h,t,v=0,style=None):
        w=(right-left)/n
        for j in range(n):
            u=left+(j+.5)*w
            self.panel(u,v+.04,h,w-.24,t,'w'+str((j+int(h*2))%4 if style is None else style))
            self.beam(u-w/2+.02,v+.075,h-.045,.21,.25,t+.09,'bone')
        self.beam((left+right)/2,v+.09,h-.15,right-left,.29,.14,'trim')
        self.beam((left+right)/2,v+.1,h+t+.01,right-left,.36,.13,'bone')
    def ac(self,u,h,v=0):
        self.beam(u,v+.28,h,1.04,.56,.72,'bone')
        self.panel(u,v+.58,h+.03,.96,.66,'ac')
        for s in [-1,1]:
            self.beam(u+s*.39,v+.32,h-.085,.07,.68,.085,'dusk')
            tube(self.pt(u+s*.39,v,h-.45),self.pt(u+s*.39,v+.53,h-.09),.038,'shade',5)
    def rail(self,left,right,v,h,n):
        for j in range(n+1):
            self.beam(left+(right-left)*j/n,v,h,.07,.07,.99,'steel')
        for dh in (.47,1):
            self.beam((left+right)/2,v,h+dh,right-left+.12,.084,.07,'steel')
    def pipe(self,u,h,top,v=.27):
        tube(self.pt(u,v,h),self.pt(u,v,top),.082,'trim',8)
        for i in range(1,math.ceil(top-h),3):
            self.beam(u,v-.08,h+i,.194,.27,.07,'shade')
    def steps(self,u,width,start,high,n,v=0):
        for j in range(n):
            self.beam(u,v+(n-j-.5)*.38,start-.27,width,.38,.27+(high-start)*(j+1)/n,'step',False)
