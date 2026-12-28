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
STRAY={'block':.18,'item':.34}   # share of pixels unlike all their neighbours that Minecraft's own textures typically have
def auto(c,rng,tol=8.,most=12):
    """as few colours as the picture needs: grow the palette until the average miss is too small to see"""
    for k in range(4,most+1):
        q=quant(c,k,rng)
        if np.sqrt(((q-c)**2).sum(-1).mean())<=tol: break
    return q
def settle(o,m,share,near=60.,rounds=3):
    """give faint stray pixels the colour of their closest neighbour, faintest first, until only `share` of all pixels stand alone. Strong ones (glints, veins, cracks) stay."""
    o=o.astype(float); full=m.all()
    for _ in range(rounds):
        D=[];C=[]
        for s,ax in((1,0),(-1,0),(1,1),(-1,1)):
            m2=np.roll(m,s,ax).copy()
            if not full: ix=[slice(None)]*2; ix[ax]=0 if s==1 else -1; m2[tuple(ix)]=False   # blocks wrap round, items do not
            c=np.roll(o,s,ax); C.append(c); D.append(np.where(m2,np.abs(c-o).sum(-1),1e9))
        D=np.array(D); d=D.min(0); lone=m&(d>12)&(d<1e9); extra=int(lone.sum()-share*m.sum())
        if extra<=0: break
        P=[p for p in np.argwhere(lone) if d[tuple(p)]<near]; P.sort(key=lambda p:d[tuple(p)]); done=np.zeros(m.shape,bool); n=0
        for y,x in P:
            if n>=extra: break
            if any(done[(y+a)%m.shape[0],(x+b)%m.shape[1]] for a,b in((0,1),(0,-1),(1,0),(-1,0))): continue   # not two neighbours at once, or they would swap
            o[y,x]=C[D[:,y,x].argmin()][y,x]; done[y,x]=True; n+=1
        if not n: break
    return o
def finish(x,palette='auto',kind=None):
    """tensor 4,H,W in [-1,1] -> RGBA image. palette: 'auto' = Minecraft-like (few colours, few stray pixels), a number = exactly that many colours, 0 = everything the model made"""
    a=((x.float().numpy().transpose(1,2,0)+1)*127.5).clip(0,255); m=a[...,3]>=128; o=np.zeros(a.shape,np.uint8)
    if m.any():
        r=np.random.default_rng(0); c=a[m][:,:3]; o[m,:3]=auto(c,r) if palette=='auto' else quant(c,palette,r) if palette else c.round(); o[m,3]=255
        if palette=='auto': o[...,:3]=np.where(m[...,None],settle(o[...,:3],m,STRAY[kind or ('block' if m.all() else 'item')]),0).round()
    return Image.fromarray(o)
def grid(L,cols,path,cell=68):
    S=Image.new('RGB',(cols*cell,-(-len(L)//cols)*cell),(90,90,110))
    for i,t in enumerate(L): t=t.resize((cell-4,cell-4),0); S.paste(t,(i%cols*cell+2,i//cols*cell+2),t)
    S.save(path)
