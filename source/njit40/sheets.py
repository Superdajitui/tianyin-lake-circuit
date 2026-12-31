"""Lay out the measured sign UV rectangles again and typeset from the source strings."""
import json,numpy as np,math
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
D=Path(__file__).resolve().parents[2]/'build40'
groups=json.loads((D/'labels.json').read_text(encoding='utf8'))
font=next(p for p in [Path('C:/Windows/Fonts/msyhbd.ttc'),Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')] if p.exists())
def plot(im,tag,xywh):
    x,y,w,h=xywh
    d=ImageDraw.Draw(im)
    def rect(a,b,c,e,col):d.rectangle((x+a*w,y+b*h,x+c*w,y+e*h),fill='#'+col)
    if isinstance(tag,list):
        name,bg,ink=tag[:3]
        rect(0,0,1,1,bg)
        if len(tag)>3:d.rectangle((x+3,y+3,x+w-4,y+h-4),outline='#'+ink,width=2)
        for n in range(int(h*.74),6,-2):
            f=ImageFont.truetype(str(font),n,index=2 if 'Noto' in font.name else 0)
            if d.textlength(name,font=f)<w*.934:break
        d.text((x+w/2,y+h*.47),name,font=f,anchor='mm',fill='#'+ink)
    elif tag=='ac':
        rect(0,0,1,1,'cfcdc2')
        def circle(r,col):
            d.ellipse((x+w*.34-h*r,y+h*(.5-r),x+w*.34+h*r,y+h*(.5+r)),fill='#'+col)
        circle(.458,'858b89');circle(.431,'414a50')
        for j in range(-10,11):
            t=j*.04;r=math.sqrt(.43**2-t*t)*h/w
            rect(.34-r,.5+t,.34+r,.51+t,'878e90')
        circle(.087,'9c9f9c');rect(.72,.12,.95,.19,'3e5868')
    elif tag=='screen':
        rect(0,0,1,1,'45555b')
        for j in range(56):rect(0,j/56,1,(j+.28)/56,'899192')
        for j in range(17):rect(j/17,0,(j+.043)/17,1,'c0c0b3')
    elif tag.startswith('poster'):
        rect(0,0,1,1,['833b2e','334f58','b57540'][int(tag[-1])])
        for j in range(16):rect(.1,.2+.045*j,.83+(j%3)*.04,.211+.045*j,'e0d8b7')
        rect(.1,.083,.67,.148,'ebe7cc')
    else:
        v=int(tag[1:]);rect(0,0,1,1,'354043')
        for i in range(4):
            a=i*.25
            col=['455e67','617482','334753','4d626b','30444e','57717b'][(i+v)%6]
            rect(a+.008,.015,a+.24,.954,col)
            rect(a+.008,.018,a+.24,.18,'59707c')
            if (v+3*i)%7<3 and v<4:
                for j in range(13):rect(a+.012+j*.017,.236,a+.027+j*.017,.949,'a4a9a2' if j%2 else '838f8c')
            rect(a+.002,0,a+.007,1,'bbbcb7')
        rect(0,.19,1,.223,'303c42');rect(0,.204,1,.213,'97a4a3');rect(0,.968,1,1,'a7b0ad')
sheets=[];mapping={}
def dim(tag,uv):
    w,h=np.ptp(np.array(uv),axis=0)
    if isinstance(tag,str):
        if tag=='ac':return 384,264
        if tag=='screen':return 2020,1090
        if tag.startswith('poster'):return 198,256
        return 640,347
    factor=1.95 if len(tag)==3 else 1.51
    return min(2016,max(230,round(2048*w*factor))),round(2048*h*factor)
def layout(sheet,items):
    pen,cards=sheet; x,y,h=pen
    boxes=[]
    for k,uv in items:
        if repr(k) in cards:continue
        a,b=dim(k,uv)
        if x+a+8>2048:x=6;y+=h+12;h=0
        if y+b+6>2048:return None
        boxes.append((k,(x,y,a,b)));x+=a+12;h=max(h,b)
    pen[:]=[x,y,h]
    for k,bb in boxes:cards[repr(k)]=(k,bb)
    return [(uv,cards[repr(k)][1]) for k,uv in items]
for key,items in sorted(groups.items(),key=lambda item:-sum(np.prod(dim(*q)) for q in item[1])):
    for i,s in enumerate(sheets+[[[6,6,0],{}]]):
        q=layout(s,items)
        if not q:continue
        if i>=len(sheets):sheets.append(s)
        mapping[key]=['Print'+str(i),q];break
    else:raise ValueError(key)
for i,(_,cards) in enumerate(sheets):
    im=Image.new('RGB',(2048,2048),'#737779')
    for tag,box in cards.values():plot(im,tag,box)
    im.save(D/('Print'+str(i)+'.png'),optimize=True)
print(len(sheets),'artwork pages',len(mapping),'groups')
(D/'artwork.json').write_text(json.dumps(mapping))

