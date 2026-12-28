"""Original (CC0) log textures, face by face: bark, cut end, stripped side, stripped end. One tree's four faces share its colours.
usage: from blocks_wood import textures   (or: python blocks_wood.py OUT_FOLDER to write them as PNGs)
Drawn as index maps into short dark-to-light palettes. Three bark, core and stripped tiles are hand-drawn (data/blocks_src/wood_*.pxg)."""
import colorsys,pathlib,sys,zlib
from functools import partial as on
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent))
from aide.grid import load_pxg
N=16; Y,X=np.mgrid[:N,:N]
rng=lambda s:np.random.default_rng(zlib.crc32(s.encode()))
def pal(d,m,l,n=6,turn=.03):
    """n colours through hand-picked dark, middle and light anchors; shadows turn a little towards red/purple and lights towards yellow"""
    t=np.linspace(0,2,n)[:,None]; d,m,l=[np.array(c,float) for c in(d,m,l)]; o=np.where(t<1,d+(m-d)*t,m+(l-m)*(t-1)); q=[]
    for c,k in zip(o,t[:,0]): h,L,s=colorsys.rgb_to_hls(*c/255); q.append(colorsys.hls_to_rgb((h+turn*(k/2-.6))%1,L,s))
    return np.array(q)*255

# ---------- small tools ----------
def tidy(a,keep=None):
    """a pixel with no neighbour within one step of it is a stray: give it the middle value of its neighbours"""
    a=a.copy(); nb=np.stack([np.roll(a,s,ax) for ax in(0,1) for s in(1,-1)]); bad=(abs(nb-a)>1).all(0)
    if keep is not None: bad&=~keep
    a[bad]=np.sort(nb,0)[1:3].mean(0).round().astype(int)[bad]; return a
def runs(r,lo,hi,vals,p=None):
    """16 values in a loop, held for lo..hi pixels at a time"""
    while 1:
        L=[]
        while sum(L)<N: L.append(int(r.integers(lo,hi+1)))
        L[-1]-=sum(L)-N
        if L[-1]>=lo or L[-1]==0: break
    v=[int(q) for q in r.choice(vals,len(L),p=p)]; return np.roll(np.repeat(v,L),int(r.integers(N)))
