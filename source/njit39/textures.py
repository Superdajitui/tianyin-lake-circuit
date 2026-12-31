"""Generate tileable relief maps and a cutout leaf spray atlas from scratch."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,math,random
from scipy.ndimage import gaussian_filter
OUT=Path(__file__).resolve().parents[2]/'build39'
OUT.mkdir(exist_ok=True)
rng=np.random.default_rng(182)
N=1024
y,x=np.indices((N,N),dtype='f')+.5
def noise(radius):
    f=gaussian_filter(rng.normal(size=x.shape),radius,mode='wrap')
    return np.clip(f/f.std(),-3,3)
def save(key,values):
    a=np.uint8(np.rint(np.clip(values,0,255)))
    im=Image.fromarray(a)
    im.quantize(128,dither=Image.Dither.NONE).save(OUT/(key+'.png'),optimize=True)
def seam(t,w):
    d=abs(t-w*np.rint(t/w))
    return np.clip(1-(d-1)*.41,0,1)
def surf(name,h,col,rough):
    normal=np.dstack([(np.roll(h,1,i)-np.roll(h,-1,i))*.5 for i in (1,0)]+[np.ones_like(h)])
    normal=normal/np.linalg.norm(normal,axis=2)[:,:,None]
    save(name+'Normal',np.rint((.5+.5*normal)*46)*255/46)
    save(name+'ORM',np.stack([np.ones_like(h),np.rint(rough*30)/30,np.zeros_like(h)],axis=2)*255)
    save(name+'Color',col)
coarse=noise(18);pore=noise(1.1);dust=noise(4.)
grit=noise(.55)
tone=coarse*3+dust*2.4+pore*3.1+grit*1.1
vein=noise((32.,3.6))
fibre=noise((13,1.2))
furrow=np.maximum(0.,vein+.18*fibre+.34*coarse-.45)
surf('Bark',.16*fibre-.94*furrow+.13*pore+.045*grit,[81,72,62]+(tone+fibre*5-17*furrow+vein*4)[:,:,None],.86+.021*vein+.012*dust)
line=np.maximum(seam(x,512),seam(y,1024))
stain=noise((52,12))
surf('Cast',-.35*line+pore*.048+dust*.019,[206,201,190]+(tone*.82-22*line+stain*2)[:,:,None],.79+.018*coarse+.019*stain)
line=np.maximum(seam(x+64*(y//32),128),seam(y,32))
brick=rng.uniform(-9,9,(32,8))[np.int32(y//32),np.int32((x+64*(y//32))//128)%8]
surf('Brick',-.58*line+pore*.08+dust*.053,[164,138,120]+(tone+brick+33*line)[:,:,None],.86+.031*stain-.036*line)
joint=np.maximum(seam(x,256),seam(y,1024))
surf('Zinc',.44*joint+.015*pore,[163,165,161]+(stain*4+tone*.6-29*joint)[:,:,None],.68+.045*coarse+.05*stain)

# Layer many tapering shoots and individual pointed elliptic leaves. Alpha
# remains genuinely empty between branches, even inside the silhouette.
def card(seed):
    r=random.Random(seed)
    im=Image.new('RGBA',(N,N),(168,172,161,0));draw=ImageDraw.Draw(im)
    def xy(p,a,d):return p[0]+math.cos(a)*d,p[1]+math.sin(a)*d
    def leaf(root,a,length):
        w=length*r.uniform(.16,.29)
        pts=[xy(xy(root,a,d*length),a+math.pi/2,side*w) for d,side in
            [(0,0),(.22,.72),(.5,1),(.75,.65),(1,0),(.63,-.82),(.4,-.96),(.14,-.55)]]
        v=r.randint(164,253)
        draw.polygon(pts,(v,min(255,v+r.randint(-5,10)),v-10,255))
        draw.line([root,xy(root,a,length*.76)],(min(v+14,255),min(v+19,255),min(v+3,255),255),1)
    def twig(p,a,length,width,depth):
        q=p
        for j in range(6):
            a+=r.uniform(-.126,.126)
            s=xy(q,a,length/6)
            draw.line([q,s],(110,97,78,255),max(1,int(width*(1-j*.13))))
            if depth:
                for sign in (-1,1):
                    if j or depth<2:
                        angle=a+sign*r.uniform(.46,1.27)
                        twig(s,angle,length*r.uniform(.29,.44)*(1-j*.065),width*.48,depth-1)
            else:
                for sign in (-1,1):
                    theta=a+sign*r.uniform(.34,1.33)
                    leaf(s,theta,r.uniform(23,58)*(1.0-.043*j))
                if j==5:leaf(s,a,52)
            q=s
    twig((510,990),-1.57,747,13,2)
    for sign in [-1,1]:
        twig((510,900),-1.57+sign*.72,423,7,1)
        twig((512,710),-1.57+sign*.96,305,5,1)
    print('Cutout coverage',round(np.mean(np.array(im)[:,:,3]>0),3))
    im.quantize(96,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(OUT/'Shoot.png',optimize=True)
card(179)

