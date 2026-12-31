"""Shared centreline and vertical datum in metres, including both abutments."""
import numpy as np
def cy(x):return -28.55-.0061*(x+8)**2
def ease(t):
    u=np.clip(t,0,1);return u*u*(3-2*u)
def rise(x):
    f=(x+48)/76
    return .086+.004*f+1.088*(np.sin(np.pi*f)**1.0)*(.33+.67*np.sin(np.pi*f))
def level(x):
    i=np.floor(x);return rise(i)+(x-i)*(rise(i+1)-rise(i))
def profile(xy,z):
    x,y=xy.T
    # Ease approach grade into the dead-level cross section. Match pavement
    # seam vertices on both sides even where a terrain diagonal meets the deck.
    u=np.maximum(-48-x,x-28)
    q=(u<=0)&(np.abs(y-cy(x))<=8.55)
    target=np.where(x<0,.086,.09)
    a=(1-ease(u/9))*(1-ease((np.abs(y-cy(x))-8.4)/2.2))
    z=np.where((u>0)&(u<10),z+(target-z)*a,z)
    return np.where(q,level(x),z)

