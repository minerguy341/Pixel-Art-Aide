"""Original (CC0) 16x16 seamless granite and marble, drawn so each stone shows what makes it recognisable.
granite: interlocking mineral grains, each grain one mineral (feldspar, quartz, dark mica), never per-pixel noise
marble:  a calm softly clouded body crossed by thin wandering, branching veins that wrap around the tile
usage: blocks_stone.py OUTDIR   saves every texture as a PNG.   textures() yields them; the six hand-drawn ones come from data/blocks_src/*.pxg"""
import collections,math,pathlib,sys,zlib
import numpy as np
from PIL import Image
HERE=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(HERE),str(HERE.parent)]
from synth2 import noise
from aide.grid import load_pxg,to_image
N=16; SRC=HERE/'data/blocks_src'
OFF=np.array([(i*N,j*N) for i in(-1,0,1) for j in(-1,0,1)],float); YX=np.stack(np.mgrid[:N,:N],-1).astype(float)
def rng(s): return np.random.default_rng(zlib.crc32(s.encode()))
def far(P,Q,M=np.eye(2)):
    """wrap-around distance from every P to every Q, measured after the 2x2 stretch M"""
    d=P[...,None,None,:]-Q[:,None,:]-OFF; return np.sqrt(((d@M.T)**2).sum(-1)).min(-1)

# ---------------------------------------------------------------- granite
def stretch(ang,k):
    """metric that makes grains k times longer along ang (degrees, 0 = horizontal)"""
    c,s=math.cos(math.radians(ang)),math.sin(math.radians(ang)); u=np.array([[-s,c],[c,s]]); return np.diag([k**-.5,k**.5])@u
def grains(r,n,M,uneven):
    """n crystals that grew until they met: a wrap-around Voronoi map with crystals of uneven size"""
    S=r.random((1,2))*N
    while len(S)<n: c=r.random((24,2))*N; S=np.vstack([S,c[far(c,S,M).min(1).argmax()]])
    D=far(YX,S,M)-r.random(n)*uneven+r.random((N,N,n))*.35; L=D.argmin(-1)
    return np.unique(L,return_inverse=True)[1].reshape(N,N)
def touching(L):
    T=collections.defaultdict(set)
    for ax in(0,1):
        for a,b in zip(L.ravel(),np.roll(L,-1,ax).ravel()):
            if a!=b: T[a].add(b); T[b].add(a)
    return T
def tint(r,L,q,T,same=None):
    """neighbouring crystals of one mineral get different tones, so every crystal edge shows"""
    K=L.max()+1; tone=np.full(K,-1); used=[0]*q; size=np.bincount(L.ravel(),minlength=K)
    for k in r.permutation(K): near=[sum(tone[j]==t and (same is None or same[j]==same[k]) for j in T[k]) for t in range(q)]; tone[k]=min(range(q),key=lambda t:(near[t],used[t],r.random())); used[tone[k]]+=size[k]
    return tone
