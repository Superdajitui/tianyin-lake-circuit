"""Seamless 1.92 m tile set. Bake normals and ORM without a JPEG stage."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
OUT=Path(__file__).resolve().parents[2]/'build38'
OUT.mkdir(exist_ok=True)
rng=np.random.default_rng(3811)
N=1024
y,x=np.indices((N,N),dtype='f')+.5

def field(radius):
    f=gaussian_filter(rng.normal(size=x.shape),radius,mode='wrap')
    return np.clip(f/f.std(),-3,3)

def store(key,rgb):
    # Palette is only for PNG storage. Every texel is interpolated as RGB in the GPU.
    f=OUT/(key+'.png')
    colors,ids=np.unique(np.uint8(np.clip(np.rint(rgb),0,255)).reshape(-1,3),axis=0,return_inverse=True)
    assert len(colors)<=256
    im=Image.fromarray(ids.reshape(N,N).astype('uint8'),'P')
    im.putpalette(colors.ravel().tolist())
    im.save(f,optimize=True)
    print(f.name,len(colors),f.stat().st_size)

def joint(t,width):
    q=np.minimum(t%width,(-t)%width)
    return np.clip((4.-q)*.31,0,1)

for name,base,grain in [('Asphalt',[88,96,100],1),('Sidewalk',[190,181,165],.49),('Curb',[191,191,178],.32)]:
    coarse=field(10.8)
    fine=field(1.1)
    pebble=field(2.5)
    seam=0
    if name=='Sidewalk':
        seam=np.maximum(joint(y,256),joint(x+256*(y//256),512))
    if name=='Curb':seam=joint(x,512)*.31
    h=grain*(.085*fine+.11*pebble+.082*coarse)-.57*seam
    nx,ny=[(np.roll(h,1,i)-np.roll(h,-1,i))*.5 for i in (1,0)]
    nx=np.clip(np.round(nx*26),-6,6)/26
    ny=np.clip(np.round(ny*26),-6,6)/26
    normal=np.stack((nx,ny,np.ones_like(nx)),axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    store(name+'Normal',127.5+127.5*normal)
    rough=np.clip(np.round((.84+grain*(.026*coarse+.039*pebble)+.08*seam)*30),0,30)/30
    store(name+'ORM',np.stack((np.ones_like(rough),rough,np.zeros_like(rough)),axis=2)*255)
    delta=np.rint((grain*(4.2*fine+3.1*pebble+2.0*coarse)-32*seam)/2)*2
    store(name+'Color',base+delta[:,:,None])

