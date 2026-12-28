"""Original (CC0) 16x16 seamless dark and folded rocks, each drawn from what makes it recognisable.
basalt:   upright columns split by thin joints and short cross cracks; seen from above, packed five- and six-sided column ends
obsidian: smooth black glass broken along curved shell-shaped scars, with a few crisp glints
slate:    flat plates split into sheets, every edge a clean step with a lit lip and a thin shadow
gneiss:   light and dark mineral bands, uneven in thickness and folded, built from coarse grains
usage: blocks_dark.py OUTDIR   saves every texture as a PNG.   textures() yields them; the hand-drawn ones come from data/blocks_src/dark_*.pxg"""
import collections,math,pathlib,sys
import numpy as np
from PIL import Image
HERE=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(HERE),str(HERE.parent)]
from synth2 import noise
from blocks_stone import N,SRC,YX,far,finish,grains,h,line,rng,stretch,vein
from aide.grid import load_pxg,to_image
TAU=2*math.pi; Y,X=np.mgrid[:N,:N]
def pick(P,t): return np.array(P,float)[np.clip(np.asarray(t).round().astype(int),0,len(P)-1)]
def calm(r,amount,cells=(2,4)):
    """three quiet tones in large soft patches: -1, 0 or 1; amount = share of the tile that is not 0"""
    z=noise(r,cells); return (z>1-amount/2).astype(int)-(z<amount/2)

