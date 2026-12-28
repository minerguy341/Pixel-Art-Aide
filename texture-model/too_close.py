"""Is a texture too close to someone else's art? Same rule as synth2.py --check (shading match >= .8 or >= 30% identical pixels),
also tried under the 8 flips/rotations. usage: python too_close.py REFS.npz IMAGE_OR_FOLDER...
REFS.npz (px: N,16,16,3 uint8, name: N) is built from game and mod files on your own machine and is never committed."""
import pathlib,sys,numpy as np
from PIL import Image
SIM,COPY=.80,.30
def flat(im):
    """items: lay the picture on mid gray, so the outline counts too"""
    im=im.convert('RGBA'); a=np.asarray(im); g=np.full(a.shape[:2]+(3,),128,np.uint8); m=a[...,3]>=128; g[m]=a[m][:,:3]; return g
def norm(P): l=(P.astype(np.float32)@np.array([.299,.587,.114],np.float32)).reshape(len(P),-1); l=l-l.mean(1,keepdims=True); return l/np.maximum(np.sqrt((l**2).sum(1,keepdims=True)),32.)
class Refs:
    def __init__(s,f): z=np.load(f); s.p=z['px']; s.n=z['name']; s.v=norm(s.p); s.c=(s.p.astype(np.int32)@[65536,256,1]).reshape(len(s.p),-1)
    def score(s,a):
        """a: 16,16,3 uint8 -> (shading match, its name, identical pixel share, its name)"""
        D=np.stack([np.rot90(b,k) for b in(a,a[:,::-1]) for k in range(4)]); m=norm(D)@s.v.T; i=m.max(0).argmax(); e=(s.c==(a.astype(np.int32)@[65536,256,1]).ravel()).mean(1); j=e.argmax()
        return float(m.max(0)[i]),str(s.n[i]),float(e[j]),str(s.n[j])
    def bad(s,a): m,_,e,_=s.score(a); return m>=SIM or e>=COPY
if __name__=='__main__':
    R=Refs(sys.argv[1]); F=[f for p in map(pathlib.Path,sys.argv[2:]) for f in(sorted(p.rglob('*.png')) if p.is_dir() else [p])]; n=0
    for f in F: m,a,e,b=R.score(flat(Image.open(f))); x=m>=SIM or e>=COPY; n+=x; print('TOO CLOSE' if x else 'ok       ',f'{m:.2f} {a} | identical {e:.0%} {b} | {f.name}')
    print(n,'of',len(F),'too close')
