"""Is a generated texture a copy of a practice picture?   python copycheck.py picture.png [--block]
Looks only at the drawn pixels (empty background never counts) and gives three separate numbers for the closest practice picture:
outline  share of the drawn area both pictures have in common (always 100% for a full block)
colour   share of the drawn pixels that have nearly the same colour in both
pattern  do the light and dark places fall together? 100% = exactly, 0 = no more than by chance. Catches recoloured copies
Shifted copies count too: items up to 2 pixels any way, blocks by any amount, because a block's texture wraps round.
One shape in many colours is normal within a family (Minecraft does it for wool, glass, planks and more), so the same drawing in a clearly
different colour is only pointed out when the practice picture shows another kind of thing. Same drawing, same colour is always a copy."""
import json,pathlib,re,sys,numpy as np
from PIL import Image
from data import held
NEAR=10       # colour difference (CIE Lab distance, close to what the eye sees) that still counts as nearly the same colour for one pixel
SAME=.95      # outlines this alike are the same shape
APART=9       # average colour change (same scale) that makes a sibling and not a copy. Minecraft's closest: gray and black terracotta, 9.5
PART=20       # the same when only a part changes colour, like the drink in a bottle
def rgba(im): return np.asarray(im.convert('RGBA')).astype(np.float32)
def light(a): return a[...,:3]@np.array([.299,.587,.114],np.float32)
def lab(a):
    c=a[...,:3]/255; c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92)@np.array([[.4124,.2126,.0193],[.3576,.7152,.1192],[.1805,.0722,.9505]])/np.array([.9505,1,1.089])
    f=np.where(c>.008856,np.cbrt(c),7.787*c+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def apart(a,p): return np.linalg.norm(lab(a)-lab(p),axis=-1)
def recoloured(a,p):
    """is p's drawing in a clearly different colour in a? Averages over many pixels, so noise does not count as a new colour"""
    m=(a[...,3]>=128)&(p[...,3]>=128); d=lab(a)-lab(p); far=m&(np.linalg.norm(d,axis=-1)>NEAR); size=lambda k: float(np.linalg.norm(d[k].mean(0)))
    return bool(m.any() and size(m)>=APART or far.sum()>=max(1,.15*m.sum()) and size(far)>=PART)
def kind(name):
    """what sort of thing a name means: 'cyan bricks' -> brick, 'jar of green slime' -> jar"""
    w=re.findall(r'[a-z]+',re.split(r',| (?:with|of|in|on|from|for) ',name.lower())[0]); w=w[-1] if w else ''
    return w[:-3]+'y' if w.endswith('ies') else w[:-1] if w.endswith('s') and not w.endswith('ss') else w
def move(a,dy,dx,wrap):
    a=np.roll(a,(dy,dx),(0,1))
    if not wrap:
        if dy: a[slice(0,dy) if dy>0 else slice(dy,None)]=0
        if dx: a[:,slice(0,dx) if dx>0 else slice(dx,None)]=0
    return a
def compare(a,p):
    """a, p: two pictures of the same size as float arrays -> numbers, and where they differ"""
    m,n=a[...,3]>=128,p[...,3]>=128; both=m&n; drawn=m|n; near=both&(apart(a,p)<=NEAR); t=max(1,int(drawn.sum())); pat=0.
    if both.sum()>4:
        x,y=light(a)[both],light(p)[both]; x=x-x.mean(); y=y-y.mean(); q=np.sqrt((x*x).sum()*(y*y).sum())
        if q>both.sum(): pat=float((x*y).sum()/q)   # two nearly flat pictures have no pattern to compare
    return dict(outline=float(both.sum()/t),colour=float(near.sum()/t),pattern=max(0.,pat),differs=drawn&~near)
def verdict(r,a,p,family):
    """copy: same drawing and colours. recolour: same drawing of another kind of thing, in new colours. sibling: same family, new colours, which is fine"""
    if r['outline']<SAME or r['pattern']<(.8 if r['colour']>=.4 else .85): return ''
    return 'copy' if not recoloured(a,p) else 'sibling' if family else 'recolour'
class Practice:
    def __init__(s,root='data',size=16,rows=None):
        # retired.jsonl: pictures no longer practised, but learned by the models up to round 5 or 6, so those can still copy them
        L=[json.loads(l) for f in('dataset','retired') if pathlib.Path(root,f+'.jsonl').exists() for l in open(f'{root}/{f}.jsonl')]
        s.rows=rows or [r for r in L if r['size']==size and not held(r) and pathlib.Path(root,r['file']).exists()]
        s.a=np.stack([rgba(Image.open(f"{root}/{r['file']}")) for r in s.rows]); s.f=np.fft.rfft2(s.parts(s.a),axes=(-2,-1)).astype(np.complex64)
    @staticmethod
    def parts(a):
        """mask, colours, squared colours and centred brightness, each empty outside the drawn area: from these every shift of every picture can be scored at once"""
        m=(a[...,3]>=128).astype(np.float32); c=a[...,:3]*m[...,None]; l=light(a); n=np.maximum(m.sum((-2,-1),keepdims=True),1); l=(l-(l*m).sum((-2,-1),keepdims=True)/n)*m; l=l/np.maximum(np.sqrt((l*l).sum((-2,-1),keepdims=True)),1e-3)
        return np.stack([m,c[...,0],c[...,1],c[...,2],(c*c).sum(-1),l],-3)
    def closest(s,im,block=False,name='',keep=24):
        """-> the practice picture most like this one: its row, the numbers above, the shift, and that picture as it lines up with this one. name: what this one is meant to show. Without it, every recolour counts as family"""
        a=rgba(im); k=a.shape[0]; g=np.fft.rfft2(s.parts(a)); X=lambda i,j: np.fft.irfft2(np.conj(s.f[:,i])*g[j],s=(k,k),axes=(-2,-1))
        both=np.maximum(X(0,0),1e-3); n=s.f[:,0,0,0].real[:,None,None]; iou=both/np.maximum(n+g[0,0,0].real-both,1); miss=np.sqrt(np.maximum((X(4,0)+X(0,4)-2*(X(1,1)+X(2,2)+X(3,3)))/both/3,0)); pat=X(5,5)
        if not block: far=np.minimum(np.arange(k),k-np.arange(k)); no=(far[:,None]>2)|(far[None]>2); iou[:,no]=0
        best=None
        for score in(iou**2/(1+miss/16),iou**2*np.maximum(pat,0)):
            flat=score.reshape(len(score),-1); w=flat.argmax(1); top=np.argsort(-flat[np.arange(len(w)),w],kind='stable')[:keep]
            for i in top:
                dy,dx=(int((d+k//2)%k-k//2) for d in divmod(int(w[i]),k)); p=move(s.a[i],dy,dx,block); r=compare(a,p); v=verdict(r,a,p,not name or kind(name)==kind(s.rows[i]['name'])); q=(('','recolour','sibling','copy').index(v),r['outline']+r['colour']+.4*r['pattern'],-abs(dy)-abs(dx))
                if best is None or q>best[0]: best=(q,dict(r,row=s.rows[i],shift=(dy,dx),verdict=v,picture=p))
        return best[1]
def words(r):
    """one plain line for a result"""
    n=lambda v:f'{100*v:.0f}%'; full=r['outline']>.999 and (r['picture'][...,3]>=128).all(); a=f"pattern {n(r['pattern'])} the same" if full else f"outline {n(r['outline'])} the same"
    t={'copy':'Probably a copy','recolour':'Same drawing as another thing, recoloured','sibling':'Same shape in a new colour','':'Closest practice picture'}[r['verdict']]; dy,dx=r['shift']; mv=[f'{abs(d)} {w}' for d,w in((dy,'down' if dy>0 else 'up'),(dx,'right' if dx>0 else 'left')) if d]
    return t,f"{a}, {n(r['colour'])} nearly the same colour"+(f", moved {' and '.join(mv)}" if mv and r['verdict'] else '')+(', colours only slightly changed' if r['verdict']=='copy' and r['colour']<.4 else '')
def marked(im,r):
    """the result dimmed, with every differing drawn pixel in orange"""
    a=rgba(im); o=np.zeros(a.shape,np.uint8); m=a[...,3]>=128; g=light(a)*.45+30; o[m,:3]=g[m][:,None]; o[...,3]=np.where(m,255,0); o[r['differs']]=(255,140,40,255); return Image.fromarray(o)
if __name__=='__main__':
    im=Image.open(sys.argv[1]); r=Practice(size=im.width).closest(im,'--block' in sys.argv); t,w=words(r); print(f"{t}: {r['row']['name']} ({r['row']['mod']}) | {w}")
