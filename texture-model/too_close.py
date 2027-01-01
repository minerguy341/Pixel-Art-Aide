"""Is a texture too close to someone else's art? Same rule as synth2.py --check (shading match >= .8 or >= 30% identical pixels),
also tried under the 8 flips/rotations. usage: python too_close.py REFS.npz IMAGE_OR_FOLDER... [--shape-ok]
--shape-ok: only identical pixels count, and the four browns of a stick handle do not. For tools, ingots, armor and crafting ingredients, which may have
vanilla's shape because that makes them recognisable; tools may also have vanilla's stick handle in the same colours (owner's rules).
REFS.npz (px: N,16,16,3 uint8, name: N) is built from game and mod files on your own machine and is never committed."""
import pathlib,sys,numpy as np
from PIL import Image
SIM,COPY=.80,.30
STICK=np.array([(40,30,11),(73,54,21),(104,78,30),(137,103,39)])
def flat(im):
    """items: lay the picture on mid gray, so the outline counts too"""
    im=im.convert('RGBA'); a=np.asarray(im); g=np.full(a.shape[:2]+(3,),128,np.uint8); m=a[...,3]>=128; g[m]=a[m][:,:3]; return g
def norm(P): l=(P.astype(np.float32)@np.array([.299,.587,.114],np.float32)).reshape(len(P),-1); l=l-l.mean(1,keepdims=True); return l/np.maximum(np.sqrt((l**2).sum(1,keepdims=True)),32.)
class Refs:
    def __init__(s,f): z=np.load(f); s.p=z['px']; s.n=z['name']; s.v=norm(s.p); s.c=(s.p.astype(np.int32)@[65536,256,1]).reshape(len(s.p),-1); s.m=z['mask'].reshape(len(s.p),-1) if 'mask' in z.files else None
    def score(s,a,mask=None):
        """a: 16,16,3 uint8, mask: which pixels are drawn (items; empty background never counts as identical) -> (shading match, its name, identical pixel share, its name)"""
        D=np.stack([np.rot90(b,k) for b in(a,a[:,::-1]) for k in range(4)]); m=norm(D)@s.v.T; i=m.max(0).argmax(); same=s.c==(a.astype(np.int32)@[65536,256,1]).ravel(); e=same.mean(1) if mask is None or s.m is None else (same&s.m&mask.ravel()).sum(1)/max(1,mask.sum()); j=e.argmax()
        return float(m.max(0)[i]),str(s.n[i]),float(e[j]),str(s.n[j])
    def bad(s,a,mask=None): m,_,e,_=s.score(a,mask); return m>=SIM or e>=COPY
if __name__=='__main__':
    ok='--shape-ok' in sys.argv; A=[a for a in sys.argv[1:] if a!='--shape-ok']; R=Refs(A[0]); F=[f for p in map(pathlib.Path,A[1:]) for f in(sorted(p.rglob('*.png')) if p.is_dir() else [p])]; n=0
    for f in F: im=Image.open(f).convert('RGBA'); p=np.asarray(im); m,a,e,b=R.score(flat(im),(p[...,3]>=128)&~(ok&(p[...,None,:3]==STICK).all(-1).any(-1))); x=m>=SIM and not ok or e>=COPY; n+=x; print('TOO CLOSE' if x else 'ok       ',f'{m:.2f} {a} | identical {e:.0%} {b} | {f.name}')
    print(n,'of',len(F),'too close')
