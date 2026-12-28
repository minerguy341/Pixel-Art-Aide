"""Original (CC0) 16x16 seamless layered rocks, each drawn from the feature that names it.
sandstone:  beds of uneven thickness, some filled with slanting cross-beds; the top face has sandy grain and no beds
limestone:  pale matte body with broken shells, small pits and hairline joints
travertine: soft bands that rise and fall together, with small flat holes strung along them
shale:      dark paper-thin sheets that split apart and end in thin flakes
usage: blocks_layered.py OUTDIR   saves every texture as a PNG.   textures() yields them; the hand-placed ones come from data/blocks_src/layered_*.pxg"""
import collections,math,pathlib,sys
import numpy as np
from PIL import Image
HERE=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(HERE),str(HERE.parent)]
from blocks_stone import N,SRC,finish,h,noise,rng
from aide.grid import load_pxg,to_image

# ---------------------------------------------------------------- shared
def wave(r,parts=(1,2,3)):
    """smooth wrap-around curve over x, scaled to -1..1"""
    x=np.arange(N)*2*math.pi/N; w=sum(r.normal()*np.sin(f*x+r.random()*6.3)/f**.8 for f in parts); w=w-w.mean(); return w/max(abs(w).max(),1e-6)
def runs(r,on,off):
    """N booleans in wrap-around runs: `on` long stretches of True between `off` long gaps"""
    o=[]
    while len(o)<N: o+=[True]*int(r.integers(*on))+[False]*int(r.integers(*off))
    return np.roll(o[:N],int(r.integers(N)))
def steady(Y,least=3):
    """a layer line may step up or down, but not jitter: levels held for fewer than `least` pixels join the longer neighbour"""
    Y=[int(v) for v in Y]
    for _ in range(N):
        b=[x for x in range(N) if Y[x]!=Y[x-1]]; R=[(c-a if c>a else c-a+N,a) for a,c in zip(b,b[1:]+b[:1])] if b else []
        if not R or min(R)[0]>=least: break
        n,a=min(R); i=R.index((n,a)); left,right=R[i-1],R[(i+1)%len(R)]; v=Y[(a-1)%N] if left[0]>=right[0] else Y[(a+n)%N]
        for j in range(n): Y[(a+j)%N]=v
    return np.array(Y)
def dabs(r,n,shapes):
    """n small pixel groups that never touch; yields lists of (y,x)"""
    used=np.zeros((N,N),bool); k=0
    for _ in range(n*30):
        if k>=n: return
        s=shapes[r.integers(len(shapes))]; y,x=r.integers(N,size=2); P=[((y+i)%N,(x+j)%N) for i,j in s]
        if any(used[(p+i)%N,(q+j)%N] for p,q in P for i in(-1,0,1) for j in(-1,0,1)): continue
        for p in P: used[p]=True
        k+=1; yield P
def paint(T,pal): return np.array(pal,float)[np.clip(np.round(T),0,len(pal)-1).astype(int)]
FLAT=[[(0,0),(0,1)],[(0,0),(0,1),(0,2)],[(0,0),(0,1),(1,1)],[(0,1),(1,0),(1,1)],[(0,0),(0,1),(1,0)]]

