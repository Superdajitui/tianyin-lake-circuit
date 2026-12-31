"""Periodic full-resolution height bakes. R=AO, G=roughness, B=metallic multiplier."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parents[2]/'build40'
N=1024;rng=np.random.default_rng(4081)
y,x=np.indices((N,N),dtype='f')+.5
def field(s):
    a=gaussian_filter(rng.normal(size=x.shape).astype('f'),s,mode='wrap')
    return np.clip((a-a.mean())/a.std(),-3.25,3.25)
def img(key,a,colors=128):
    im=Image.fromarray(np.uint8(np.clip(np.rint(a),0,255)))
    if colors:im=im.quantize(colors,dither=Image.Dither.NONE)
    im.save(D/(key+'.png'),optimize=True)
def bake(name,h,col,rough,strength=1):
    a,b=[(np.roll(h,1,j)-np.roll(h,-1,j))*.5*strength for j in (1,0)]
    n=np.stack([a,b,np.ones_like(a)],axis=2)
    n/=np.linalg.norm(n,axis=2)[:,:,None]
    img(name+'Normal',np.rint(127.5*(n+1)/2)*2)
    one=np.ones_like(a)
    img(name+'ORM',np.stack([one,np.round(np.clip(rough,0,1)*64)/64,one],axis=2)*255)
    img(name+'Color',col)
def gray(v):return np.repeat(v[:,:,None],3,axis=2)
def joint(a,width):
    q=np.abs(a-np.rint(a/width)*width)
    return np.clip(1.12-q*.307,0,1)
dust=field(.62);silt=field(1.28);veins=field(4);blotch=field(24)
# Concrete with bugholes and narrow formwork joints.
pits=np.maximum(silt-1.77,0)*np.maximum(0,.86+.22*veins)
line=np.maximum(joint(y,512),joint(x,1024))
tone=blotch*2.6+veins*2.1+silt*2.86+dust*1.8
bake('Plaster',dust*.028+silt*.035-.32*pits-.32*line,gray(241+tone-26*pits-19*line),.827+.025*veins+.047*pits)
# Powder coating, brushed steel and lightly wavy laminated glass.
brush=field((.69,16.5))
bake('Alloy',.026*brush+.018*dust,gray(244+1.8*brush+1.32*silt+.7*dust),.465+.021*brush+.015*blotch)
bake('Glaze',.45*field((21,35))+.004*dust,gray(250+1.5*blotch),.205+.011*blotch,.62)
# Sparse long and short grass blades over layered granular soil.
blades=np.zeros((N,N),'f')
for j in range(5):
    count=25500;u,v=rng.integers(0,N,(2,count))
    theta=rng.normal(.35+.41*np.sin(u*np.pi/128.),1.2,count)
    le=rng.uniform(3,18,count);color=rng.uniform(-.3,1.2,count)
    for t in np.arange(0,1,.07):
        p=(u+le*t*np.cos(theta+.19*t)).astype(int)%N
        q=(v+le*t*np.sin(theta+.19*t)).astype(int)%N
        blades[p,q]=color*(.51+t*.66)
blades=gaussian_filter(blades,.48,mode='wrap')
t=blotch*5+veins*4+silt*3+dust*3+blades*25
bake('Fescue',silt*.10+blades*.44+dust*.055+.28*veins,[97,119,76]+t[:,:,None]+field(43)[:,:,None]*[5,1,-2],.898+.024*veins-.024*blades)
# Rounded gravel on the lake edge.
sites=rng.uniform(0,N,(14900,2));dist,idx=cKDTree(sites,boxsize=N).query(np.stack([x,y],axis=2),k=2)
shape=np.clip((dist[:,:,1]-dist[:,:,0])*.59,0,1)
grain=rng.uniform(-19,19,len(sites))[idx[:,:,0]]
bake('Gravel',shape*.48+silt*.08+dust*.06,[143,132,110]+(tone+grain+17*shape)[:,:,None],.862+.019*veins-.04*shape)
ripple=.63*field((2.8,36))+.31*field((1.4,12))+.69*field(20)
bake('Ripple',ripple*.23,[50,102,100]+(ripple*2.1)[:,:,None],.243+.02*ripple)
# Filtered paint and rubber granules, also used for inlaid court stripes.
bake('Rubber',silt*.052+dust*.069,gray(242+silt*4+veins*2+dust*3),.796+.019*veins)
seam=np.maximum(joint(y,256),joint(x+(y//256)*256,512))
bake('Flags',silt*.047+dust*.023-seam*.84-.12*pits,gray(229+tone-42*seam-19*pits),.801+.028*veins+.07*seam)
# Draw the solar cell layout at working resolution. No enlargement of the old bitmap.
u,v=x/1024,y/1024
a=(u-.027)*6.32;b=(v-.014)*10.3
mask=(a>=0)&(a<=6)&(b>=0)&(b<=10)
cell=mask&(a%1>.027)&(a%1<.974)&(b%1>.026)&(b%1<.975)
line=(np.minimum(np.abs(a%1-.265),np.abs(a%1-.735))<.007)&cell
pv=np.where(cell[:,:,None],[58,78,99],[163,170,169])+(2*blotch+line*43+dust*.95)[:,:,None]
bake('PV',.15*cell+.03*line,.98*pv,.42-.18*cell+.011*blotch)
v=y%64
bake('Louver',np.clip(v/18,0,1)*1.8,([80,93,98]+(np.where(v<27,52-v*.88,-12)+dust*1.2)[:,:,None]),.46+.015*veins)
# Four architectural bays on a wide 2048 x 1024 sheet.
u,v=np.meshgrid(np.arange(2048)%512,np.arange(1024))
pane=(u>22)&(u<490)&(v>30)&(v<811)
frame=pane&((u%116<8)|(np.abs(v-199)<12))
sill=(v>816)&(v<833)&(u>16)&(u<496)
front=np.where(pane[:,:,None],[61,82,96],[217,213,202])+(np.tile(tone,(1,2))*.66)[:,:,None]
front+=np.where(frame[:,:,None],[66,58,51],[0,0,0])
front+=((pane&~frame)*(v<182)*18-sill*51)[:,:,None]
bake('Study',.15*np.tile(silt,(1,2))*~pane+1.98*frame-2.6*pane+1.4*sill,front,.82-.57*pane+.23*frame)
# Leaf cutout stays independent of the linear microstructure.
bake('Vein',.08*field((2.4,1.1)),gray(245+2*silt),.741+.019*veins)
print('Bakes complete',len(list(D.glob('*Normal.png'))))

