"""Lift only the pavement over the eastern lakeside ridge. Units are metres."""
import numpy as np
def grade(grid):
    p=grid.copy()
    xy=p[:,:2]-[358.9,-70.4]
    along,across=xy@[-.6,.8],xy@[.8,.6]
    u=np.clip((np.abs(along-1.3)-11.4)/45.,0.,1.)
    datum=2.575-3.61*(u*u*(3.-2.*u))
    use=(np.abs(across)<14)&(u<1)
    p[use,2]=np.maximum(p[use,2],datum[use])
    return p

def sample(p,xy):
    u,v=((xy-p[0,:2])*[1,-1]*384/2048).T
    i,j=u.astype(int),v.astype(int)
    k=i+j*385
    a,b=u-i,v-j
    return (p[k,2]*(1-np.maximum(a,b))+p[k+386,2]*np.minimum(a,b)
          +p[k+1,2]*np.maximum(a-b,0)+p[k+385,2]*np.maximum(b-a,0))