# ---------------------------------------------------------------- basalt; tones: 0 joint, 1 shadow, 2 shaded face .. 5 lit edge
def columns(r,widths,jog=1,cross=(1,2),faces=.5,broken=0,pits=0):
    """widths: column widths, adding up to 16. Every column is a stack of blocks; blocks sit slightly out of line with each other.
    cross: least and most cross cracks per column. broken: share of the blocks that are sunk back into shade. pits: gas bubbles on the faces."""
    t=np.full((N,N),3.); K=len(widths); left=np.cumsum([0,*widths[:-1]]); cuts=[]
    for k in range(K):
        n=int(r.integers(cross[0],cross[1]+1)); near=[c for q in cuts[-1:]+(cuts[:1] if k==K-1 else []) for c in q]; c=[]
        for _ in range(200):
            if len(c)==n: break
            y=int(r.integers(N)); gap=lambda a,b:min((a-b)%N,(b-a)%N)
            if all(gap(y,q)>=5 for q in c) and all(gap(y,q)>=3 for q in near): c.append(y)
        cuts.append(sorted(c))
    edge=np.zeros((K,N),int)
    for k in range(K):  # the joint on the left of column k moves one pixel at some of the cracks that touch it
        e=np.zeros(N,int); at=sorted(set(cuts[k]+cuts[k-1])); q=[y for y in at if r.random()<.75]; q=q[:len(q)//2*2]
        for i in range(0,len(q),2): e[q[i]:q[i+1]]=r.choice([-1,1])*jog
        edge[k]=left[k]+e
    for k in range(K):
        c=cuts[k] or [0]; m=len(c); tone=[int(v) for v in r.permutation(np.resize([0,1,-1],m))]; w0=widths[k]; split=max(1,min(w0-2,int(round((w0-1)*(faces+(r.random()-.5)*.4))))); sunk=[r.random()<broken for _ in c]; sharp=[r.random()<.6 for _ in c]; soft=int(r.integers(N)); base=[.25,-.35,0][k%3]
        for y in range(N):
            a=edge[k][y]; b=edge[(k+1)%K][y]+(N if k==K-1 else 0); w=b-a; i=max([j for j,q in enumerate(c) if q<=y],default=m-1); v=3+.55*tone[i]+base-1.1*sunk[i]
            for j in range(w):  # two flat faces of a six-sided column: the left one catches the light
                s=(1 if (y-soft)%N<4 else 0) if j==0 else v+(.95 if j<=split else -.75)
                if j==1 and w0>3 and sharp[i] and not sunk[i]: s=v+1.7
                t[y,(a+j)%N]=max(s,1) if j else s
        for i,q in enumerate(cuts[k]):  # cross crack: thin, a little bent, with a lit lip under it; some stop half way
            a=edge[k][q]; w=(edge[(k+1)%K][q]+(N if k==K-1 else 0))-a; side=int(r.integers(3)); stop=w if r.random()<.7 or w<4 else w-2; flip=r.random()<.5
            for j in range(1,stop):
                z=j if not flip else w-j; dy=0 if side==0 else int(z>w/2) if side==1 else int(z<=w/2); p=(a+z)%N; t[(q+dy)%N,p]=0 if stop==w else 1; u=((q+dy+1)%N,p); t[u]=min(5,t[u]+1)
    for _ in range(pits):
        for _ in range(200):
            y,x=r.integers(N,size=2); q=[(y,x),((y+1)%N,x)][:1+int(r.random()<.5)]
            if all(1.5<t[(y+i)%N,(x+j)%N]<4.6 for i in(-1,0,1,2) for j in(-1,0,1)):
                for p in q: t[p]=0
                t[(y+len(q))%N,x]=5; break
    return t
def vesicles(r,sizes,cracks=0,cloud=.75):
    """massive lava rock: a calm body with round pits left by gas bubbles, dark inside and lit on the lower right rim"""
    t=3+calm(r,cloud,(4,8))*.7; S={1:['#'],2:['##'],3:['#','#'],4:['##','##'],6:['.#','##','#.'],7:['.##','###','##.'],5:['##.','###']}; free=np.ones((N,N),bool)
    for _ in range(cracks):
        o=vein(r,r.random(2)*N,[(1,0),(1,1),(0,1)][r.integers(3)],1.8,4); a=int(r.integers(len(o))); m=int(len(o)*.6)
        for i in range(m): p=o[(a+i)%len(o)]; y,x=int(p[0])%N,int(p[1])%N; t[y,x]=0 if 1<i<m-2 else 1; free[y,x]=False; u=(y,(x+1)%N); t[u]=max(t[u],4) if free[u] else t[u]
    for s in sizes:
        g=S[s]; H,W=len(g),len(g[0]); pts=[(i,j) for i in range(H) for j in range(W) if g[i][j]=='#']
        for _ in range(300):
            y,x=r.integers(N,size=2)
            if all(free[(y+i)%N,(x+j)%N] for i in range(-2,H+2) for j in range(-2,W+2)): break
        else: continue
        for i,j in pts:
            p=((y+i)%N,(x+j)%N); t[p]=0 if s>1 else 1; free[p]=False
        for i,j in pts:
            for u,v in((i+1,j),(i,j+1)):
                p=((y+u)%N,(x+v)%N)
                if free[p]: t[p]=5 if s>1 else 4
    return t
def hexes(r,n,even=6,spread=.8,dish=.4,sunk=2):
    """packed column ends: a wrap-around honeycomb of uneven five- and six-sided cells with straight one-pixel joints.
    dish: share of the ends that are shallow bowls. sunk: how many columns are broken off lower down."""
    S=r.random((n,2))*N
    for _ in range(even):  # let the cells push each other apart
        G=np.stack(np.mgrid[:N:.5,:N:.5],-1); L=far(G,S).argmin(-1); S=np.array([(s+(((G[L==k]-s+N/2)%N)-N/2).mean(0))%N for k,s in enumerate(S)])
    S=S+(r.random((n,2))-.5)*spread; O=[(0,0)]+[(i,j) for i in(-1,0,1) for j in(-1,0,1) if i or j]; A=np.concatenate([S+np.array(o)*N for o in O]); near=np.flatnonzero(((A>-14)&(A<N+14)).all(1)); t=np.zeros((N,N)); L=far(YX,S).argmin(-1); J=np.zeros((N,N),bool)
    for a in range(n):
        for b in near:  # one straight joint between every two neighbours, drawn once
            if b%n<=a: continue
            p,q=A[a],A[b]; m=(p+q)/2; u=np.array([-(q-p)[1],(q-p)[0]]); lo,hi=-9.,9.; f=np.hypot(*u)
            if f>N: continue
            u=u/f
            for c in near:  # keep the part of the middle line that is not closer to any third cell
                if c in(a,b): continue
                w=2*(A[c]-p)@u; v=A[c]@A[c]-p@p-2*(A[c]-p)@m
                if abs(w)<1e-9: lo,hi=(1,0) if v<0 else (lo,hi)
                elif w>0: hi=min(hi,v/w)
                else: lo=max(lo,v/w)
            if hi>lo:
                for y,x in line([tuple(m+u*lo),tuple(m+u*hi)]): J[y%N,x%N]=True
    for _ in range(3):  # keep the joints one pixel thin
        for y,x in r.permutation(np.argwhere(J)):
            nb={int(L[p]) for p in(((y+1)%N,x),((y-1)%N,x),(y,(x+1)%N),(y,(x-1)%N)) if not J[p]}
            if len(nb)==1: J[y,x]=False; L[y,x]=nb.pop()
    order=r.permutation(n); tone=np.zeros(n); tone[order]=np.linspace(-1,1,n); low=set(order[:sunk]); bowl=set(order[r.permutation(n)[:round(n*dish)]])
    for y in range(N):
        for x in range(N):
            if J[y,x]: continue
            k=L[y,x]; g=lambda i,j:J[(y+i)%N,(x+j)%N]; v=3+tone[k]*.8; lit=g(-1,0) or g(0,-1); dark=g(1,0) or g(0,1); rim=lit or dark or g(1,1) or g(-1,-1) or g(1,-1) or g(-1,1)
            if k in low: v=1.9+.9*(dark and not lit)       # broken off lower down: its far wall is lit instead
            elif k in bowl: v+=.55 if rim and not(dark and not lit) else -.8 if not rim else 0  # shallow bowl
            else: v+=1. if lit and not dark else -.75 if dark and not lit else 0
            t[y,x]=np.clip(v,1,5)
    return t
def honed(r,widths):
    """polished column face: straight faint streaks, no cracks, a bright rim"""
    t=np.zeros((N,N)); x=int(r.integers(N)); tone=np.resize([0,1,-1,.5,-.6],len(widths))
    for w,v in zip(widths,tone):
        for j in range(w): t[:,(x+j)%N]=3+.8*v
        x+=w
    for _ in range(9): x=int(r.integers(N)); y=int(r.integers(N)); n=int(r.integers(4,9)); t[(y+np.arange(n))%N,x]+=r.choice([-1,1])*.8
    return t

# ---------------------------------------------------------------- obsidian; tones 0 deepest .. 3 smooth faces, 4 edge, 5 bright edge, 6 glint
def ridges(r,slope=(1,1),bow=3.,arcs=1,sway=1.,ramp=(.2,.55,.85),lit=.5):
    """curved fracture waves: the glass rises smoothly from shade to a thin bright crest, then drops back into shade.
    slope=(times down, times across) the wave repeats inside the tile; bow: how far every crest arches; arcs: arches across the tile."""
    p=r.random(3); f=(arcs*(X if abs(slope[0])>=abs(slope[1]) else Y)/N+p[0])%1; g=(X if abs(slope[0])>=abs(slope[1]) else Y)*TAU/N
    s=(slope[0]*Y+slope[1]*X+bow*(4*f*(1-f))*(1 if slope[0]>=0 else -1)+sway*np.sin(g+TAU*p[1])+p[2]*N)/N
    k=np.floor(s); z=s-k; t=1+sum((z>v).astype(float) for v in ramp[:2])
    up=k!=np.floor(np.roll(s,-1,0)+slope[0]*(Y==N-1)); le=k!=np.floor(np.roll(s,-1,1)+slope[1]*(X==N-1)); e=up if abs(slope[0])>=abs(slope[1]) else le
    w=noise(r,(2,3)); m=w[e]; cut=np.quantile(m,[1-lit,1-lit*.45]) if e.any() else (1,1); t[e]=np.where(m>cut[1],5,np.where(m>cut[0],4,np.maximum(t[e],3))); ax=0 if abs(slope[0])>=abs(slope[1]) else 1; below=np.roll(e,1,ax)&~e; t[below]=np.where(np.roll(np.where(e,w,0),1,ax)[below]>cut[0],0,t[below])
    q=[(w[y,x],y,x) for y,x in np.argwhere(e)]
    if q: _,y,x=max(q); t[y,x]=6
    return t
def shells(r,scars,t=1.,ripples=1,glints=3,dashes=1):
    """scars: [(y, x, radius, squash, turn, tone, rim start, rim length)], struck off one after another. Every scar is a smooth hollow
    with a curved rim. Only part of the rim (degrees, 0 = right, clockwise) catches the light and it fades out at both ends."""
    t=np.zeros((N,N))+t; own=np.full((N,N),-1); rim=[]
    for k,(cy,cx,R,sq,turn,tone,a0,span) in enumerate(scars):
        c,s=math.cos(math.radians(turn)),math.sin(math.radians(turn)); dy=(Y-cy+N/2)%N-N/2; dx=(X-cx+N/2)%N-N/2; d=np.hypot(dx*c+dy*s,(dy*c-dx*s)/sq); a=np.degrees(np.arctan2(dy,dx)); f=((a-a0)%360)/span; on=f<1; p=1-abs(2*f-1); q=d<R
        own[q]=k; t[q]=tone
        for i in range(ripples): rr=R-2.6-2.4*i; z=((a-a0+14*i)%360)/span; t[q&(abs(d-rr)<.5)&(z>.2)&(z<.75-.12*i)]=tone+1
        e=q&(d>=R-1)&on; t[e]=np.where(p[e]>.55,5,np.where(p[e]>.2,4,3)); out=~q&(d<R+1)&on&(p>.12); t[out]=0; rim+=[(p[y,x],y,x,k) for y,x in np.argwhere(e&(p>.6))]
    for k in range(len(scars)):
        o=[q for q in rim if q[3]==k and own[q[1],q[2]]==k and t[q[1],q[2]]>=5]
        if o and glints>0: _,y,x,_=max(o); t[y,x]=6; glints-=1
    return dash(r,t,dashes)
def dash(r,t,n):
    for _ in range(n):  # a short window reflection on a smooth face
        for _ in range(200):
            y,x=r.integers(N,size=2); q=[((y-i)%N,(x+i)%N) for i in range(3)]
            if all(1<=t[(a+i)%N,(b+j)%N]<=3 for a,b in q for i in(-1,0,1) for j in(-1,0,1)):
                for (a,b),v in zip(q,(3,5,4)): t[a,b]=v
                break
    return t

# ---------------------------------------------------------------- slate; tones 0 shadow line, 1 dark plate .. 3 bright plate, 4 sheen, 5 lit lip
def sheets(r,thick,slip=0,jogs=1,step=(1,2),flip=False,splits=2,sheen=(4,),open_=.85,contrast=.6):
    """a stack of flat plates split along straight edges. thick: plate thicknesses, adding up to 16. slip: every plate comes back into
    the tile that many plates lower, so the stack is tilted. An edge runs straight, then breaks up or down in one clean step.
    open_: share of each edge that has split open (dark gap, lit lip); the rest is a faint line."""
    E=len(thick); P=np.cumsum([0,*thick]); at=lambda e:P[e%E]+N*(e//E); top=np.zeros((E,N),int)
    for e in range(E):
        d=at(e+slip)-at(e); st=[]
        while d>0: q=min(d,int(r.integers(step[0],step[1]+1))); st.append(q); d-=q
        for _ in range(jogs): q=int(r.integers(step[0],step[1]+1)); st+=[q,-q] if slip or r.random()<.5 else [-q,q]
        n=len(st); top[e]=P[e]
        if n:
            c=np.sort((np.arange(n)+.2+.6*r.random(n))*N/n).astype(int)
            for x0,q in zip(c,st): top[e,x0:]+=q
    for _ in range(3):  # plates never swallow each other
        for e in range(E):
            up=top[e-1]-(N if e==0 else 0); top[e]=np.maximum(top[e],up+2)
    t=np.zeros((N,N)); tone=np.resize([0,1,-1,.6,-.6],E)[r.permutation(E)]*contrast; brk=r.integers(4,N-4,size=E); band=np.zeros((N,N)); s=int(r.integers(N))
    for w in sheen: band+=(((X+2*Y+s)%N<w)&(noise(r,(2,4))>.45))*.9; s+=w+3
    for e in range(E):
        a=int(r.integers(N)); shut=lambda x:(x-a)%N>=round(open_*N)
        up=lambda x:top[(e+1)%E,x]+(N if e==E-1 else 0)
        for x in range(N):
            for y in range(top[e,x],up(x)): z=tone[e if x-(y-top[e,x])*.5<brk[e] else (e+slip)%E]; t[y%N,x]=np.clip(2.1+z+band[y%N,x]*(z>-.5),1,4)
        for x in range(N):
            y=top[e,x]; t[y%N,x]=1 if shut(x) else 0
            if up(x)-y>2: t[(y+1)%N,x]=t[(y+1)%N,x] if shut(x) else 4 if shut((x+1)%N) or x<N-1 and top[e,x+1]>y else 5
            u=top[e,x-1] if x else top[(e-slip)%E,-1]+(e-slip)//E*N  # same edge one pixel to the left, also across the tile border
            for v in range(u+1,y): t[v%N,x]=1 if shut(x) else 0                                              # the upper sheet reaches further down from here on
            for v in range(y+1,u): t[v%N,x]=4 if v>y+1 else 5; t[v%N,x-1]=1 if shut(x) else 0   # the lower sheet starts here: its broken end is lit
    for _ in range(splits):  # a hairline split that has not opened yet
        for _ in range(80):
            y,x=r.integers(N,size=2); n=int(r.integers(4,8)); q=[((y+(slip>0)*(j>n//2))%N,(x+j)%N) for j in range(n)]
            if all(1<t[(a+i)%N,b]<4.9 for a,b in q for i in(-1,0,1)):
                for a,b in q: t[a,b]-=1
                break
    return t[:,::-1] if flip else t
def cleaved(r,amount=.4,lines=3,tilt=5):
    """polished slate: honed almost flat; the edges of the sheets still show as faint tilted lines, each dark above and light below"""
    t=2.3+calm(r,amount,(2,4))*.6; y0=int(r.integers(N))
    for k in range(lines):
        y=y0+round(k*N/lines)+int(r.integers(-1,2)); x=int(r.integers(N)); n=int(r.integers(8,14)); a=np.arange(n); t[(y+a//tilt)%N,(x+a)%N]=1; t[(y+a//tilt+1)%N,(x+a)%N]=np.where((a>1)&(a<n-3),3.6,3)
    return t

# ---------------------------------------------------------------- gneiss; tones 0-2 dark band, 3 gray between, 4-6 light band
def folds(r,bands,amp=3.,slope=(1,0),waves=(1,2),grain=120,long=1.8,ragged=.6,second=.3,vary=.3,speck=.08):
    """bands: [(thickness in pixels, tone)] once through the stack. The stack is bent into folds and then built from mineral grains,
    so each band has a crystalline edge. slope=(times down, times across) the stack repeats inside the tile."""
    B=np.array([b[0] for b in bands],float); C=np.cumsum(B)/B.sum(); T=np.array([b[1] for b in bands],float); ph=r.random(3)*TAU; y,x=Y.astype(float),X.astype(float)
    L=grains(r,grain,stretch(0,long),.4); K=L.max()+1; j=(r.random(K)-.5)*ragged; g=r.random(K); u=x*TAU/N; v=y*TAU/N
    bend=amp*(np.sin(waves[0]*u+ph[0]+vary*np.sin(v))+second*np.sin(waves[1]*u+ph[1]))*(1+vary*np.sin(v+ph[2])); s=y+bend
    s=((slope[0]*(s+j[L])+slope[1]*x)/N)%1; t=T[np.clip(np.searchsorted(C,s),0,len(T)-1)]; q=g[L]; dark=t<=2; pale=t>=4
    t=np.where(dark,np.clip(t+(q<.12)-(q>.9),0,2),np.where(pale,np.clip(t+(q<.13)-(q>.87),4,6),t)); t=np.where((q>.5)&(q<.5+speck),np.where(dark,2.6,np.where(pale,2.6,t)),t)  # stray grains of the other minerals
    return t

# ---------------------------------------------------------------- recipes
PAL={k:(c,h(t)) for k,(c,t) in {
 # basalt: joint, tight joint, shade, face, lit face, lit edge
 'basalt':('dark gray','1C1D22 2D2F35 3D3F46 4D5058 60646D 7D828D'),
 'basaltblack':('black','131418 212228 2D2F36 3A3D45 4B4E58 676C78'),
 'basaltblue':('blue gray','191C22 292D35 3A3F4A 4A515E 5C6472 78818F'),
 'basaltwarm':('dark gray','1D1D1E 2F2F31 404042 515152 636363 80807F'),
 'basaltash':('dark gray','1A1C1E 2B2E30 3C4043 4B5054 5E6469 7B8288'),
 'lava':('dark gray','1A1B1F 33353B 45474E 4B4E55 52555D 747984'),
 'lavablack':('black','111216 26272C 383A41 3C3F47 42454D 646873'),
 # obsidian: shade, deep, glass, glass in light, faint edge, edge, glint
 'purple':('purple black','0D0A14 171223 221B33 302745 52437C 8B76BC DDD3F6'),
 'blue':('blue black','090B12 11151F 191F2E 252D42 435380 7A90C6 DCE6FA'),
 'brown':('brown black','0E0C0B 191413 231B19 322622 5C4539 A08570 EDE0D0'),
 'jet':('black','0A0B0E 131418 1D1F24 292C33 4C505A 8E94A1 E9ECF2'),
 'plum':('plum black','100911 1B111D 281A2B 38253C 63446A A77DB0 EEDCF2'),
 # slate: gap, shaded plate, plate, bright plate, sheen, lit lip
 'slate':('blue gray','2A323E 4A5666 586677 657488 778799 9CACBE'),
 'slatedeep':('dark blue','1F2631 38434F 44515F 505E6E 60707F 8496A8'),
 'slatepale':('pale blue','3A4350 5D6A79 6B7989 7A8898 8C9AA9 B3C0CC'),
 'slatesteel':('blue gray','272E3B 444F62 526074 606F85 728297 98A8BC'),
 'slategray':('gray','2C2E33 4E5157 5D6067 6C7077 7E828A A5A9B0'),
 'slatesilver':('light gray','3B3E43 646870 747880 858A92 989DA5 BEC2C8'),
 'slategreen':('gray green','29312E 48574F 55665D 627469 748679 9DAFA3'),
 'slatesage':('dark green','212C29 3B4E47 465C54 526A61 657E74 8DA59B'),
 'slatepurple':('gray purple','312C38 53495E 60566C 6E647B 827890 AAA0B5'),
 'slateplum':('dark purple','2B242F 48404D 554B5A 635868 776B7C 9F93A4'),
 # gneiss: dark band x3, gray seam, light band x3
 'gneiss':('gray white','2B2C30 3A3B40 55565B 86837F A5A098 C0BBB2 D8D3CA'),
 'gneisssilver':('gray white','32353A 434750 5B5F67 8A8D92 ACAFB2 C6C9CB DEE0E1'),
 'gneisscream':('cream gray','2F2E2F 413F40 5D5A58 8A847D ABA396 C5BDB0 DCD6CB'),
 'gneissdark':('dark gray','26272B 34353A 47484E 6D6D70 97948F B4AFA8 CFCAC2'),
 'gneisspink':('gray pink','2C2C31 434247 6F6665 8F7A76 B08C86 C6A39C DFC9C1'),
 'gneissrose':('dusty pink','292629 3C393E 5E5557 8A716F B78883 CDA49D E6CEC6'),
 'gneissgray':('gray','37393E 484B51 5F6269 7F8288 989BA1 ACAFB4 C2C5C9'),
 'gneisssteel':('gray','34383F 474C55 60656E 82868D 9DA1A7 B3B7BB CBCED0'),
}.items()}
LIGHT_A=[(4,5),(1.5,1),(2.5,4),(1,3),(4,1),(2,5),(1,2)]; BROAD=[(6,5),(3,1),(2,4),(1,3),(4,1)]; THIN=[(3,5),(1.3,1),(3,4),(1.3,1),(3,5),(1,3),(3.4,1)]; MOSTLY_DARK=[(5,1),(1,2),(3,5),(1.4,1),(1.6,4),(4,1)]; PAIR=[(6,5),(1,3),(4,1),(2,4),(3,1)]
T=[]  # (name, palette, engine, seed, visible feature, settings, finish)
def add(name,*S): T.extend((name,*s,*([None] if len(s)==5 else [])) for s in S)
add('basalt',
 ('basalt',columns,8,'upright columns of uneven width with cracked joints',dict(widths=(5,4,3,4))),
 ('basaltblack',columns,3,'three broad upright columns with thin dark joints',dict(widths=(6,5,5))),
 ('lava',vesicles,9,'solid dark rock with small gas bubble pits',dict(sizes=(6,3,2,1,1,2,1))),
 ('basaltblue',columns,2,'narrow upright columns with thin dark joints',dict(widths=(3,4,3,3,3),broken=.15)),
 ('basaltwarm',columns,5,'broken upright columns with steps between them',dict(widths=(4,7,5),broken=.3)),
 ('basalt',columns,5,'upright columns stacked in short cracked blocks',dict(widths=(4,4,5,3),cross=(2,2),broken=.2)),
 ('lavablack',vesicles,5,'solid black rock full of round gas bubble pits',dict(sizes=(7,5,2,3,1,1,1,2))),
 ('basaltash',columns,3,'tall upright columns with few cracks',dict(widths=(6,4,6),cross=(1,1))),
 ('basaltblack',columns,1,'upright columns with a few small pits',dict(widths=(7,4,5),cross=(1,1),pits=3)),
 ('lava',vesicles,5,'solid dark rock with fine cracks and a few pits',dict(sizes=(4,2,1,3,1),cracks=2)),
 ('basalt',columns,1,'one wide column between narrow ones',dict(widths=(3,8,5),cross=(1,2),faces=.35)))
add('basalt, top face',
 ('basalt',hexes,9,'packed column ends like a honeycomb',dict(n=7,even=14,spread=.7,dish=.3)),
 ('basaltblue',hexes,4,'packed column ends with shallow bowls in them',dict(n=8,even=14,spread=.6,dish=1,sunk=1)),
 ('basaltblack',hexes,9,'large five- and six-sided column ends',dict(n=5,even=14,spread=1.5,dish=.6,sunk=1)),
 ('basaltwarm',hexes,3,'column ends broken off at different heights',dict(n=7,even=14,spread=.8,dish=.4,sunk=3)),
 ('basalt',hexes,3,'small packed column ends',dict(n=10,even=14,spread=.5,dish=.5,sunk=2)),
 ('basaltash',hexes,8,'flat column ends with straight dark joints',dict(n=6,even=14,spread=1,dish=0,sunk=1)),
 ('basaltblack',hexes,2,'packed column ends like a honeycomb',dict(n=8,even=14,spread=.8,dish=.7,sunk=1)))
add('polished basalt',
 ('basalt',honed,2,'smooth upright streaks and a bright rim',dict(widths=(5,3,4,4)),'bevel'),
 ('basaltblack',honed,8,'smooth black stone with faint upright streaks',dict(widths=(3,2,4,3,4)),'rim'),
 ('basaltash',honed,1,'smooth upright bands and a bright rim',dict(widths=(6,4,6)),'bevel'),
 ('basaltwarm',honed,1,'smooth stone with fine upright streaks and a sheen',dict(widths=(4,5,3,4)),'rim'))
def scar(*C,**K): return dict(scars=C,wave=K)
def chipped(r,scars,wave): return shells(r,scars,ridges(r,**wave),glints=1)
add('obsidian',
 ('purple',ridges,4,'smooth glass with a long curved ridge that catches the light',dict(slope=(1,1),bow=6,sway=2)),
 ('jet',ridges,8,'smooth black glass with curved ripples',dict(slope=(2,-1),bow=4)),
 ('blue',ridges,5,'smooth glass with one curved bright edge',dict()),
 ('purple',chipped,4,'smooth glass with shell-shaped chips',scar((11,4,6,.6,30,2,180,150),slope=(1,-1),bow=4)),
 ('brown',ridges,5,'smooth glass with a curved fracture line and glints',dict(slope=(1,-1),bow=4)),
 ('jet',chipped,3,'smooth black glass with a shell-shaped chip',scar((4,12,6,.7,-35,2,170,130),slope=(1,1),bow=4)),
 ('plum',ridges,1,'smooth glass broken in curved waves',dict(slope=(2,1),bow=-4,sway=2)),
 ('purple',ridges,10,'smooth glass with a sharp curved crack line',dict(slope=(1,-1),bow=-5)),
 ('blue',ridges,6,'smooth glass with curved ripples and glints',dict(slope=(2,-1),bow=-3,sway=2)),
 ('blue',chipped,6,'smooth glass with a long shell-shaped chip',scar((9,9,7,.6,35,2,185,120),slope=(2,1),bow=3,lit=.3)),
 ('purple',ridges,3,'smooth glass with a scalloped ridge',dict(slope=(1,1),arcs=2,bow=4)))
add('polished obsidian',
 ('purple',ridges,2,'mirror smooth black glass with a soft curved reflection',dict(slope=(1,1),bow=3,lit=.2),'bevel'),
 ('jet',ridges,1,'mirror smooth black glass with a bright rim',dict(slope=(1,2),bow=2,lit=.15),'rim'))
add('snowflake obsidian')
add('slate',
 ('slate',sheets,4,'flat plates with crisp stepped edges',dict(thick=(5,6,5),slip=1,jogs=0,step=(2,3))),
 ('slatesteel',sheets,7,'tilted flat plates with split edges',dict(thick=(4,7,5),slip=1,jogs=0,step=(1,3),flip=True)),
 ('slatedeep',sheets,4,'large flat plates broken in steps',dict(thick=(7,9),slip=1,jogs=0,step=(3,4),splits=3)),
 ('slatepale',sheets,6,'thin flat sheets with stepped edges',dict(thick=(4,5,3,4),slip=1,jogs=0,step=(1,2),flip=True)),
 ('slate',sheets,8,'level flat sheets with split edges',dict(thick=(6,4,6),jogs=1,step=(1,1),splits=3)),
 ('slate',sheets,5,'one large smooth plate with a stepped broken edge',dict(thick=(16,),slip=1,step=(3,6),jogs=0,splits=5)),
 ('slatesteel',sheets,4,'large smooth plates with a stepped broken edge',dict(thick=(16,),slip=1,step=(2,4),jogs=0,splits=4,flip=True)),
 ('slatedeep',sheets,1,'gently tilted flat plates with crisp edges',dict(thick=(6,10),slip=1,step=(1,2),jogs=0,flip=True)),
 ('slatepale',sheets,2,'large tilted plates with a faint sheen',dict(thick=(8,8),slip=1,step=(2,4),jogs=0,sheen=(5,))),
 ('slatedeep',sheets,2,'flat tilted plates with split edges',dict(thick=(5,4,7),slip=1,jogs=0,step=(1,3),flip=True,open_=.75)))
add('gray slate',
 ('slategray',sheets,10,'flat plates with crisp stepped edges',dict(thick=(6,5,5),slip=1,jogs=0,step=(2,3),flip=True)),
 ('slatesilver',sheets,7,'large flat plates broken in steps',dict(thick=(9,7),slip=1,jogs=0,step=(2,4))))
add('green slate',
 ('slategreen',sheets,6,'flat plates with crisp stepped edges',dict(thick=(5,8,3),slip=1,jogs=0,step=(1,3),flip=True)),
 ('slatesage',sheets,5,'thin tilted sheets with split edges',dict(thick=(4,5,7),slip=1,jogs=0,step=(2,3))))
add('purple slate',
 ('slatepurple',sheets,10,'large flat plates broken in steps',dict(thick=(7,9),slip=1,jogs=0,step=(2,4))),
 ('slateplum',sheets,9,'flat tilted plates with split edges',dict(thick=(5,4,7),slip=1,jogs=0,step=(1,3),flip=True)))
add('polished slate',
 ('slate',cleaved,1,'smooth flat stone with faint tilted lines and a bright rim',dict(),'bevel'),
 ('slatedeep',cleaved,1,'smooth flat stone with a soft sheen',dict(amount=.2,lines=2,tilt=4),'sheen'))
add('gneiss',
 ('gneiss',folds,5,'folded light and dark bands of uneven width',dict(bands=LIGHT_A,amp=3)),
 ('gneisscream',folds,2,'broad wavy light and dark bands',dict(bands=BROAD,amp=3.4)),
 ('gneissdark',folds,4,'thin pale bands folded through dark rock',dict(bands=MOSTLY_DARK,slope=(1,1),amp=2)),
 ('gneiss',folds,8,'slanting wavy light and dark bands',dict(bands=BROAD,slope=(1,-1),amp=2.2)),
 ('gneisssilver',folds,2,'a pale folded band in dark rock',dict(bands=MOSTLY_DARK,amp=2.6)),
 ('gneisscream',folds,5,'many thin folded bands',dict(bands=THIN,amp=2.4)),
 ('gneisssilver',folds,5,'folded light and dark bands with coarse grains',dict(bands=PAIR,slope=(1,1),amp=2.5,grain=80)),
 ('gneiss',folds,8,'tightly folded light and dark bands',dict(bands=BROAD,slope=(1,1),amp=3.6,second=.15)),
 ('gneissdark',folds,3,'wavy gray and pale bands',dict(bands=PAIR,amp=2,second=.6)),
 ('gneisscream',folds,5,'slanting folded bands of uneven width',dict(bands=LIGHT_A,slope=(1,1),amp=2.4)),
 ('gneissdark',folds,7,'gently wavy light and dark bands',dict(bands=THIN,slope=(1,-1),amp=1.8)))
add('pink gneiss',
 ('gneisspink',folds,7,'folded pink and dark bands',dict(bands=LIGHT_A,amp=2.6)),
 ('gneissrose',folds,3,'slanting wavy pink and black bands',dict(bands=PAIR,slope=(1,1),amp=2.2)))
add('gray gneiss',
 ('gneissgray',folds,4,'folded light and dark gray bands',dict(bands=LIGHT_A,amp=2.6)),
 ('gneisssteel',folds,8,'slanting wavy gray bands',dict(bands=BROAD,slope=(1,-1),amp=2.6)),
 ('gneissgray',folds,1,'thin wavy gray bands',dict(bands=THIN,amp=3)))
WHY={'basalt':'thick lava shrank as it cooled and split into columns','obsidian':'lava cooled so fast that it turned to glass','slate':'mud was squeezed until it split into flat sheets','gneiss':'deep heat and pressure sorted the minerals into bands and folded them'}
PITS='gas bubbles were trapped as the lava cooled'
HAND={  # data/blocks_src/<name>.pxg, placed by hand
 'dark_basalt_1':('dark gray','four upright columns with short cross cracks'),
 'dark_basalt_top_face_1':('dark gray','packed five- and six-sided column ends'),
 'dark_obsidian_1':('purple black','smooth glass with two curved ridges that catch the light'),
 'dark_obsidian_2':('blue black','smooth glass with curved ripples spreading from one point'),
 'dark_obsidian_3':('black','smooth black glass where two curved edges meet'),
 'dark_snowflake_obsidian_1':('gray black','ragged gray crystal flakes in black glass'),
 'dark_snowflake_obsidian_2':('gray black','gray crystal flakes and a curved glint in black glass'),
 'dark_slate_1':('blue gray','three flat plates with clean stepped edges'),
 'dark_slate_2':('blue gray','large tilted plates with bold broken steps'),
 'dark_gneiss_1':('gray white','light and dark bands bent into one big fold'),
 'dark_pink_gneiss_1':('gray pink','a thick pink band and thin dark ones in a deep fold'),
}
def draw(name,pal,engine,seed,settings,polish): return finish(pick(PAL[pal][1],engine(rng(f'{name}/{pal}/{engine.__name__}/{settings}/{seed}'),**settings)),polish)
def textures():
    names=list(dict.fromkeys(['basalt','basalt, top face','polished basalt','obsidian','polished obsidian','snowflake obsidian',*(t[0] for t in T)]))
    for name in names:
        mat=next(m for m in WHY if m in name); out=lambda a,c,p,why:dict(name=name,px=np.clip(np.asarray(a,float),0,255).round().astype(np.uint8),tile=True,material=mat,colour=c,part=p,why=why,**(dict(face='top' if 'top face' in name else 'side') if mat=='basalt' else {}))
        for f in sorted(SRC.glob(f"dark_{name.replace(',','').replace(' ','_')}_[0-9].pxg")): yield out(to_image(load_pxg(f)).convert('RGB'),*HAND[f.stem],WHY[mat])
        for _,pal,engine,seed,part,settings,polish in(t for t in T if t[0]==name): yield out(draw(name,pal,engine,seed,settings,polish),PAL[pal][0],part,PITS if engine is vesicles else WHY[mat])
if __name__=='__main__':
    O=pathlib.Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True); n=collections.Counter()
    for t in textures(): Image.fromarray(t['px']).save(O/f"{t['name'].replace(',','').replace(' ','_')}_{n[t['name']]}.png"); n[t['name']]+=1
    print(sum(n.values()),dict(n))