# ---------------------------------------------------------------- sandstone
def sandstone(r,pal,beds,wob=.8,grain=9,dip=1,tones=None,slope=1.15):
    """pal: 2 seam tones, then 5 body tones dark to light. beds: [(thickness, kind)] from top to bottom, summing to N.
    kind: m massive, l laminated, c cross-bedded (thin slanting layers that flatten out at the base of the bed)"""
    n=len(beds); start=np.cumsum([0]+[b for b,_ in beds])[:-1]+int(r.integers(N)); W=wave(r); Y=np.stack([steady(np.round(s+wob*(.6*W+.6*wave(r,(1,2))))) for s in start]); T=np.zeros((N,N)); C=np.zeros((N,N),bool); tones=tones or [int(v) for v in r.permutation(np.resize([4,5,3],n))]
    for i,(_,kind) in enumerate(beds):
        F=np.zeros(N); q=int(r.integers(N))
        for g in r.permutation([4,5,7] if r.random()<.5 else [5,5,6]): F[q%N]=-1; F[(q+1)%N]=1; q+=g
        keep=[runs(r,(5,12),(2,5)) for _ in range(N)]
        for x in range(N):
            y0=Y[i,x]; y1=Y[(i+1)%n,x]+(N if i==n-1 else 0); H=max(1,y1-y0)
            for y in range(y0,y1):
                d=y-y0; v=tones[i]
                if kind=='c': v+=F[int(math.floor(x+dip*slope*H*.8*(1-(1-(d+.5)/H)**1.5)+.5))%N]; C[y%N,x]=True
                elif kind=='l' and d%2 and keep[d][x]: v-=1
                T[y%N,x]=v
    for P in dabs(r,grain,FLAT):
        s=r.choice([-1,1,1])
        if not any(C[p] for p in P):
            for p in P: T[p]=np.clip(T[p]+s,2,6)
    for i in range(n):  # the seam between two beds: a broken recess with a lit ledge below
        on=runs(r,(5,12),(1,4)); deep=runs(r,(2,6),(3,8)); up=runs(r,(3,7),(3,6))
        for x in range(N):
            if on[x]: T[(Y[i,x]-1)%N,x]=0 if deep[x] else 1
            if up[x]: T[Y[i,x]%N,x]=6
    return paint(np.clip(T,0,6),pal)
def sandtop(r,pal,soft=(5,8),grain=16,pits=4,ripples=0,light=.86):
    """seen from above: sandy grain in small calm patches, a few pits, sometimes parallel ripple marks; no beds"""
    z=noise(r,soft); T=4.+(z>light)-(z<.24)
    if ripples:
        T=3.+(z>.45); W=wave(r,(1,2)); Y=steady(np.round(1.5*W+r.integers(N)),2)
        for k in range(ripples):
            on=runs(r,(6,11),(2,5)); at=round(k*N/ripples+r.random()*1.5)
            for x in range(N):
                y=Y[x]+at
                if on[x]: T[y%N,x]=5; T[(y+1)%N,x]=2
    for P in dabs(r,grain,[[(0,0),(0,1)],[(0,0),(1,0)],[(0,0),(0,1),(1,0)],[(0,0)]]):
        s=r.choice([-1,1])
        for p in P: T[p]=np.clip(T[p]+s,2,6)
    for P in dabs(r,pits,[[(0,0)],[(0,0),(0,1)],[(0,0),(1,0)]]):
        for p in P: T[p]=1
        y,x=P[-1]; T[(y+1)%N,x]=6
    q=np.array(pal,float); q[2:6]=q[4]+(q[2:6]-q[4])*.62; return paint(T,q)  # body tones sit closer together than on the side