def walk(r,turns,amp=1):
    """a path x(y) that wanders sideways in steps of one and comes back to where it started"""
    while 1:
        s=np.zeros(N,int); at=np.sort(r.choice(N//2,turns*2,replace=False))*2+int(r.integers(2)); s[at%N]=r.permutation([1,-1]*turns); c=np.cumsum(s); c-=int(np.median(c))
        if np.ptp(c)<=amp+1: return c
def smooth1(r,k):
    """loop of 16 smooth random values, 0..1"""
    g=r.random(k); t=np.arange(N)*k/N; i=t.astype(int); f=t-i; f=f*f*(3-2*f); v=g[i]*(1-f)+g[(i+1)%k]*f; return (v-v.min())/max(1e-6,np.ptp(v))
def flow(r,a,amp=1):
    """let upright strands drift sideways and back; neighbours drift at slightly different heights, so no sideways line shows"""
    w=walk(r,1,amp); ph=np.round(smooth1(r,4)*7).astype(int); return a[Y,(X-w[(Y+ph[X])%N])%N]

# ---------- bark: index 0 deepest crack .. 5 brightest ridge ----------
def furrowed(r,gaps=(3,4,3,4,2),turns=2,amp=1,checks=3,hold=(4,8),deep=.75,streaks=.25):
    """upright ridges between dark furrows that wander, meet and part; short cracks cut the ridges into uneven lengths"""
    x0=np.cumsum((0,)+tuple(gaps))[:-1]+int(r.integers(N)); P=[(x+walk(r,turns,amp))%N for x in x0]; own,pos,wid=np.zeros((3,N,N),int)
    for y in range(N):
        cur=sorted((int(p[y]),k) for k,p in enumerate(P))
        for i,(c,k) in enumerate(cur):
            w=(cur[(i+1)%len(cur)][0]-c)%N or N
            for q in range(1,w): own[y,(c+q)%N]=k; pos[y,(c+q)%N]=q; wid[y,(c+q)%N]=w-1
    T=np.stack([runs(r,*hold,[-1,0,0,1]) for _ in P]); a=3+T[own,Y]; a+=(pos==1)&(wid>1); a-=(pos==wid)&(wid>1)
    a+=np.stack([runs(r,4,8,[0,1],p=[1-streaks,streaks]) for _ in range(N)],1); a=np.clip(a,2,5)
    for k in r.permutation(len(P))[:checks]:  # a crack leaves the furrow and slants down across the ridge
        y=int(r.integers(N)); x=int(P[k][y])
        for q in range(1,int(r.integers(2,4))): a[(y+q//2)%N,(x+q)%N]=1
    for p in P: a[np.arange(N),p]=runs(r,3,6,[0,1],p=[deep,1-deep])
    return tidy(a)
def fibrous(r,cols=(2,4,3,1,3,4,2,3,1,4,3,2,4,1,3,3),hold=(5,11),cracks=3,sway=1,bright=5):
    """long stringy strands: columns of close tones, each broken at its own height, swaying together, with a few deep splits"""
    c=np.roll(cols,int(r.integers(N)))[::int(r.choice([1,-1]))]; a=np.stack([c[x]+runs(r,*hold,[-1,0,0,1]) for x in range(N)],1); a=np.clip(a,1,bright)
    for k in range(cracks):
        x=int(r.integers(N//cracks))+k*(N//cracks); y0=int(r.integers(N)); n=int(r.integers(7,13))
        for y in range(n): a[(y0+y)%N,x]=0; a[(y0+y)%N,(x+1)%N]=max(a[(y0+y)%N,(x+1)%N],3)
    return tidy(flow(r,a) if sway else a)
def plated(r,cols=4,rows=3,seam=1,flakes=4,tones=(2,3,3,4)):
    """tall scaly plates with dark cracks between; upright cracks are deep, sideways ones thin and broken"""
    w=N/cols; P=np.array([[(j+(.5*(i%2))+.5*r.random())*N/rows,(i+.25+.5*r.random())*w] for i in range(cols) for j in range(rows)])
    d=abs(np.stack([Y,X],-1)[:,:,None]+.5-P); d=np.minimum(d,N-d); D=np.sqrt((d[...,0]*.55)**2+d[...,1]**2); k=D.argmin(-1)
    tone=r.permutation(np.resize(tones,len(P))); a=tone[k]
    left=np.roll(k,1,1)!=k; right=np.roll(k,-1,1)!=k; up=np.roll(k,1,0)!=k
    a=a+left*1; a=np.where(up&~left,a+1,a); a=np.clip(a,2,5)
    flat=np.stack([runs(r,2,4,[0,1]) for _ in range(N)],0)
    a=np.where(up&(flat==0),seam,a); a=np.where(right,0,a)
    for _ in range(flakes):
        y,x=r.integers(N,size=2); h=int(r.integers(2,4))
        for q in range(h):
            if a[(y+q)%N,x]>1: a[(y+q)%N,x]=6
    return tidy(a,keep=a==6)
def netted(r,k=2,slope=1,wob=1,fill=(2,5)):
    """criss-crossing ridges: two sets of slanting furrows leave long diamond-shaped islands"""
    a=np.full((N,N),3); per=N//k; o=int(r.integers(N)); w=walk(r,2,1)*wob
    u=(X*2+Y*slope+o+w[Y])%(per*2); v=(X*2-Y*slope+o+np.roll(w,5)[Y])%(per*2)
    f1=u<2; f2=v<2; T=np.stack([runs(r,3,6,[-1,0,0,1]) for _ in range(N)],1); a=np.clip(a+T,*fill)
    lit=(np.roll(f1|f2,1,1))&~(f1|f2); a[lit]=np.minimum(a[lit]+1,5); br=np.stack([runs(r,3,5,[0,0,1]) for _ in range(N)],1)
    a=np.where(f1,br,a); a=np.where(f2&~f1,1+br,a); return tidy(a)
def lenticels(r,marks=8,ln=(2,5),dark=3,sheen=(2,3,3,2,2,3,4,3)):
    """smooth skin with upright satin shading, short pale sideways dashes and a few dark ones (cherry). palette 6 = dash, 5 = faint dash"""
    c=np.repeat(np.roll(sheen,int(r.integers(8))),2); a=np.stack([np.clip(c[x]+runs(r,5,10,[-1,0,0,0]),1,4) for x in range(N)],1); used=np.zeros((N,N),bool); n=0
    for _ in range(400):
        if n==marks+dark: break
        y,x,w=int(r.integers(N)),int(r.integers(N)),int(r.integers(ln[0],ln[1]+1)); xs=(x+np.arange(w))%N; pad=(x-1+np.arange(w+2))%N
        if used[np.ix_([(y+q)%N for q in range(-1,2)],pad)].any(): continue
        a[y,xs]=1 if n<dark else 6 if w>2 else 5; used[y,pad]=True; n+=1
        if n>dark and w>3: a[y,xs[[0,-1]]]=5
    return a
def birch(r,eyes=2,dashes=8,peel=0,streak=.5,splits=0):
    """palette 0 black mark,1 dark grey,2 mid grey,3 soft shade,4 pale,5 white,6 tan where the skin peels"""
    a=np.full((N,N),5)
    for y in range(N):
        s=runs(r,3,7,[0,1],p=[1-streak*.6,streak*.6]); a[y]=np.where(s==1,4,5)
    used=np.zeros((N,N),bool)
    def free(y,x,h,w): return not used[np.ix_([(y+q)%N for q in range(-1,h+1)],[(x+q)%N for q in range(-1,w+1)])].any()
    def take(y,x,h,w): used[np.ix_([(y+q)%N for q in range(h)],[(x+q)%N for q in range(w)])]=True
    def put(y,x,rows):
        for i,l in enumerate(rows):
            for j,ch in enumerate(l):
                if ch!='.': a[(y+i)%N,(x+j)%N]=int(ch)
    E=[['.2112.','200012','.2102.'],['.20012','21000.','..12..'],['2101..','.20012','...12.'],['..12..','.10002','200012','.2332.'],['.21002.','2000012','.32123.']]
    def scatter(shapes,count):
        n=0
        for _ in range(500):
            if n==count: return
            s=shapes[int(r.integers(len(shapes)))]; h,w=len(s),len(s[0]); y,x=int(r.integers(N)),int(r.integers(N))
            if r.random()<.5: s=[l[::-1] for l in s]
            if free(y,x,h,w): put(y,x,s); take(y,x,h,w); n+=1
    scatter([['..2.','.12.','.02.','.01.','201.','2002','1002','.01.','.02.','.12.'],['.2..','.12.','.10.','200.','.002','.10.','.20.','..12']],splits); scatter(E,eyes)
    scatter([['66663','.3666'],['.6666','3666.'],['6663.','.36666']],peel)
    scatter([['2112'],['112'],['21112'],['233'],['3223'],['12'],['332']],dashes); return a
def ringscar(r,edges=(0,5,11),slope=(5,4,3,3,3,3,2)):
    """palm trunk: ragged rings left by fallen leaves. each ring has a bright lip, and upright fibres hang from it down to the dark scar below"""
    E=[(e+walk(r,2,1))%N for e in edges]; a=np.zeros((N,N),int); g=np.stack([runs(r,2,6,[0,0,1]) for _ in E]); c=np.stack([np.roll([1,0,-1,0,1,0,0,-1,1,0,-1,0,0,1,-1,0],int(r.integers(N))) for _ in E])
    for x in range(N):
        ys=sorted((int(p[x]),i) for i,p in enumerate(E))
        for j,(y,i) in enumerate(ys):
            h=(ys[(j+1)%len(ys)][0]-y)%N or N; a[y,x]=g[i][x]
            for q in range(1,h): a[(y+q)%N,x]=np.clip(slope[min(q-1,6)]+c[i][x],1,5)
    return a
def boots(r,k=2):
    """palm trunk clad in old leaf bases: overlapping pointed scales in a diagonal lattice"""
    a=np.zeros((N,N),int); W,H=16//k,8; f=np.stack([runs(r,3,6,[0,0,1]) for _ in range(N)],1)
    for row in(1,0):
        for i in range(2):
            for j in range(k):
                y0,x0=i*H+row*(H//2)+int(r.integers(2)),j*W+row*(W//2)
                for h in range(H):
                    half=min(h+1,W/2,(H-h)*1.6)
                    for x in range(-W//2,W//2):
                        if abs(x+.5)<half: q=((y0+h)%N,(x0+x)%N); a[q]=max(1,5-(h+1)//2-(x>0)+f[q]*(h>1)) if abs(x+.5)<half-1 else 1
    return a
def mossy(a,r,n=3,pal0=6):
    """soft green patches growing down the bark; keeps the dark cracks"""
    a=a.copy()
    for _ in range(n):
        y,x=r.integers(N,size=2); h,w=int(r.integers(4,7)),int(r.integers(2,4))
        for i in range(h):
            for j in range(w):
                if (i in(0,h-1) and j in(0,w-1)): continue
                q=((y+i)%N,(x+j)%N)
                if a[q]>1: a[q]=pal0+(a[q]>3)
    return a

# ---------- stripped side: index 1 .. 6 of the wood palette, close tones, grain upright ----------
def straight(r,mid=4,bands=5,lines=3,hold=(5,11),wave=0,length=(7,13),fine=1.):
    """fine upright grain: soft wide bands, strands that start and stop, and a few thin darker lines"""
    b=mid-1.1+smooth1(r,bands)*2+fine*(np.resize([0,.55,-.35,.3,-.5,.15,.6,-.2],N)); a=np.stack([np.round(b[x]+.5*runs(r,*hold,[-1,0,0,1])).astype(int) for x in range(N)],1); a=np.clip(a,2,6)
    for x in (np.arange(lines)*N//max(lines,1)+r.integers(0,4,lines)+int(r.integers(N)))%N:
        y0,n=int(r.integers(N)),int(r.integers(*length))
        for q in range(n): a[(y0+q)%N,x]=min(a[(y0+q)%N,x],2 if q<2 or q>n-3 else 1)
    return tidy(flow(r,a) if wave else a)
KNOT={'small':['.3.','323','213','323','.3.'],'round':['..33.','.3223','32112','32012','.3123','..33.'],'long':['.3.','.23','212','201','311','32.','.3.']}
def knotty(r,mid=4,ky=7,kx=8,shape='small',**k):
    """straight grain that swells around one knot"""
    a=straight(r,mid,**k); K=KNOT[shape]; h,w=len(K),len(K[0]); dy=(Y-ky+8)%N-8; dx=(X-kx+8)%N-8; push=np.sign(dx)*((abs(dy)<=h//2)&(abs(dx)>w//2))
    a=a[Y,(X-push)%N]; side=(abs(dy)<=h//2-1)&((dx==w//2+1)|(dx==-(w//2)-1)); a[side]=np.minimum(a[side],3)
    for i,l in enumerate(K):
        for j,ch in enumerate(l):
            if ch!='.': a[(ky-h//2+i)%N,(kx-w//2+j)%N]=int(ch)
    return a

# ---------- cut end ----------
def field(p=2.,heart=(0,0),wob=0.,lobes=3):
    """ring radius of every pixel: rings are round (p=2) or squarish (p=5) and slide from the block's middle towards an off-centre heart"""
    x,y=X-7.5,Y-7.5; d=np.full((N,N),99.)
    for t in np.linspace(.2,13,520):
        s=max(0,1-t/8.5); u,v=x-heart[0]*s,y-heart[1]*s; q=(abs(u)**p+abs(v)**p)**(1/p); m=(q<=t*(1+wob*np.sin(lobes*np.arctan2(v,u))))&(d>90); d[m]=t
    return d
def edge(m):
    """the outermost pixels of a filled shape"""
    q=np.pad(m,1,constant_values=False); return m&~(q[:-2,1:-1]&q[2:,1:-1]&q[1:-1,:-2]&q[1:-1,2:])
def rings(r,d,R,heart=(0,0),heartwood=0,hi=5,lo=1):
    """dark late-wood line at the outside of each year, pale early wood inside it; long arcs change tone a little; the pith is a small solid spot.
    heartwood=(radius, steps): the old inner wood is darker"""
    th=((np.arctan2(Y-7.5,X-7.5)/np.pi+1)*8).astype(int)%N; a=np.full((N,N),hi-1)
    for q in sorted(R,reverse=True):
        m=d<=q; tone=runs(r,4,8,[-1,0,0]); a[m]=(hi+tone[th])[m]; l=edge(m); br=runs(r,4,8,[0,0,1]); a[l]=(lo+br[th])[l]
    if heartwood: a=np.where((d<=heartwood[0])&(a>lo+1),np.maximum(a-heartwood[1],lo+1),a)
    m=np.argwhere(d<=min(R)); (y0,x0),(y1,x1)=m.min(0)+2,m.max(0)-2; h,w=[(2,2),(2,3),(3,2)][int(r.integers(3)) if min(y1-y0,x1-x0)>3 else 0]  # room for the pith: one pale pixel all round
    h,w=max(1,min(h,y1-y0+1)),max(1,min(w,x1-x0+1)); y,x=(y0+y1-h+1+(heart[1]>0))//2,(x0+x1-w+1+(heart[0]>0))//2; a[y:y+h,x:x+w]=lo; a[y+int(r.integers(2))*(h-1),x+int(r.integers(2))*(w-1)]=lo+1
    return a
def split(a,cx,cy,ang,r0,r1):
    """a drying crack on a straight line out from the heart"""
    for t in np.arange(r0,r1,.25):
        x,y=int(round(cx+t*np.cos(ang))),int(round(cy+t*np.sin(ang)))
        if 1<=x<=14 and 1<=y<=14: a[y,x]=7
    return a

# ---------- one tree = four faces ----------
def end(key,wood,c,bark=None):
    """cut end. bark: (palette, index map, lowest, highest rim tone) or None once the bark is peeled off"""
    c=dict(c); R=c.pop('R'); hw=c.pop('heartwood',0); corner=c.pop('corner',1); cracks=c.pop('cracks',()); sap=c.pop('sap',0); lo,hi=c.pop('lo',1),c.pop('hi',5); thick=c.pop('thick',0); hx,hy=c.get('heart',(0,0)); r=rng(key+'c'); d=field(**c)
    a=rings(r,d,[q*(1 if bark else 1.05) for q in R],(hx,hy),hw,hi=hi,lo=lo); q=np.minimum(X,15-X),np.minimum(Y,15-Y); rim=(np.minimum(*q)==0)|(q[0]+q[1]<=corner)
    if bark and thick: l,u,rt,dn=thick; t=(X<l)|(Y<u)|(X>15-rt)|(Y>15-dn); u,v=np.minimum(X-l,15-rt-X),np.minimum(Y-u,15-dn-Y); rim=t|(u+v<=corner-2)
    if sap: q=np.pad(rim,1,constant_values=True); a[(q[:-2,1:-1]|q[2:,1:-1]|q[1:-1,:-2]|q[1:-1,2:])&~rim]=sap
    for t in cracks: a=split(a,7.5+hx,7.5+hy,*t)
    o=wood[a]
    if bark:  # the rim is this tree's own bark seen from above
        P,b,l,h=bark; e=b.copy(); e[1:-1,:3]=b[8:11,1:-1].T; e[1:-1,13:]=b[8:11,1:-1].T[::-1]; o[rim]=P[np.clip(e,l,h)][rim]
    else:  # no bark: the edge is the outermost year, worn a little darker
        e=runs(r,3,6,[1,2,2]),runs(r,3,6,[2,2,3]); e=np.where((Y==0)|(X==15),e[1][(X+Y)%N],e[0][(X-Y)%N]); inner=(np.minimum(np.minimum(X,15-X),np.minimum(Y,15-Y))>0); o[rim]=wood[np.where(inner,1,e)][rim]
    return o
def tree(key,bark,wood,b,c,s,rim=(0,4)):
    """bark, wood: palettes. b, s: rng -> index map of the bark and the stripped side. c: cut-end settings (field() plus R, cracks, corner, ...)"""
    i=b(rng(key+'b')); return bark[i],end(key,wood,c,(bark,i,*rim)),wood[s(rng(key+'s'))],end(key,wood,c)
def hand(sp):
    """the hand-drawn set; its stripped end is the same cut end with the bark rim swapped for the outermost year"""
    G={f:load_pxg(HERE/f'data/blocks_src/wood_{sp}_{f}_1.pxg') for f in('bark','core','stripped')}; px=lambda p,f=lambda k,y,x:k:np.array([[p.palette[f(k,y,x)][:3] for x,k in enumerate(l)] for y,l in enumerate(p.rows)],float)
    rim=set('wvutsk') if sp=='birch' else set('ABCDE'); peel=lambda k,y,x:k if k not in rim else 'r' if ((x-y)//4)%3==0 or 0<y<15 and 0<x<15 else 'm'
    return px(G['bark']),px(G['core']),px(G['stripped']),px(G['core'],peel)
def moss(f,n=3,**k): return lambda r:mossy(f(r,**k),r,n)

# species: colour words (bark, wood), wood anchors (dark, middle, light), then one entry per tree
SP=dict(
 oak=dict(colour=('brown', 'tan'),wood=((122,88,48),(186,150,98),(220,192,140)),trees=[None,
  dict(tint='grey brown',bark=((52,46,38),(108,94,76),(150,136,114)),b=on(furrowed,gaps=(5,4,7),amp=2,turns=3),part='broad ridges between wandering furrows',c=dict(R=(8.8,6,3.4),heart=(1.5,-1),corner=4),s=on(straight)),
  dict(bark=((64,44,24),(122,92,56),(164,132,86)),b=on(furrowed,gaps=(2,3,2,3,3,3),turns=1),part='narrow upright ridges and dark furrows',c=dict(R=(6.6,4,),heart=(1,1.5),p=4.5,thick=(1,2,1,1)),s=on(straight,lines=5,length=(5,10))),
  dict(bark=((58,42,28),(114,86,58),(154,122,86)),b=on(netted),part='slanting furrows that cross in a net',c=dict(R=(8.8,6.2,3.6),heart=(-1.5,1),wob=.05,lobes=3,corner=2,cracks=[(-.7,3.6,9)]),s=on(knotty,shape='long',kx=5,ky=9)),
  dict(tint='dark brown',bark=((40,28,20),(88,62,42),(128,96,66)),b=on(furrowed,checks=6),part='deep dark furrows',c=dict(R=(8.6,6.2,3.4),heart=(-1,-2),p=2.3,heartwood=(6.2,2),corner=4),s=on(straight,wave=1)),
  dict(bark=((50,38,26),(112,90,62),(156,130,94)),b=on(furrowed,gaps=(4,3,5,4),turns=2,amp=2,hold=(5,9),checks=6),part='long cracked ridges of thick bark',c=dict(R=(9.6,7,4.2),heart=(2,1.5),sap=3,cracks=[(2.7,5,10)]),s=on(straight,bands=3,lines=2,length=(9,14)))]),
 birch=dict(colour=('white', 'pale cream'),wood=((160,126,78),(214,190,142),(240,224,186)),trees=[None,
  dict(bark='birch',b=on(birch,eyes=1,dashes=12),part='many short dark dashes on pale bark',c=dict(R=(8.6,6,3.2),heart=(-1,1),corner=3),s=on(straight,lines=2)),
  dict(tint='cream white',bark='cream',b=on(birch,eyes=3,dashes=5),part='black branch scars on pale bark',c=dict(R=(6.8,3.8),heart=(1.5,1.5),p=5),s=on(straight,lines=0,bands=4)),
  dict(tint='silver grey',bark='silver',b=on(birch,eyes=2,dashes=9,streak=.9),part='dark sideways dashes on silver bark',c=dict(R=(7,4.4,),heart=(0,-1.5),p=2.5,corner=2,sap=3),s=on(straight,wave=1,lines=2)),
  dict(tint='pinkish white',bark='pink',b=on(birch,eyes=1,dashes=7,peel=3),part='papery bark peeling in thin strips',c=dict(R=(9.2,6.8,4),heart=(-2,-1),cracks=[(.6,4.4,10)]),s=on(knotty,shape='small',kx=10,ky=5,lines=2)),
  dict(bark='birch',b=on(birch,eyes=1,dashes=6,splits=2),part='black splits and dashes on white bark',c=dict(R=(6.6,3.4),heart=(1,-1),wob=.08,lobes=4,sap=3,corner=2),s=on(straight,bands=3,lines=4,length=(4,8)))]),
 pine=dict(colour=('orange brown', 'light orange'),wood=((166,108,54),(222,180,118),(244,216,162)),trees=[None,
  dict(bark=((66,46,38),(136,98,76),(180,138,108),(210,146,98)),b=on(plated),part='scaly plates with orange flakes',c=dict(R=(8.6,6.2,3.4),heart=(1,1),corner=4,cracks=[(-2.4,4.4,9)]),s=on(straight,lines=4,length=(9,14))),
  dict(bark=((58,42,36),(126,96,76),(166,134,108),(196,138,94)),b=on(plated,cols=4,rows=2,flakes=5,tones=(3,3,4)),part='tall plates with dark cracks between',c=dict(R=(6.6,3.6),heart=(-1,1.5),p=5,thick=(1,1,2,1)),s=on(knotty,shape='round',kx=6,ky=8,lines=4)),
  dict(tint='reddish brown',bark=((64,42,34),(140,94,70),(178,130,98),(208,148,100)),b=on(plated,cols=4,rows=2,flakes=8,tones=(2,3,4)),part='reddish plates with orange flakes',c=dict(R=(8.6,6.2,3.6),heart=(-1.5,1.5),corner=3,thick=(1,2,2,1)),s=on(straight,lines=3,wave=1,length=(9,14))),
  dict(tint='grey',bark=((62,50,46),(124,108,98),(168,150,136),(190,138,100)),b=on(plated,cols=5,rows=2,flakes=6,tones=(2,3,4)),part='narrow grey plates with orange flakes',c=dict(R=(8.8,6.3,3.3),heart=(1,1.5),wob=.06,lobes=4,corner=4,cracks=[(-1.9,4.2,9)]),s=on(straight,bands=7,lines=3)),
  dict(bark=((74,48,34),(150,104,70),(194,146,102)),b=on(furrowed,gaps=(4,5,3,4),amp=2,turns=2,checks=5),part='thick orange ridges with dark furrows',c=dict(R=(7,4.2),heart=(-1.5,-1),wob=.06,lobes=5,p=2.4,corner=2,cracks=[(2.2,3,8),(-.3,5,9)]),s=on(straight,bands=4,lines=4,length=(12,16)))]),
 spruce=dict(colour=('dark brown', 'brown'),wood=((84,58,34),(138,104,66),(172,138,96)),trees=[
  dict(bark=((40,28,20),(82,58,40),(116,86,60)),b=on(plated,cols=5,rows=3,flakes=0,tones=(3,3,4)),part='small dark scaly plates',c=dict(R=(8.4,5.8,3.2),heart=(-1,-1.5),corner=3),s=on(straight,lines=4)),
  dict(bark=((46,30,20),(92,62,40),(126,90,60)),b=on(furrowed,gaps=(3,2,3,3,2,3),turns=1,checks=4),part='narrow ridges and dark furrows',c=dict(R=(6.6,3.8),heart=(2,1),p=4),s=on(knotty,shape='long',kx=10,ky=6))]),
 **{'dark oak':dict(colour=('very dark brown','dark brown'),wood=((44,28,16),(80,54,32),(108,78,50)),trees=[
  dict(bark=((24,18,14),(56,42,30),(86,68,50)),b=on(furrowed,gaps=(4,5,3,4),amp=2,turns=2),part='heavy dark ridges with deep furrows',c=dict(R=(6.8,4.6),heart=(1,1),p=3.5),s=on(straight)),
  dict(bark=((28,20,14),(64,46,30),(94,70,46)),b=on(fibrous),part='long dark strands of bark',c=dict(R=(9,6.2,3.2),heart=(-1.5,.5),corner=4),s=on(straight,lines=5,bands=3))])},
 jungle=dict(colour=('olive brown', 'pinkish tan'),wood=((130,86,56),(178,130,94),(208,166,126)),trees=[
  dict(bark=((58,48,26),(104,88,50),(140,122,76),(84,100,42),(112,128,58)),b=moss(furrowed,gaps=(5,4,7),amp=2,turns=2),part='smooth bark with green moss patches',c=dict(R=(8.6,5.6,3.2),heart=(1,1.5),corner=3),s=on(straight,lines=2)),
  dict(bark=((52,46,28),(96,84,52),(132,118,78),(78,96,44),(106,122,60)),b=moss(fibrous,n=4),part='long strands of bark with green moss',c=dict(R=(6.8,3.6),heart=(-1.5,-1),p=5,heartwood=(3.6,1),thick=(1,1,2,1),corner=2),s=on(straight,wave=1))]),
 acacia=dict(colour=('grey', 'orange'),wood=((132,60,30),(188,102,58),(216,138,88)),trees=[
  dict(bark=((58,54,50),(108,102,94),(148,142,130)),b=on(netted),part='grey bark with slanting furrows',c=dict(R=(7,4.6),heart=(-1,1),p=3,cracks=[(-.9,3.4,9)]),s=on(straight)),
  dict(bark=((66,58,50),(118,106,92),(156,144,126)),b=on(furrowed,gaps=(4,5,7),amp=2,turns=2,checks=5),part='grey bark with long wandering cracks',c=dict(R=(8.8,6,3.4),heart=(1.5,0),corner=4,sap=3),s=on(straight,lines=4,length=(9,14)))]),
 maple=dict(colour=('grey brown', 'light orange brown'),wood=((146,94,50),(206,158,106),(234,198,150)),trees=[
  dict(bark=((52,46,42),(102,92,82),(144,132,116)),b=on(furrowed,gaps=(4,3,5,4),turns=1,hold=(6,11),checks=2),part='long grey ridges with lifted edges',c=dict(R=(8.6,6.4,3.8),heart=(1,-2),p=2.3,corner=5),s=on(straight,lines=2,bands=4)),
  dict(bark=((60,50,40),(116,98,78),(158,140,114)),b=on(furrowed,gaps=(3,4,4,5),turns=2,hold=(5,9),checks=3,streaks=.35),part='shaggy grey brown ridges',c=dict(R=(8.6,6.2,3.6),heart=(-1.5,1.5),corner=3,heartwood=(4,1),sap=3),s=on(knotty,shape='small',kx=5,ky=10,lines=2))]),
 willow=dict(colour=('olive brown', 'pale olive'),wood=((112,100,62),(162,150,104),(194,184,140)),trees=[
  dict(bark=((42,38,28),(94,86,62),(136,128,96)),b=on(netted),part='rough slanting ridges',c=dict(R=(6.8,3.8),heart=(1.5,1),wob=.07,corner=2),s=on(straight,wave=1)),
  dict(bark=((50,44,32),(102,92,66),(140,130,98)),b=on(furrowed,gaps=(3,5,4,4),amp=3,turns=3,checks=4),part='thick twisting ridges and dark furrows',c=dict(R=(8.6,5.4,3),heart=(0,-1),corner=4,sap=3),s=on(straight,bands=3,lines=3))]),
 redwood=dict(colour=('red brown', 'red brown'),wood=((104,44,32),(156,82,58),(188,116,86)),trees=[
  dict(bark=((62,26,18),(120,58,38),(160,88,60)),b=on(fibrous),part='long stringy red bark',c=dict(R=(9.2,6.8,4.4),heart=(1,1),corner=3),s=on(straight,lines=4,length=(9,14))),
  dict(bark=((58,26,20),(112,54,38),(150,84,60)),b=on(furrowed,gaps=(5,6,5),amp=1,turns=1,hold=(7,12),streaks=.4,checks=2),part='thick red ridges with deep furrows',c=dict(R=(6.6,3.4),heart=(-1.5,0),p=4.5),s=on(straight,bands=3))]),
 cherry=dict(colour=('dark red', 'salmon pink'),wood=((136,66,54),(196,122,100),(228,166,140)),trees=[
  dict(bark=((50,26,28),(94,54,50),(122,76,68),(162,118,100)),b=on(lenticels),part='smooth dark bark with pale sideways dashes',c=dict(R=(8.6,6.2,3.6),heart=(-1.5,1),p=2.2,corner=4,heartwood=(6.2,1)),s=on(straight,lines=2)),
  dict(bark=((58,34,32),(106,66,58),(136,92,80),(176,134,114)),b=on(lenticels,marks=11,ln=(2,4),dark=4),part='shiny red bark with short pale dashes',c=dict(R=(6.8,4.2),heart=(1.5,-1),p=3.5,corner=2,sap=2,cracks=[(2.3,4,9)]),s=on(straight,wave=1,lines=2))]),
 palm=dict(colour=('tan', 'golden tan'),wood=((158,114,66),(206,166,112),(230,198,148)),trees=[
  dict(bark=((88,68,46),(150,124,88),(190,166,124)),b=on(ringscar),part='rings left by fallen leaves',c=dict(R=(7,4.2),heart=(.5,1),wob=.05,lobes=5,corner=2),s=on(straight,lines=6,length=(3,6))),
  dict(bark=((80,60,40),(142,114,78),(182,154,110)),b=on(boots),part='overlapping old leaf bases',c=dict(R=(6.7,4.2),heart=(-1.5,1),p=4,corner=2,thick=(1,1,1,2)),s=on(straight,lines=5,length=(4,8),bands=4))]))
BIRCH=dict(birch=[(42,40,38),(84,80,76),(138,132,124),(196,192,182),(220,217,207),(238,236,228),(214,184,148)],cream=[(52,42,34),(96,82,68),(150,134,114),(204,192,168),(226,216,194),(242,236,218),(214,180,140)],
 silver=[(38,40,44),(78,82,86),(126,130,132),(176,180,180),(202,206,204),(224,228,226),(206,184,158)],pink=[(58,42,40),(104,84,78),(156,134,124),(210,188,174),(230,212,198),(244,232,220),(210,160,122)])
WHY=dict(bark='the bark splits and marks as the trunk grows',core='each ring is one year of growth',stripped='the bark has been peeled off',**{'stripped core':'each ring is one year of growth'})
def textures():
    for sp,S in SP.items():
        wood=pal(*S['wood'],7); wood=np.vstack([wood,wood[:1]*.62])  # last colour: the inside of a crack
        for v,t in enumerate(S['trees']):
            if t is None: px=hand(sp); part='dark sideways dashes on white bark' if sp=='birch' else 'tall plates and orange flakes' if sp=='pine' else 'deep upright furrows'; crack=sp!='birch'; knot=sp=='pine'
            else:
                b=t['bark']; b=np.array(BIRCH[b],float) if isinstance(b,str) else np.vstack([pal(*b[:3])]+[np.array([q],float) for q in b[3:]]); part=t['part']; w=np.clip(wood+rng(sp+str(v)+'w').integers(-6,7)*np.array([1,.9,.7]),0,255)
                px=tree(sp+str(v),b,w,t['b'],t['c'],t['s'],t.get('rim',(0,5) if sp=='birch' else (0,4))); crack=bool(t['c'].get('cracks')); knot=t['s'].func is knotty
            for face,a in zip(('bark','core','stripped','stripped core'),px):
                name=('stripped ' if 'stripped' in face else '')+f'{sp} log'+(', top face' if 'core' in face else '')
                p={'bark':part,'core':'growth rings with a thin bark rim'+' and a drying crack'*crack,'stripped':'fine straight grain'+' around a knot'*knot,'stripped core':'growth rings and no bark'+', with a drying crack'*crack}[face]
                yield dict(name=name,px=np.clip(a,0,255).round().astype(np.uint8),tile=True,material=sp,face=face,colour=(t or {}).get('tint',S['colour'][0]) if face=='bark' else S['colour'][1],part=p,why=WHY[face],variant=v,drawn='hand' if t is None and face!='stripped core' else 'code')
if __name__=='__main__':
    from PIL import Image
    out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True); n=0
    for t in textures(): Image.fromarray(t['px']).save(out/f"{t['material']}_{t['variant']}_{t['face']}.png".replace(' ','_')); n+=1
    print(n,'textures written to',out)
