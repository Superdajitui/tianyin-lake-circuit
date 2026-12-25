"""Rows of south-facing photovoltaic tables. Count the frames, not the UV cells."""
from detail30 import *
mesh.palette.update(pvBeam='869399',pvEdge='acb4b7',pvBack='233142',pvPad='a5a7a4',
                    campus32='dee2e1',slate31='65737c',ribbon31='f2f3ee')
counts={}

def laminate():
    # The rib and cell grid repeat per panel and share a single mipmapped texture.
    im=Image.new('RGB',(192,320),'#b8c5cf')
    d=ImageDraw.Draw(im)
    d.rectangle((3,3,188,316),fill='#7a8ba0')
    for x in range(6):
        for y in range(10):
            c=['425c79','495e79','485979','455a76','465e79'][(x+y*3+x*y)%5]
            a,b=x*30+6,5+y*31
            d.rounded_rectangle((a,b,a+28,b+29),2,fill='#'+c)
            for k in (8,21):d.line((a+k,b,a+k,b+29),'#61758d')
    d.line((5,158,187,158),'#9aabba',2)
    mesh.save_image('solar32',im)

def rows(number,roof,bounds,z,n,*,banks=1,spacing=.74):
    x0,y0,x1,y1=bounds
    # Keep apertures, mechanical wells and parapets out of the modules and their supports.
    assert roof.covers(box(*bounds)),(number,bounds,roof.bounds)
    pitch=(y1-y0)/n
    length=(x1-x0-(banks-1)*1.13)/banks
    depth=min(4.82,pitch-spacing)
    assert 1.53<depth<5.01
    for i in range(n):
        y=y0+pitch*(i+.5)
        low=z+.47
        high=low+depth*.214
        for b in range(banks):
            x=x0+b*(length+1.13)
            parts=math.ceil(length/11.7)
            for part in range(parts):
                left=x+part*length/parts+.036
                right=x+(part+1)*length/parts-.036
                width=right-left
                south,north=y-depth/2,y+depth/2
                def plate(offset):return [(left,south,low+offset),(right,south,low+offset),
                                          (right,north,high+offset),(left,north,high+offset)]
                top,bot=plate(0),plate(-.12)
                cols=max(1,round(width/1.16))
                rank=max(1,round(depth/2.1))
                face('solar32',top,[(0,rank),(cols,rank),(cols,0),(0,0)])
                face('pvBack',bot[::-1])
                for j in range(4):face('pvEdge',[bot[j-1],bot[j],top[j],top[j-1]])
                # The back legs are higher. Tie each row to independent ballast pads.
                for k,t in enumerate([.14,.86]):
                    h=low-z+t*(high-low)-.115
                    ty=south+t*depth
                    bar(left+width*.5,ty,z+h-.11,width,.135,.11,'pvBeam')
                    for u in (.175,.825):
                        cx=left+width*u
                        bar(cx,ty,z,.52,.41,.108,'pvPad',bottom=False)
                        bar(cx,ty,z+.104,.097,.11,h-.18,'pvBeam',bottom=False)
                        if k:
                            face('pvBack',[(cx-.042,south+.14*depth,z+.11),(cx+.042,south+.14*depth,z+.11),
                                           (cx+.042,ty,z+h-.153),(cx-.042,ty,z+h-.153)])
                counts[number]=counts.get(number,0)+1

