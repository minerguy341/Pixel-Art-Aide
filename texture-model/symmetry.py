"""Which symmetry does a picture have? Measured from its own outline, about the middle of the drawn part, for two uses:
  words(picture)   a caption that names it, so the model learns where each kind belongs and a prompt can ask for it ("symmetrical vase")
  maps(picture)    for train.py --symmetry: which pixel should answer to which, and how much that counts
Items only. A block fills its whole square, so its outline says nothing."""
import numpy as np
SIDES,ROUND,DIAG=.92,.92,.90   # smallest overlap of the outline with its mirrored or turned copy that counts as symmetrical
UNEVEN=.80                      # below this for every kind: uneven
WORD={'mirror':'symmetrical, left and right sides match','round':'round symmetry, the same from every side','diagonal':'symmetrical along its diagonal','uneven':'uneven, natural shape'}
def index(m,k):
    """for each pixel of a 16x16 (or any square) picture with outline m, the pixel that lands on it after k; -1 where that is outside the picture"""
    n=len(m); y,x=np.nonzero(m); sy,sx=y.min()+y.max(),x.min()+x.max(); Y,X=np.mgrid[:n,:n]
    if k=='mirror': v,u=Y,sx-X
    elif k=='half': v,u=sy-Y,sx-X
    else:
        d=(sx-sy)//2; e=(sx+sy)//2   # middle of the picture, rounded when its width and height differ by an odd number
        v,u={'quarter':(X-d,e+d-(Y+d)),'down':(X-d,Y+d),'up':(e-X,e-Y)}[k]
        if k=='quarter': v,u=X-d,sx-d-Y if (sx-sy)%2==0 else e-Y
    i=v*n+u; i[(v<0)|(v>=n)|(u<0)|(u>=n)]=-1; return i
def overlap(m,k):
    i=index(m,k); c=np.where(i<0,False,m.ravel()[i]); return float((m&c).sum()/(m|c).sum())
def measure(a):
    """a: RGBA uint8 -> (kind or None, {copy: overlap})"""
    m=a[...,3]>127
    if not m.any() or m.mean()>.97: return None,{}
    s={k:overlap(m,k) for k in('mirror','half','quarter','down','up')}
    if min(s['quarter'],s['half'])>=ROUND: return 'round',s
    if s['mirror']>=SIDES: return 'mirror',s
    if max(s['down'],s['up'])>=DIAG: return 'diagonal',s
    return ('uneven' if max(s['mirror'],s['down'],s['up'],s['half'])<UNEVEN else None),s
def words(a): k,_=measure(a); return WORD.get(k)
def maps(a):
    """[(index map, weight)], weights add up to 1, empty for uneven pictures"""
    k,s=measure(a); K={'round':[x for x in('quarter','half','mirror') if s.get(x,0)>=ROUND],'mirror':['mirror'],'diagonal':[max(('down','up'),key=lambda x:s.get(x,0))]}.get(k,[])
    return [(index(a[...,3]>127,x),1/len(K)) for x in K]