# ---------------------------------------------------------------- limestone
def art(*rows): return [(i,j,c) for i,row in enumerate(rows) for j,c in enumerate(row) if c!='.']
SHELL=[art('.ooo.','o---o'),art('o...','oo..','-ooo','.---'),art('...o','..oo','ooo-','---.'),art('oo...','.ooo.','..-oo'),art('.oooo','oo---')]  # curved shells cut across, each with its shadow
CHIP=[art('oo','.-'),art('ooo','-..'),art('.o','o-'),art('oo'),art('o','o')]
def limestone(r,pal,shells=3,chips=5,pits=4,joints=0,stylo=0,soft=(4,6)):
    """pal: pit, joint, 3 near body tones, shell"""
    z=noise(r,soft); T=2.+(z>.2)+(z>.7); busy=np.zeros((N,N),bool)
    def free(P): return not any(busy[(y+i)%N,(x+j)%N] for y,x in P for i in(-1,0,1) for j in(-1,0,1))
    def mark(P):
        for y,x in P: busy[y%N,x%N]=True
    y0=int(r.integers(N))
    for k in range(stylo):  # stylolite: the toothed seam where limestone dissolved under pressure
        W=wave(r,(1,2)); gap=runs(r,(9,14),(1,3)); lev=[]
        while len(lev)<N: lev+=[(0,1,0,2,0,-1)[len(lev)%6]]*int(r.integers(1,4))
        Y=[int(round(y0+k*N/stylo+.8*W[x]+lev[x])) for x in range(N)]
        for x in range(N):
            a,b=Y[x-1],Y[x]
            if gap[x]:
                for y in range(min(a,b)+(a<b),max(a,b)+(a<=b)): T[y%N,x]=1; mark([(y,x)])
                T[b%N,x]=1; mark([(b,x)])
    for k in range(joints):  # hairline joints: long, thin, crooked and faint
        down=k%2; at=int(r.integers(N)); W=wave(r,(1,2,3)); on=runs(r,(8,13),(2,5)); last=None
        for t in range(N):
            c=int(round(at+2.*W[t])); 
            if on[t]:
                for q in(range(min(last,c),max(last,c)+1) if last is not None and abs(last-c)>1 else [c]): p=(t,q%N) if down else (q%N,t); T[p]=1; mark([p])
            last=c if on[t] else None
    for S,n in((SHELL,shells),(CHIP,chips)):
        order=r.permutation(len(S)); k=0
        for _ in range(300):
            if k>=n: break
            s=S[order[k%len(S)]]; y,x=r.integers(N,size=2); f=r.random()<.5; P=[((y+i)%N,(x+(4-j if f else j))%N,c) for i,j,c in s]
            if not free([p[:2] for p in P]): continue
            for p,q,c in P: T[p,q]=5 if c=='o' else 1
            mark([p[:2] for p in P]); k+=1
    k=0
    for _ in range(300):
        if k>=pits: break
        y,x=r.integers(N,size=2); P=[(y,x)]+([(y,(x+1)%N)] if r.random()<.5 else [])+([((y+1)%N,x)] if r.random()<.25 else [])
        if not free(P): continue
        for i,p in enumerate(P): T[p]=0 if i==0 else 1
        mark(P); k+=1
    return paint(T,pal)

# ---------------------------------------------------------------- travertine
def swell(r,rise,humps=1):
    """one wrap-around wave as a clean staircase: every step is one pixel high and every level at least two wide"""
    k=2*rise*humps; w=np.full(k,2); np.add.at(w,r.choice(k,N-2*k),1); g=([1]*rise+[-1]*rise)*humps; Y=[]; v=0
    for n,d in zip(w,g): Y+=[v]*int(n); v+=d
    return np.roll(Y,int(r.integers(N)))
def travertine(r,pal,rise=2,humps=1,holes=6,bands=7,lines=2):
    """pal: hole, then 6 body tones dark to light. One wave bends every band; here and there a band swells or pinches by a pixel."""
    w=np.ones(bands,int)
    for _ in range(N-bands): w[r.choice(np.flatnonzero(w<4))]+=1
    A=swell(r,rise,humps); at=np.cumsum(w)-w+int(r.integers(N)); Y=np.stack([a+A+(runs(r,(4,8),(6,11)) if b>1 else 0) for a,b in zip(at,w)]); Y=np.vstack([Y,Y[:1]+N]); T=np.zeros((N,N)); tone=[int(r.integers(2,6))]
    for i in range(1,bands): c=[t for t in(2,3,4,5) if 0<abs(t-tone[-1])<3 and(i<bands-1 or t!=tone[0])]; tone.append(int(r.choice(c or [3 if tone[-1]!=3 else 4])))
    for i in range(bands):
        for x in range(N):
            for y in range(Y[i,x],max(Y[i+1,x],Y[i,x]+1)): T[y%N,x]=tone[i]
    for k in range(lines):  # thin bright and dark lines ride the same wave
        i=(k*bands)//lines; on=runs(r,(6,13),(2,5))
        for x in range(N):
            if on[x]: T[Y[i,x]%N,x]=(6,1)[k%2]
    used=np.zeros((N,N),bool); k=0
    for _ in range(600):
        if k>=holes: break
        n=int(r.choice([2,2,3,3,4])); i=int(r.integers(bands)); x0=int(r.integers(N)); up=int(r.integers(2)); P=[((Y[i,(x0+j)%N]-up)%N,(x0+j)%N) for j in range(n)]
        if any(used[(y+a)%N,(x+b)%N] for y,x in P for a in(-2,-1,0,1,2) for b in(-1,0,1)): continue
        for y,x in P: T[y,x]=0; used[y,x]=True
        for y,x in P[1:]:
            if T[(y+1)%N,x]: T[(y+1)%N,x]=min(6,T[(y+1)%N,x]+1)
        k+=1
    return paint(T,pal)

