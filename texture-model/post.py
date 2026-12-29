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
def lab(c):
    """RGB 0-255 -> OKLab, where distance is close to how different two colours look"""
    c=np.asarray(c,float)/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    m=np.cbrt(c@np.array([[.4122214708,.2119034982,.0883024619],[.5363325363,.6806995451,.2817188376],[.0514459929,.1073969566,.6299787005]]))
    return m@np.array([[.2104542553,1.9779984951,.0259040371],[.7936177850,-2.4285922050,.7827717662],[-.0040720468,.4505937099,-.8086757660]])
def dist(a,b): return ((lab(a)[:,None]-lab(b)[None])**2).sum(-1)
def match(c,P):
    """pixels of one picture -> closest of the colours P, after fitting its dark-to-light range to theirs so the shading survives"""
    l,p=lab(c),lab(P); lo,hi=np.percentile(l[:,0],[3,97]); a,b=p[:,0].min(),p[:,0].max(); g=min(3,(b-a)/max(hi-lo,1e-3)); l[:,0]=(l[:,0]-(lo+hi)/2)*g+(a+b)/2
    return P[((l[:,None]-p[None])**2).sum(-1).argmin(1)]
def colours(c,k,mine=(),only=False):
    """pixels N,3 -> the same pixels in at most k colours. mine: colours to use; only: use nothing else"""
    P=np.array(mine,float).reshape(-1,3)
    if only and len(P): return match(c,P)
    q=quant(c,max(k,len(P)),np.random.default_rng(0))
    if not len(P): return q
    u,j=np.unique(q,axis=0,return_inverse=True); d=dist(u,P); o=u.copy()  # each of mine takes the place of the closest generated colour, so all of them show up
    for _ in range(min(d.shape)): a,b=np.unravel_index(d.argmin(),d.shape); o[a]=P[b]; d[a]=d[:,b]=np.inf
    return o[j.ravel()]
def finish(x,palette=14,mine=(),only=False):
    """tensor 4,H,W in [-1,1] -> RGBA image; palette=0 keeps all colours"""
    a=((x.float().numpy().transpose(1,2,0)+1)*127.5).clip(0,255); m=a[...,3]>=128; o=np.zeros(a.shape,np.uint8)
    if m.any(): o[m,:3]=colours(a[m][:,:3],palette,mine,only) if palette else a[m][:,:3].round(); o[m,3]=255
    return Image.fromarray(o)
def grid(L,cols,path,cell=68):
    S=Image.new('RGB',(cols*cell,-(-len(L)//cols)*cell),(90,90,110))
    for i,t in enumerate(L): t=t.resize((cell-4,cell-4),0); S.paste(t,(i%cols*cell+2,i//cols*cell+2),t)
    S.save(path)
