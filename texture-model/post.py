"""Turn raw model output into clean pixel art, and lay out preview sheets."""
import numpy as np
from PIL import Image
def quant(c,k,rng):
    """small k-means palette"""
    u=np.unique(c.round().astype(int),axis=0).astype(float)
    if len(u)<=k: return c.round()
    m=[u[rng.integers(len(u))]]
    while len(m)<k: d=((u[:,None]-np.array(m)[None])**2).sum(-1).min(1); m.append(u[d.argmax()])
    m=np.array(m)
    for _ in range(12):
        j=((c[:,None]-m[None])**2).sum(-1).argmin(1)
        for i in range(k):
            if (j==i).any(): m[i]=c[j==i].mean(0)
    return m[((c[:,None]-m[None])**2).sum(-1).argmin(1)].round()
def finish(x,palette=14):
    """tensor 4,H,W in [-1,1] -> RGBA image; palette=0 keeps all colours"""
    a=((x.float().numpy().transpose(1,2,0)+1)*127.5).clip(0,255); m=a[...,3]>=128; o=np.zeros(a.shape,np.uint8)
    if m.any(): o[m,:3]=quant(a[m][:,:3],palette,np.random.default_rng(0)) if palette else a[m][:,:3].round(); o[m,3]=255
    return Image.fromarray(o)
def grid(L,cols,path,cell=68):
    S=Image.new('RGB',(cols*cell,-(-len(L)//cols)*cell),(90,90,110))
    for i,t in enumerate(L): t=t.resize((cell-4,cell-4),0); S.paste(t,(i%cols*cell+2,i//cols*cell+2),t)
    S.save(path)