def facets(r,L,tn,p,least=5):
    """light catches the upper left tip of a crystal, its lower right tip falls into shade"""
    for k in range(L.max()+1):
        c=np.argwhere(L==k)
        if len(c)<least or r.random()>p: continue
        s=((c-c[0]+N//2)%N).sum(1); tn[tuple(c[s.argmin()])]+=1; tn[tuple(c[s.argmax()])]-=1
def granite(r,minerals,big=34,n=96,ang=0,long=1,uneven=1.1,clump=0,laths=0,facet=.6,polish=None):
    """minerals: [(share, tones dark to light, keep apart?)]. The first is the main feldspar: `big` large calm crystals.
    The others are smaller crystals wedged between them, cut from a finer map of n."""
    M=stretch(ang,long); B=grains(r,big,M,uneven); L=grains(r,n,M,uneven); K=L.max()+1; size=np.bincount(L.ravel(),minlength=K); T=touching(L); z=noise(r,(2,4)); field=clump*np.array([z[L==k].mean() for k in range(K)]); kind=np.zeros(K,int)
    for m,(share,_,apart) in list(enumerate(minerals))[:0:-1]:
        left=share*N*N; rank=r.random(K)+(field if m==3 else -field)
        for k in np.argsort(-rank):
            if left<=0: break
            if kind[k] or size[k]>left+2 or apart and any(kind[j]==m for j in T[k]): continue
            kind[k]=m; left-=size[k]
    top=np.array([len(m[1])-1 for m in minerals]); kd=kind[L]; tn=tint(r,B,top[0]+1,touching(B))[B]; facets(r,B,tn,facet); t2=tint(r,L,2,T,kind)[L]; facets(r,L,t2,facet,4); tn=np.where(kd>0,t2,tn).astype(int)
    P=[]
    for _ in range(300):  # big box-shaped feldspar crystals set in finer rock
        if len(P)>=laths: break
        h,w=[(3,5),(5,3),(3,4),(4,3),(2,5),(3,3)][r.integers(6)]; y,x=r.integers(N,size=2)
        if any(min((y+h/2-p-u/2)%N,(p+u/2-y-h/2)%N)<(h+u)/2+1.4 and min((x+w/2-q-v/2)%N,(q+v/2-x-w/2)%N)<(w+v)/2+1.4 for p,q,u,v in P): continue
        P.append((y,x,h,w)); cut={(0,0),(h-1,w-1)} if r.random()<.5 else {(0,w-1),(h-1,0)}
        for i in range(h):
            for j in range(w):
                if (i,j) in cut and h*w>9: continue
                Y,X=(y+i)%N,(x+j)%N; kd[Y,X]=1; tn[Y,X]=top[1]-(i==h-1 or j==w-1)*1
    if polish=='bevel': tn[0]+=1; tn[1:,0]+=1; tn[-1]-=1; tn[:-1,-1]-=1
    a=np.array([[np.asarray(minerals[kd[y,x]][1][int(np.clip(tn[y,x],0,top[kd[y,x]]))],float) for x in range(N)] for y in range(N)])
    return finish(a,polish)
def finish(a,polish,most=12):
    """polished stone: a soft bevel (lit top and left, shaded bottom and right), a lit top edge, or a diagonal sheen; the grain stays visible"""
    if not polish: return a
    a=a.copy(); hi=lambda c,t:c+np.clip((252-c.max(-1,keepdims=True))*.4,4,30)*t; lo=lambda c,t:c*(1-.42*t)
    if polish=='bevel': a[0]=hi(a[0],1); a[1:,0]=hi(a[1:,0],.7); a[-1]=lo(a[-1],.5); a[1:-1,-1]=lo(a[1:-1,-1],.3)
    elif polish=='rim': a[0]=hi(a[0],1); a[1]=hi(a[1],.35); a[-1]=lo(a[-1],.4)
    else:
        for y in range(N):
            for x in range(N): k=(x+y)%N; a[y,x]=hi(a[y,x],.6 if k in(3,4,5) else .4 if k==8 else 0)
    a=a.round(); C,n=np.unique(a.reshape(-1,3),axis=0,return_counts=True); C=list(map(tuple,C)); n=dict(zip(C,n))
    while len(C)>most:  # keep the palette small: merge the two closest colours, the commoner one wins
        d,u,v=min((sum((i-j)**2 for i,j in zip(u,v))*min(n[u],n[v])**.5,u,v) for i,u in enumerate(C) for v in C[i+1:]); keep,gone=(u,v) if n[u]>=n[v] else (v,u); a[(a==gone).all(-1)]=keep; n[keep]+=n[gone]; C.remove(gone)
    return a

# ---------------------------------------------------------------- marble
def line(P):
    """1px-thin 8-connected walk through real points; keeps coordinates unwrapped"""
    o=[]
    for (y,x),(v,u) in zip(P,P[1:]):
        k=int(max(abs(v-y),abs(u-x))*2)+1
        for t in range(k): q=(round(y+(v-y)*t/k),round(x+(u-x)*t/k)); o+=[q] if not o or o[-1]!=q else []
    i=1
    while i<len(o)-1:  # drop the inner pixel of every L corner
        a,b,c=o[i-1:i+2]
        if abs(a[0]-c[0])==1 and abs(a[1]-c[1])==1: del o[i]
        else: i+=1
    return o
def vein(r,at,wind,wob,kinks):
    """a crooked line that leaves the tile and comes back in at its own start: total travel is a whole number of tiles"""
    w=np.array(wind,float)*N; L=np.hypot(*w); u=np.array([-w[1],w[0]])/L; k=max(2,round(kinks*L/N)); t=np.sort((np.arange(k)+r.random(k)*.7)/k); s=r.permutation(np.resize([1,-1],k))*(.35+.65*r.random(k))*wob
    P=[np.array(at)+w*a+u*b for a,b in zip(t,s)]; P.append(P[0]+w); o=line([tuple(p) for p in P]); return o[:-1]
def twig(r,p,d,n):
    y,x=map(float,p); o=[]; a=math.atan2(*d)
    for _ in range(n): a+=(r.random()-.5)*1.1; y+=math.sin(a)*1.05; x+=math.cos(a)*1.05; o.append((y,x))
    return line([p]+o)[1:]
def marble(r,body,veins,runs,clouds=(.28,.8),flow=0,twigs=2,low=.2,halo=.3,swell=.1,twig_len=(4,8),wide=0,polish=None):
    """body: 3 near tones; veins: tones from faint to core; runs: [(start, winding, wobble, kinks, strength 0-1)]
    A vein is dark only along part of its length and fades to `low` of its strength elsewhere, so it never looks like a marker stroke."""
    V=np.zeros((N,N)); core=[]; q=len(veins); z=noise(r,(2,4,8))
    def put(p,v): y,x=int(p[0])%N,int(p[1])%N; V[y,x]=max(V[y,x],v)
    for at,wind,wob,kinks,power in runs:
        o=vein(r,at,wind,wob,kinks); m=len(o); ph=r.random(3)*2*math.pi; core.append((o,power)); e=np.array([sum(math.sin(2*math.pi*f*i/m+h)/f**.6 for f,h in zip((1,2,3),ph)) for i in range(m)]); e=(e-e.min())/(e.max()-e.min())
        for i,p in enumerate(o):
            v=power*(low+(1-low)*e[i])-.1*r.random(); put(p,max(v,.05))
            a=o[(i+1)%m]; side=(1,0) if abs(a[1]-p[1])>=abs(a[0]-p[0]) else (0,1)
            if e[i]>1-swell: put((p[0]+side[0],p[1]+side[1]),v-.3)
            elif v>.4 and r.random()<halo: put((p[0]+side[0],p[1]+side[1]),.12)
            if r.random()<wide:  # soft vein: a pale band on both sides
                for k in(-1,1,2 if e[i]>.5 else 1): put((p[0]+side[0]*k,p[1]+side[1]*k),.12)
    for b in range(twigs):
        o,power=core[b%len(core)]
        for _ in range(12):  # a twig needs room: it may not run along another vein
            i=int(r.integers(len(o))); d=np.subtract(o[(i+2)%len(o)],o[i]) if i+2<len(o) else np.subtract(o[i],o[i-2]); a=math.atan2(*d)+r.choice([-1,1])*(.7+r.random()*.6); w=twig(r,o[i],(math.sin(a),math.cos(a)),int(r.integers(*twig_len))); ok=[]
            for j,p in enumerate(w):
                R=range(-min(j,2),min(j,2)+1)
                if j>1 and any(V[(p[0]+y)%N,(p[1]+x)%N]>.13 for y in R for x in R): break
                ok.append(p)
            if len(ok)>=4: break
        else: continue
        for j,p in enumerate(ok): put(p,power*.75*(1-j/len(ok))+.1)
    if flow:  # clouds hang along one side of the veins instead of lying at random
        Q=np.array([p for o,_ in core for p in o],float)%N; near=np.exp(-far((YX-(1.5,1))%N,Q).min(-1)/2.2); z=z*(1-flow)+(1-near/near.max())*flow; z=z.argsort(axis=None).argsort().reshape(N,N)/(N*N-1)
    a=np.array(body,float)[(z>clouds[0]).astype(int)+(z>clouds[1])]; k=np.clip(np.ceil(V*q).astype(int),0,q)
    for i in range(1,q+1): a[k==i]=veins[i-1]
    return finish(a,polish)

# ---------------------------------------------------------------- recipes
def h(s): return [tuple(int(c[i:i+2],16) for i in(0,2,4)) for c in s.split()]
# palette: colour, visible feature, tones (dark to light) of main feldspar | second feldspar | quartz | dark mica
GP={k:(c,p,*map(h,t.split('|'))) for k,(c,p,t) in {
 'salmon':('pink brown','salmon pink, gray and dark brown mineral grains','9E6754 AC735E B7806A|D4AB97 DEBDAB|9B9491 ADA7A3|45312E 624640'),
 'warm':('pink brown','rosy brown, tan, gray and black mineral grains','946A5E A3776A B08578|D6B8AA E1CABF|938C89 A69F9C|3E3131 5B4643'),
 'mauve':('pink gray','dusty pink, gray and black mineral grains','967A78 A48785 B09491|D2B8B0 DCC8C0|87888C 9C9CA2|423C40 5C5458'),
 'ash':('gray','gray, white and black mineral grains','8D8E92 9A9B9E A6A7AA|D1D1D0 DEDEDC|7A7D82 A29B91|35363B 53555B'),
 'rose':('pink','pink, white and dark gray mineral grains','C7928B D29F97 DBACA3|EFD8CE F5E4DC|A69F9F B8B2B1|4A4044 6B5D60'),
 'coral':('pink','coral pink, cream and gray mineral grains','CC8473 D8927F E1A08D|F1D4C1 F6E2D3|9D9897 B1ADAB|4C3A3A 705450'),
 'blush':('pink','pale pink, gray and black mineral grains','D4AAA8 DDB6B3 E4C2BE|F4E4DE F9EEEA|AAA9AF BCBBC0|3D3A40 625C62'),
 'gray':('gray','light gray, dark gray and black mineral grains','888B90 95989C A3A5A8|CBCCCD D8D9D9|666A70 767A80|2F3136 484B51'),
 'bluegray':('blue gray','blue gray, white and rust brown mineral grains','838D9A 8F99A5 9CA6B1|C9D0D5 D9DEE2|9C8B7C A89889|2F343D 4A505B'),
 'graywarm':('gray','warm gray, dusty pink and black mineral grains','928E88 A09B94 ACA7A0|D4CFC6 E1DDD4|AE9A92 BDABA3|3A3735 57524E'),
 'white':('white','white and gray crystals with black mica flecks','D5D5D2 DEDEDB E5E5E2|F7F7F4 FBFBF9|A5A7AB B6B8BA|33353A 5E6166'),
 'cream':('white','cream white crystals, gray quartz and black flecks','DBD4C5 E4DDD0 EAE4D9|F9F6EF FCFAF6|ACA7A1 BCB7B0|3A3634 6A625C'),
 'red':('red','red, gray and black mineral grains','924031 A04A38 AC5642|CE836B DA977F|887D7B 9B908E|2E2224 4C3634'),
 'crimson':('red','dark red, pink and black mineral grains','7D3533 8C3E3A 9A4843|C27D73 D09185|7D7779 90898A|28202A 443438'),
 'orange':('red','orange red, tan and dark brown mineral grains','A35335 B25E3E BD6A4A|DC9F7C E4B190|8F857D A1978D|3A2822 583C32'),
 'black':('black','black, dark gray and silver mineral grains','23242A 2B2D33 34373E|848990 9FA4AC|565B62 666A72|101115 17181C'),
 'blackblue':('black','black crystals with gray and silver flecks','1F2127 272A30 30343B|8F96A1 ADB3BC|4D5561 5D6673|0E0F13 15171C'),
 'blackbrown':('black','black, dark brown and tan mineral grains','282323 312B2A 3C3432|9E8673 B49A85|60524C 706159|121011 1A1717'),
 'brown':('brown','brown, gold and black mineral grains','765A3E 846649 927354|C6A578 D6B98C|8D8377 9F9587|2E2620 4A3C30'),
}.items()}
# structure of the rock: shares of (second feldspar, quartz, mica) and how the crystals are laid out
GS={
 'medium':dict(sh=(.13,.12,.10)),
 'coarse':dict(sh=(.15,.15,.12),big=24,n=66,uneven=1.2),
 'fine':dict(sh=(.15,.14,.13),big=52,n=128,uneven=.5),
 'laths':dict(sh=(.0,.12,.11),n=104,laths=5),
 'pepper':dict(sh=(.08,.10,.15),big=26,n=124,uneven=1.1),
 'blotch':dict(sh=(.13,.16,.13),n=108,clump=.45),
 'slant':dict(sh=(.14,.13,.11),big=32,n=90,ang=35,long=1.8),
 'smooth':dict(sh=(.10,.09,.07),big=26,n=100,uneven=.9),
}
G=[]  # (name, palette, structure, seed, extras)
def g(name,*S): G.extend((name,*s,*([{}] if len(s)==3 else [])) for s in S)
g('granite',('salmon','medium',39),('salmon','coarse',17),('mauve','medium',35),('warm','pepper',9),('salmon','laths',5),('ash','medium',28),('salmon','slant',1),('warm','coarse',18),('mauve','laths',20),('salmon','fine',33),('graywarm','pepper',17),('warm','medium',34),('mauve','pepper',35))
g('pink granite',('rose','medium',35),('coral','coarse',23),('blush','pepper',5),('rose','laths',23),('coral','slant',10))
g('gray granite',('gray','medium',2),('bluegray','coarse',16),('graywarm','fine',15),('gray','laths',1),('bluegray','slant',34),('gray','blotch',12))
g('white granite',('cream','medium',25),('white','pepper',2),('cream','laths',32),('white','slant',19))
g('red granite',('red','medium',37),('crimson','medium',39),('orange','laths',19),('red','slant',6),('crimson','fine',20))
g('black granite',('black','medium',38),('blackblue','pepper',12),('blackbrown','medium',39),('black','laths',21),('blackblue','slant',40))
g('brown granite',('brown','medium',7),('brown','laths',28))
g('polished granite',('salmon','smooth',17,dict(polish='bevel')),('ash','smooth',27,dict(polish='bevel')),('mauve','smooth',31,dict(polish='rim')),('red','coarse',25,dict(polish='bevel')),('black','smooth',3,dict(polish='bevel')))

# palette: colour, visible feature, body tones | vein tones faint to core
MP={k:(c,p,*map(h,t.split('|'))) for k,(c,p,t) in {
 'carrara':('white','gray veins','DEDFE2 E8E9EB F1F1F2|CBCDD3 A9ADB7 818693'),
 'gold':('white','golden veins','E6E2DA EFECE5 F6F4EF|DDD0B6 C8AE7C A08350'),
 'ivory':('white','gray brown veins','E2DFD8 EBE8E2 F3F1EC|D0CBC2 B1A99D 8B8176'),
 'snow':('white','pale gray veins','E8EAEC F0F1F3 F8F8F9|D5D8DE B0B6C1 8C93A2'),
 'nero':('black','white veins','17181C 1F2025 282A30|4E5159 90949C D6D8DB'),
 'nerogold':('black','golden veins','191718 221F20 2C2829|574A38 987C4C D8B878'),
 'nerogreen':('black','pale green gray veins','1A1E1F 23292A 2D3435|4A5A58 7FA097 BFD8CE'),
 'verde':('green','pale green veins','24493C 2D5746 386652|568670 8CB59D C9E2D1'),
 'verdedark':('green','white veins','1B3A32 234639 2C5444|4A7565 8FB5A4 DCEBE2'),
 'mint':('green','dark green veins','A9CDB7 B7D8C3 C6E2D0|93BBA3 6A9A80 45755E'),
 'cream':('cream','brown veins','DDD0B8 E7DCC7 EEE5D4|CDB999 AF9672 8C7252'),
 'creamrust':('cream','rust coloured veins','E0D0B4 E9DCC3 F1E7D3|D4B290 B9825C 8F5638'),
 'rosa':('pink','red brown veins','DDB4AC E6C2BA EED0C8|CC9A90 AE7268 864C46'),
 'rosawhite':('pink','white veins','CB928E D69F9A E0ADA7|E6C1BB F2DCD6 FCF4F0'),
 'grigio':('gray','white veins','70747C 7D8189 8B8F97|A3A7AE C6C9CE ECEDEF'),
 'grigiodark':('gray','dark gray veins','A2A6AE AFB3BA BCC0C6|92969F 6F737D 4C5059'),
}.items()}
def d(at,wind,wob=1.6,kinks=4,power=1.): return (at,wind,wob,kinks,power)
M=[]
def m(name,*S): M.extend((name,*s,*([{}] if len(s)==3 else [])) for s in S)
MS={  # vein plans; winding (1,1) runs down-right, (1,-1) down-left, (0,1) across, (1,0) down
 'diagonal':dict(runs=[d((3,0),(1,1))],twigs=3),
 'pair':dict(runs=[d((2,1),(1,-1),1.4,5),d((9,2),(1,-1),1.8,4,.55)],twigs=1),
 'across':dict(runs=[d((4,0),(0,1),1.7,5),d((11,5),(0,1),1.3,3,.5)],twigs=3),
 'down':dict(runs=[d((0,5),(1,0),2.6,2)],twigs=2),
 'net':dict(runs=[d((1,3),(1,1),1.8,5),d((6,12),(1,0),2,4,.6)],twigs=3),
 'steep':dict(runs=[d((0,3),(2,1),1.2,4,.95)],twigs=1),
 'shallow':dict(runs=[d((3,0),(1,2),1.2,4,.95)],twigs=1),
 'cloudy':dict(runs=[d((5,2),(1,1),2.4,3,.85)],twigs=2,flow=.75,clouds=(.35,.7),halo=.8,swell=.25),
 'bold':dict(runs=[d((2,8),(1,-1),2.,4)],twigs=2,swell=.45,halo=.6,flow=.5),
 'hairline':dict(runs=[d((4,1),(1,1),1.8,6,.7),d((12,3),(0,1),1.6,5,.5)],twigs=4,halo=.05,swell=0),
 'soft':dict(runs=[d((4,0),(1,1),2.2,3,.7)],twigs=1,wide=.85,flow=.6,clouds=(.3,.65)),
}
# plain 'marble' is always pale: people who want another colour say so
m('marble',('carrara','diagonal',20),('ivory','net',11),('carrara','cloudy',12),('ivory','bold',2),('gold','pair',34),('carrara','down',4),('snow','hairline',17),('cream','diagonal',4),('carrara','bold',33),('carrara','steep',34),('carrara','soft',5))
m('white marble',('carrara','net',27),('gold','diagonal',18),('snow','bold',38),('carrara','across',39),('ivory','shallow',24),('gold','soft',29))
m('black marble',('nero','net',2),('nerogold','diagonal',8),('nero','across',19),('nerogreen','pair',30),('nero','cloudy',14))
m('green marble',('verde','cloudy',9),('verdedark','pair',23),('mint','diagonal',17),('verde','net',16))
m('cream marble',('cream','across',27),('creamrust','hairline',15),('cream','bold',31),('creamrust','diagonal',20),('cream','soft',12))
m('pink marble',('rosa','diagonal',40),('rosawhite','net',11),('rosa','cloudy',26),('rosawhite','pair',20))
m('gray marble',('grigio','diagonal',16),('grigiodark','bold',37),('grigio','across',22),('grigiodark','shallow',24))
m('polished marble',('carrara','pair',20,dict(polish='bevel')),('nero','diagonal',38,dict(polish='sheen')),('cream','net',15,dict(polish='bevel')),('ivory','bold',38,dict(polish='rim')))
WHY={'granite':'slowly cooling magma grew crystals of several minerals','marble':'impurities in the limestone were pressed into veins'}
FEEL={'coarse':'coarse ','fine':'fine ','laths':'large blocky crystals among ','smooth':'smooth polished ',  # how the structure reads in words
 'soft':'wide soft ','cloudy':'soft cloudy ','bold':'bold ','net':'branching ','hairline':'very thin '}
HAND={  # data/blocks_src/<name>.pxg, placed by hand
 'stone_granite_1':('pink brown','salmon pink, cream, gray and brown mineral grains'),
 'stone_pink_granite_1':('pink','large pink crystals with white, gray and black grains between them'),
 'stone_white_granite_1':('white','white and gray crystals with black mica flecks'),
 'stone_marble_1':('white','a thin gray vein that forks'),
 'stone_black_marble_1':('black','a thin white vein with faint gray branches'),
 'stone_green_marble_1':('green','pale green branching veins'),
}
def draw(name,pal,style,seed,extra):
    r=rng(f'{name}/{pal}/{style}/{seed}')
    if 'granite' in name:
        c,part,F,P,Q,B=GP[pal]; part=(FEEL['smooth'] if extra else FEEL.get(style,''))+part; k={**GS[style],**extra}; p,q,b=k.pop('sh'); return granite(r,[(1,F,0),*((t,T,not k.get('clump')) for t,T in((p,P),(q,Q),(b,B)))],**k),c,part
    c,part,body,veins=MP[pal]; part=('a glossy surface with ' if extra else '')+FEEL.get(style,'thin ')+part; return marble(r,body,veins,**{**MS[style],**extra}),c,part
def textures():
    done=set()
    for name,*spec in G+M:
        mat='granite' if 'granite' in name else 'marble'; out=lambda a,c,p:dict(name=name,px=np.clip(np.asarray(a,float),0,255).round().astype(np.uint8),tile=True,material=mat,colour=c,part=p,why=WHY[mat])
        if name not in done:
            done.add(name)
            for f in sorted(SRC.glob(f"stone_{name.replace(' ','_')}_[0-9].pxg")): yield out(np.asarray(to_image(load_pxg(f)).convert('RGB')),*HAND[f.stem])
        yield out(*draw(name,*spec))
if __name__=='__main__':
    O=pathlib.Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True); n=collections.Counter()
    for t in textures(): Image.fromarray(t['px']).save(O/f"{t['name'].replace(' ','_')}_{n[t['name']]}.png"); n[t['name']]+=1
    print(sum(n.values()),dict(n))
