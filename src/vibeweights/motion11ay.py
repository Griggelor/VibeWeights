"""One-second camera with 11 grayscale frames. Features see no simulator state."""
import numpy as np


def film(speed,offset=0,direction=1,style=0,count=11):
    t=np.linspace(0,1,count)
    u=12+offset+8*speed*t
    if direction<0:
        u=127-u
    x=np.arange(128)[None,None,:]
    y=np.arange(36)[None,:,None]
    dx=x-u[:,None,None]
    sky=24+y*1.1+np.zeros_like(x)
    a=np.where(y>=25,76,sky)
    a=np.where((y==32)&(x>=4)&(x<124),145,a)
    a=np.where((x%8==4)&(y>=29)&(y<=33),150,a)
    a=np.where((y==25)&(x%13<6),129,a)
    a=np.repeat(a,len(t),axis=0)
    half=7+style%3
    a=np.where((abs(dx)<half)&(y>=17)&(y<23),225,a)
    a=np.where((abs(dx+direction)<half-3)&(y>=13+style%2)&(y<17),185,a)
    a=np.where((abs(dx+direction)<half-4)&(y>=14+style%2)&(y<17),81,a)
    for side in (-1,1):
        radius=(dx-side*(half-3))**2+(y-23)**2
        a=np.where(radius<7,12,a)
        a=np.where(radius<2,170,a)
    return a.astype(np.uint8)


def trajectory(frames):
    z=np.asarray(frames,float)
    if z.ndim!=3 or len(z)<2:
        raise ValueError('Mindestens zwei Bilder erforderlich')
    weights=np.maximum(z-175,0).sum(axis=1)
    center=weights@np.arange(z.shape[2])/np.maximum(1,weights.sum(1))
    # No time metadata besides frame order. An empty frame gives no signal.
    return np.abs(center-center[:1])/80


def camera(rng,speeds,novel=False):
    return np.stack([trajectory(film(v,int(rng.integers(0,22)),rng.choice([-1,1]),
                            int(rng.integers(3,6) if novel else rng.integers(0,3)))) for v in speeds])