# ---------------------------------------------------------------- shale
def shale(r,pal,sheets=6,tilt=0,flakes=2,wob=.7,fine=.6):
    """pal: 2 gap tones, then 4 sheet tones dark to light. Long partings run across, step up and down and die out;
    fine lines split each sheet again; here and there a sheet has snapped off and shows its thin lit edge."""
    at=np.sort((np.arange(sheets)+r.random(sheets)*.6)*N/sheets); W=wave(r,(1,2)); T=np.zeros((N,N)); tone=[int(v) for v in r.permutation(np.resize([2,3,3,2],sheets))]; Y=np.zeros((sheets+1,N),int)
    for i in range(sheets):
        nxt=at[(i+1)%sheets]+(N if i==sheets-1 else 0) if tilt else at[i]; V=wave(r,(1,2)); q=np.round(at[i]+(nxt-at[i])*np.arange(N)/N+(.25 if tilt else wob)*(.6*W+.6*V)); Y[i]=q if tilt else steady(q)
    Y[sheets]=Y[0]+N
    for i in range(sheets):
        for x in range(N):
            for y in range(Y[i,x],max(Y[i+1,x],Y[i,x]+1)): T[y%N,x]=3 if tilt else tone[i]
    for i in range(sheets):
        on=runs(r,(9,16),(1,4)); deep=runs(r,(5,10),(3,7)); lit=runs(r,(5,10),(4,8)); mid=runs(r,(7,13),(3,6)); dark=r.random()<.7
        for x in range(N):
            y=Y[i,x]; H=Y[i+1,x]-y
            if H>=3 and mid[x] and r.random()<fine+.4: T[(y+1+H//2)%N,x]=1 if dark else 4
            if lit[x] and H>1: T[(y+1)%N,x]=4
            if on[x]: T[y%N,x]=0 if deep[x] else 1
    for k in range(flakes):  # the end of a snapped sheet: bright broken edge, tapering, with a dark gap under it
        i=int(r.integers(sheets)); x,n=int(r.integers(N)),int(r.integers(5,10)); s=int(r.choice([-1,1]))
        for j in range(n):
            q=(x+s*j)%N; y=Y[i,q]+1; T[y%N,q]=5 if j<n-1 else 4
            if j<n-2: T[(y+1)%N,q]=0 if j<n//2+1 else 1
    return paint(T,pal)

# ---------------------------------------------------------------- recipes
SP={k:(c,h(t)) for k,(c,t) in {  # 2 seam tones | 5 body tones dark to light
 'tan':('tan','8C6B40 A98652 C4A26A D0B07A DBBE8A E5CC9C EFDCB4'),
 'gold':('yellow tan','96713A B48D4C CBA861 D9B972 E3C784 ECD598 F4E4B4'),
 'pale':('pale yellow','A58D62 BFA778 D1BC8E DCC99D E5D5AE EDE0BF F6EED5'),
 'buff':('tan','85664A A3825F BC9A74 C9A985 D6B996 E1C9A9 EDDCC3'),
 'ochre':('golden brown','7A5328 986C36 B28446 C19553 CFA664 DBB87A E8CD98'),
 'desert':('orange tan','94623C B27C4F C89567 D5A679 E0B68B EAC7A0 F4DBBC'),
 'red':('orange red','6E2E16 8F4120 A95428 B96231 C8723C D6854C E5A06A'),
 'rust':('red brown','5C2A1E 7A3A28 934A33 A4573D B26549 C27858 D69574'),
 'canyon':('red','6B2618 8A3522 A5462E B55539 C46647 D37B5A E49A7A'),
 'white':('white','A49C8C BEB6A6 D3CDBF DED9CD E8E4DA F0EDE5 FAF8F3'),
}.items()}
LP={k:(c,h(t)) for k,(c,t) in {  # pit, joint | 3 body tones | shell
 'chalk':('cream white','A39C8C C4BDAD DAD4C6 E3DED1 EAE6DB F9F7F1'),
 'bone':('cream','9A8E76 BDB199 D3C8B1 DDD3BE E5DCC9 F6F0E2'),
 'dove':('pale gray','8E8C86 B1AFA8 C8C6BF D2D0C9 DAD8D2 F0EEE9'),
 'warm':('pale beige','8F8370 B2A691 C9BEAA D3C9B6 DCD3C2 F1EADC'),
 'gray':('gray','62655F 81847E 989B95 A3A6A0 ADB0AA D0D2CC'),
 'graywarm':('gray','6A665F 8A857D A09B92 AAA59C B4AFA6 D6D2C9'),
 'graycool':('gray','64676A 83878A 9A9DA0 A5A8AA AFB2B3 D3D6D6'),
}.items()}
TP={k:(c,h(t)) for k,(c,t) in {  # hole | 6 body tones dark to light
 'classic':('beige','6E5A44 A8937A BBA78D CBB9A0 D8C9B3 E3D7C4 F0E8DA'),
 'gray':('gray beige','62594E 978C7E AA9F91 BBB1A3 C9C1B4 D7D0C5 E9E4DB'),
 'gold':('golden beige','75582F B0905E C3A574 D2B88A DFC9A0 E9D8B6 F5EAD2'),
 'rose':('pinkish beige','72523F AE8C78 C09F8B CFB29F DBC3B2 E6D4C6 F3E7DD'),
 'cream':('cream','86704F C3AE8C D3C0A0 DFCFB2 E8DBC3 F0E6D3 FAF4E8'),
 'ivory':('cream','857A68 C6BBA8 D5CBBA E0D8C9 E9E2D6 F1ECE2 FBF8F2'),
 'brown':('brown','3E2A1C 6F5039 82614A 96745B A9886E BD9F86 D5BEA8'),
 'walnut':('brown','38291F 63503F 766250 8A7662 9E8A76 B3A18D CEC0AF'),
}.items()}
HP={k:(c,h(t)) for k,(c,t) in {  # 2 gap tones | 4 sheet tones dark to light
 'slaty':('dark gray','25272B 34373C 4A4D53 575B61 6B6F76 868B92'),
 'mud':('dark gray brown','28241F 393530 504A43 5E5750 736B62 8F867B'),
 'plum':('dark purple gray','282429 393439 4F494F 5D565D 716971 8D858D'),
 'olive':('dark greenish gray','262826 383B38 4E524E 5C605B 71756F 8E928B'),
 'gray':('gray','3B3E42 50545A 6B7077 797E85 8D9299 A9AEB4'),
 'graywarm':('gray','3F3C38 55514C 716C66 7F7A73 948E87 AFA9A1'),
 'black':('black','0D0E10 17181B 25272B 2F3236 41454B 5C6168'),
 'blackbrown':('black','0F0D0B 1A1715 292522 34302C 48423D 655E57'),
 'red':('dark red','32191A 482425 643536 744141 8A5350 A77068'),
 'maroon':('dull red','2E1D1E 432A2B 5C3B3B 6C4745 805855 A27B76'),
}.items()}
R=[]  # (name, palette, visible feature, seed, extras)
def add(name,*S): R.extend((name,*s,*([{}] if len(s)==3 else [])) for s in S)
def B(s): return [(int(w[:-1]),w[-1]) for w in s.split()]
UNEVEN='rock layers of uneven thickness'; CROSS='slanting cross-bedded layers between flat beds'; THIN='thin and thick sandy layers'
add('sandstone',('tan',CROSS,1,dict(beds=B('7c 3l 6m'))),('gold',UNEVEN,2,dict(beds=B('5m 2l 6m 3m'))),('buff',CROSS,3,dict(beds=B('4m 8c 4l'),dip=-1)),('ochre',THIN,4,dict(beds=B('2m 5l 3m 6l'))),
 ('pale','slanting cross-bedded layers and wavy seams',5,dict(beds=B('6m 7c 3l'),wob=1.7,grain=14)),('desert',CROSS,6,dict(beds=B('6c 6c 4m'))),('tan',UNEVEN,7,dict(beds=B('3m 7m 2l 4m'),wob=1.4)))
add('red sandstone',('red',CROSS,1,dict(beds=B('8c 3m 5l'))),('rust',UNEVEN,2,dict(beds=B('4m 6m 2l 4m'))),('canyon',THIN,3,dict(beds=B('5l 3m 8l'),wob=1.2)))
add('white sandstone',('white',CROSS,1,dict(beds=B('7c 4m 5l'))),('white',UNEVEN,2,dict(beds=B('4m 7m 3l 2m'))),('white',THIN,3,dict(beds=B('3l 6l 7c'),dip=-1)))
add('polished sandstone',('tan',THIN,1,dict(beds=B('6l 4m 6l'),grain=4,polish='bevel')),('buff',CROSS,2,dict(beds=B('8c 3m 5m'),grain=4,polish='bevel')))
GR='calm sandy grain with small pits'; RIP='sandy grain with soft ripple marks'
add('sandstone, top face',('tan',GR,1),('gold',GR,2,dict(pits=6)),('buff',RIP,3,dict(ripples=3,pits=2)),('pale',GR,4,dict(pits=3,light=.75)),('desert',RIP,5,dict(ripples=2)),('ochre',GR,13,dict(pits=5,grain=20)))
add('red sandstone, top face',('red',GR,1),('rust',RIP,2,dict(ripples=3,pits=2)),('canyon',GR,40,dict(pits=5,grain=18)))
SH='curved shells and broken shell pieces'; PT='many small pits in a soft matte surface'; JT='thin hairline joints and a few shell pieces'; ST='a thin toothed seam and small shells'
add('limestone',('chalk',SH,1),('bone',JT,2,dict(joints=2,shells=1,chips=4)),('dove',SH,3,dict(shells=4,pits=2)),('warm',PT,4,dict(pits=12,shells=0,chips=3)),('bone',ST,5,dict(stylo=1,shells=2)),('chalk',JT,6,dict(joints=2,shells=0,chips=4,pits=5)),
 ('warm',SH,7,dict(shells=4,chips=3)),('dove',ST,8,dict(stylo=1,shells=1,pits=5)),('bone',PT,9,dict(pits=10,shells=1,chips=2)),('chalk',ST,10,dict(stylo=2,shells=0,chips=5)))
add('gray limestone',('gray',SH,1),('graywarm',JT,2,dict(joints=2,shells=1)),('graycool',ST,3,dict(stylo=1,shells=2)),('gray',PT,4,dict(pits=11,shells=0)))
add('polished limestone',('bone',SH,1,dict(shells=4,chips=4,pits=1,polish='bevel')),('dove',SH,2,dict(shells=5,chips=3,pits=1,polish='bevel')))
WV='wavy bands with small flat holes'; SB='soft gently waving bands with a few holes'; TB='many thin wavy bands and holes'; SW='wide swelling wavy bands and long holes'
add('travertine',('classic',WV,1),('gray',WV,2,dict(rise=2,humps=2)),('gold',SB,3,dict(rise=1)),('rose',TB,4,dict(bands=10,lines=3)),('classic',SW,5,dict(rise=3,bands=6,holes=5)),('gray',TB,6,dict(rise=1,humps=2,bands=10,holes=7)),
 ('gold',WV,7),('classic',SB,8,dict(rise=1,bands=8,holes=8)),('rose',SW,9,dict(rise=3,bands=6,holes=5)),('gray',SB,10,dict(rise=1,bands=6)))
add('cream travertine',('cream',WV,1),('ivory',TB,2,dict(bands=9)),('cream',SW,3,dict(rise=3,bands=6)))
add('brown travertine',('brown',WV,1),('walnut',SW,2,dict(rise=3,bands=7)),('brown',TB,3,dict(rise=1,bands=10,humps=2)))
FL='thin flaky layers splitting apart'; TI='thin tilted flaky layers'; TG='very thin tight layers'; BR='thin dark sheets with broken, snapped-off edges'
add('shale',('slaty',FL,1),('mud',TG,2,dict(sheets=7,flakes=1)),('plum',TI,3,dict(tilt=1)),('olive',BR,4,dict(sheets=5,flakes=3)),('slaty',TI,5,dict(tilt=1,sheets=5)),('mud',FL,6,dict(wob=1.1)),
 ('plum',TG,7,dict(sheets=7,flakes=1)),('slaty',BR,8,dict(sheets=4,flakes=3)),('olive',FL,9),('mud',BR,10,dict(sheets=5,flakes=3)))
add('gray shale',('gray',FL,1),('graywarm',TI,2,dict(tilt=1)),('gray',TG,3,dict(sheets=7,flakes=1)),('graywarm',BR,4,dict(sheets=5,flakes=3)))
add('black shale',('black',FL,1),('blackbrown',TG,2,dict(sheets=7,flakes=2)))
add('red shale',('red',FL,1),('maroon',BR,2,dict(sheets=5,flakes=3)))
WHY={'sandstone':'sand settled in beds and dunes, then hardened','limestone':'shells and lime mud piled up on an old sea floor','travertine':'mineral springs left layer upon layer of lime around gas bubbles','shale':'fine mud was pressed into paper-thin layers'}
HAND={  # data/blocks_src/<name>.pxg, placed by hand: (colour, visible feature)
 'layered_sandstone_1':('tan','slanting cross-bedded layers above flat beds'),
 'layered_sandstone_2':('tan','cross-bedded layers slanting in opposite directions'),
 'layered_red_sandstone_1':('red','rock layers of uneven thickness with a row of small hollows'),
 'layered_red_sandstone_2':('orange red','tall sweeping cross-bedded layers'),
 'layered_limestone_1':('cream','a curved shell, broken shell pieces and pits'),
 'layered_limestone_2':('pale gray','a thin toothed seam, shell pieces and pits'),
 'layered_travertine_1':('beige','wavy bands with small flat holes'),
 'layered_travertine_2':('gray beige','tight wavy bands with many small holes'),
 'layered_shale_1':('dark gray','thin flaky layers splitting apart'),
 'layered_shale_2':('dark gray brown','thin tilted sheets flaking off in steps'),
}
MATS=[('sandstone',SP,sandstone),('limestone',LP,limestone),('travertine',TP,travertine),('shale',HP,shale)]
def draw(name,pal,part,seed,extra):
    m,P,f=next(q for q in MATS if q[0] in name); f=sandtop if 'top face' in name else f; k=dict(extra); how=k.pop('polish',None); c,tones=P[pal]
    return finish(f(rng(f'{name}/{pal}/{part}/{seed}'),tones,**k),how),c,part
def textures():
    done=set()
    for name,*spec in R:
        mat=next(q[0] for q in MATS if q[0] in name); face=dict(face='top' if 'top face' in name else 'side') if mat=='sandstone' else {}
        out=lambda a,c,p:dict(name=name,px=np.clip(np.asarray(a,float),0,255).round().astype(np.uint8),tile=True,material=mat,**face,colour=c,part=p,why=WHY[mat])
        if name not in done:
            done.add(name)
            for f in sorted(SRC.glob(f"layered_{name.replace(',','').replace(' ','_')}_[0-9].pxg")): yield out(np.asarray(to_image(load_pxg(f)).convert('RGB')),*HAND[f.stem])
        yield out(*draw(name,*spec))
if __name__=='__main__':
    O=pathlib.Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True); n=collections.Counter()
    for t in textures(): k=t['name'].replace(',','').replace(' ','_'); Image.fromarray(t['px']).save(O/f"{k}_{n[k]}.png"); n[k]+=1
    print(sum(n.values()),dict(n))
