"""Original (CC0) 16x16 seamless minerals and ores, each drawn from what makes it recognisable.
quartz, amethyst: six-sided crystal points or flat facets, a lit face next to a shaded one, dark gaps and bright tips
malachite:        nested green rings around several eyes, bands that meet in cusps and run on through the edges
ores:             a calm host rock (stone, sandstone, granite, slate, basalt) carrying lumps, veins or seams of iron, copper, gold or coal; every layout is placed by hand
usage: blocks_ores.py OUTDIR   saves every texture as a PNG.   textures() yields them; the hand-drawn ones come from data/blocks_src/ores_*.pxg"""
import collections,math,pathlib,sys,zlib
import numpy as np
from PIL import Image
HERE=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(HERE),str(HERE.parent)]
from blocks_stone import granite as granite_rock,finish,stretch,far,line,OFF,YX,N
from aide.grid import load_pxg,to_image
SRC=HERE/'data/blocks_src'
def rng(s): return np.random.default_rng(zlib.crc32(s.encode()))
def h(s): return np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],float)
def rank(z): return z.argsort(axis=None).argsort().reshape(N,N)/(N*N-1)
def patches(r,*cells):
    """wrap-around smooth noise 0..1 from (rows,cols) grids; fewer cols than rows gives patches that lie flat"""
    z=np.zeros((N,N))
    for k,(cy,cx) in enumerate(cells):
        g=r.random((cy,cx)); y,x=np.arange(N)*cy/N,np.arange(N)*cx/N; i,j=y.astype(int),x.astype(int); f,e=[(q*q*(3-2*q)) for q in(y-i,x-j)]; f=f[:,None]
        z+=((g[i][:,j]*(1-e)+g[i][:,(j+1)%cx]*e)*(1-f)+(g[(i+1)%cy][:,j]*(1-e)+g[(i+1)%cy][:,(j+1)%cx]*e)*f)*.6**k
    return rank(z)
def near4(a): return np.stack([np.roll(a,s,ax) for ax in(0,1) for s in(1,-1)])  # above, below, left, right
def calm(t):
    """a tone that no neighbour shares is a stray speck: give it a neighbour's tone"""
    q=near4(t); bad=(q!=t).all(0); t=t.copy(); t[bad]=np.sort(q,0)[1][bad]; return t
def steps(z,cuts): return sum((z>c).astype(int) for c in cuts)
def wave(r,amp,k=2): x=np.arange(N)*2*math.pi/N; a=r.random(3)*2*math.pi; return amp*(np.sin(x+a[0])+.6*np.sin(k*x+a[1])+.3*np.sin(3*x+a[2]))

# ---------------------------------------------------------------- host rocks: calm versions, each with its own structure. Return tone maps 0 dark .. 3 light
def stone(r): return calm(steps(patches(r,(8,4),(16,8)),(.16,.5,.86)))
def sandstone(r):
    """flat beds of sand with wavy edges, thin darker partings that come and go"""
    y=(np.arange(N)[:,None]+np.round(wave(r,.7)).astype(int))%N; b=[]; 
    while sum(b)<N: b.append(int(r.integers(2,5)))
    b[-1]-=sum(b)-N; t=[int(r.integers(1,3))]
    for _ in b[1:]: t.append(int(r.choice([q for q in(1,2,3) if q!=t[-1]])))
    row=np.repeat(t,b); edge=np.cumsum(b)-1; T=row[y]; z=patches(r,(16,4)); T=T-((z<.16)&(T>1))+((z>.86)&(T<3)); T[np.isin(y,edge)&(patches(r,(8,4))>.45)]=0; return calm(T)
def slate(r): y=(np.arange(N)[:,None]+np.round(wave(r,.9)).astype(int))%N; z=patches(r,(16,3),(16,6)); return calm(steps(z[y,np.arange(N)],(.17,.55,.88)))
def basalt(r):
    """dense dark rock in upright columns, with a few gas bubbles"""
    T=calm(steps(patches(r,(4,8),(8,16)),(.2,.62,.93))); P=[]
    for _ in range(60):
        y,x=r.integers(N,size=2)
        if len(P)<5 and all(max(abs((y-p+8)%N-8),abs((x-q+8)%N-8))>4 for p,q in P): P.append((y,x)); T[y,x]=0; T[y,(x+1)%N]=0 if r.random()<.5 else T[y,(x+1)%N]; T[(y+1)%N,x]=3
    return T
HOST={'stone':h('6D6E72 7B7C80 87888B 949598'),'stone_dark':h('55575C 616368 6D6F74 7A7C80'),'stone_light':h('83858A 919398 9EA0A4 ACAEB1'),'stone_warm':h('6B6660 79746D 87827A 958F87'),'sandstone_red':h('8E5C42 A87052 B77F5F C6926F'),'stone_blue':h('626A74 707883 7D8691 8B949E'),
 'sandstone':h('B79A68 CDB07C D9BF8D E5CFA2'),'slate':h('3D424B 494F59 555C67 646C78'),'slate_light':h('69717C 777F8A 868E99 969EA8'),'basalt':h('2F3035 3B3C42 46474E 54565D'),'basalt_light':h('4E5056 5C5E64 696B72 797B82')}
GRAN={'pink':'946F63 A17B6E AC887A|C9ABA0 D3B9AE|8F8986 9A9490|4B3E3C 5D4E4A','gray':'87898E 919398 9C9EA3|BDBEC1 C9CACC|74777D 7E8187|43454B 55575D','light':'A8A6A6 B2B0AF BCBAB8|CECCCA D6D4D2|98979B A2A1A5|6B6B70 7A7A7F','red':'8C5F54 986A5E A47668|C2A093 CDAEA2|8A8482 948E8B|43383A 554648'}
def host(kind,r):
    """tone map and its ramp; granite comes back ready painted"""
    k=kind.split('_')[0]
    if k=='granite': F,P,Q,B=[[tuple(c) for c in h(t)] for t in GRAN[kind.split('_')[1]].split('|')]; return None,granite_rock(r,[(1,F,0),(.13,P,1),(.12,Q,1),(.045,B,1)],big=30,n=80)
    T={'stone':stone,'slate':slate,'basalt':basalt,'sandstone':sandstone}[k](r); return T,HOST[kind]

# ---------------------------------------------------------------- deposits. A layout is a list of L (lump) and V (vein), placed by hand in tile coordinates, y down
def L(y,x,ry,rx,ang=0,kind='round'): return ('L',y,x,ry,rx,ang,kind)
def V(w,*pts): return ('V',w,pts)
def lay(r,plan):
    """which deposit body covers which pixel (0 = host rock); everything wraps around the tile"""
    M=np.zeros((N,N),int)
    for k,p in enumerate(plan,1):
        if p[0]=='L':
            _,y,x,ry,rx,ang,kind=p; a=math.radians(ang); d=YX[...,None,:]-(np.array([y,x])+OFF); u=(d[...,1]*math.cos(a)-d[...,0]*math.sin(a))/rx; v=(d[...,1]*math.sin(a)+d[...,0]*math.cos(a))/ry
            if kind=='round': th=np.arctan2(v,u); q=r.random(2)*6.28; m=np.hypot(u,v)<1+.1*np.sin(2*th+q[0])+.12*np.sin(3*th+q[1])
            else: n=int(r.integers(5,7)); th=r.random()*6.28+np.arange(n)*6.283/n+(r.random(n)-.5)*.5; off=.82+.25*r.random(n); m=np.ones(u.shape,bool)
            if kind!='round':
                for t,o in zip(th,off): m&=u*math.cos(t)+v*math.sin(t)<=o
            M[m.any(-1)]=k
        else:
            _,w,pts=p; w=[w]*len(pts) if np.isscalar(w) else w
            for (y,x) in line(pts): M[y%N,x%N]=k
            for (a,b),(wa,wb) in zip(zip(pts,pts[1:]),zip(w,w[1:])):
                a,b=np.array(a,float),np.array(b,float); d=YX[...,None,:]-(a+OFF); e=b-a; t=np.clip((d@e)/(e@e),0,1); m=np.hypot(*np.moveaxis(d-t[...,None]*e,-1,0))<(wa+(wb-wa)*t)/2; M[m.any(-1)]=k
    return M
def shade(r,M,flat=(),glint=.85,sheen=0):
    """light from the upper left: 0 shadow, 1 dark, 2 body, 3 lit, 4 glint. Thin veins have two edges, there the light comes and goes along the vein.
    flat: bodies with one big flat facet turned to the light; sheen: share of the inside of a body that shines in soft streaks"""
    up,dn,lf,rt=near4(M)!=M; s=.5*up+.5*lf-.5*dn-.5*rt; z=patches(r,(4,4),(8,8)); w=patches(r,(12,4),(16,8)); edge=up|dn|lf|rt
    t=np.where(s>0,3,np.where(s<0,1,2)); t=np.where((s==0)&edge,np.where(z>.6,3,np.where(z<.28,1,2)),t); t=np.where(~edge&(w>1-sheen),3,t)
    for k in range(1,M.max()+1):
        c=np.argwhere(M==k); m=len(c)
        if m<3: continue
        o=(c-c[0]+N//2)%N; q=(o-o.mean(0)).sum(1); C=tuple(c.T)
        if k in flat and m>8: j=(q<-.2)&(t[C]>1); t[tuple(c[j].T)]=3
        g=c[np.lexsort((r.random(m),q,-s[C]))]
        for i in range(1+(m>16)+(m>34)):
            if r.random()<glint: t[tuple(g[i*3 if i*3<m else 0])]=4
        if m>9: t[tuple(c[q.argmax()])]=0
    return np.where(M>0,t,-1)
ORE={'iron':h('43261F 6C3627 934E31 B37E5E D9B496'),'copper':h('83381C B4552A DE7A3E F6A468 FFD9AC'),'gold':h('8F5D10 C48D1C EDBD30 FFE05E FFF9C4'),'coal':h('0F1014 191B20 24262D 3A3F4A 667081'),
 'steel':h('3A3E46 525862 6E7580 8B939E B2BAC3'),'patina':h('1F5A4A 2F7F68 4AA588 74C7A8 A8E3CB'),'quartz':h('A9A5A6 C6C2C0 DDDAD6 EFEDEA FFFFFF')}
def low(M,z,plan):
    """rank 0..1 of every pixel inside its own body, highest on the underside where damp turned the metal green; along a vein it comes and goes"""
    o=np.zeros((N,N))
    for k,p in enumerate(plan,1):
        c=np.argwhere(M==k)
        if len(c): q=(c-c[0]+N//2)%N; v=(q[:,0]+.4*q[:,1])/3+1.2*z[tuple(c.T)] if p[0]=='L' else z[tuple(c.T)]+.25*(near4(M)[1]!=M)[tuple(c.T)]; o[tuple(c.T)]=v.argsort().argsort()/max(1,len(c)-1)
    return o
def few(a,most):
    """keep the palette small: merge the two closest colours, the commoner one wins"""
    a=a.round(); C,n=np.unique(a.reshape(-1,3),axis=0,return_counts=True); C=list(map(tuple,C)); n=dict(zip(C,n))
    while len(C)>most:
        d,u,v=min((sum((i-j)**2 for i,j in zip(u,v))*min(n[u],n[v])**.5,u,v) for i,u in enumerate(C) for v in C[i+1:]); keep,gone=(u,v) if n[u]>=n[v] else (v,u); a[(a==gone).all(-1)]=keep; n[keep]+=n[gone]; C.remove(gone)
    return a
def stain(kind,c): k=kind if kind in HOST else 'stone_light'; return HOST[k][1]*.55+c*.45
def ore(metal,kind,plan,seed,green=.36,margin=0,steel=.15,rust=.3,quartz=None,sheen=0):
    """a deposit set into a host rock. green: share of the copper gone green (margin: along the edges only); steel: share of the iron still steel gray; rust: share of stained rock around iron;
    quartz: a second layout, the white quartz that carries the metal; sheen: see shade()"""
    r=rng(f'{metal}/{kind}/{seed}'); T,R=host(kind,r); M=lay(r,plan); t=shade(r,M,[k for k,p in enumerate(plan,1) if p[-1]=='a'],sheen=sheen); on=M>0; z=patches(r,(5,5),(8,8)); Q=lay(r,quartz) if quartz else 0*M; body=on|(Q>0)
    up,dn,lf,rt=near4(body); under=~body&(up|lf); a=R.copy() if T is None else R[np.maximum(T-under,0)]
    if T is None: a[under]=a[under]*.84
    by=~body&(up|dn|lf|rt)
    if quartz: q=shade(r,(Q>0).astype(int),glint=1,sheen=.35); a[Q>0]=ORE['quartz'][q[Q>0]]; e=(Q>0)&~on&near4(on)[[0,2]].any(0); a[e]=ORE['quartz'][np.maximum(q[e]-1,0)]
    if metal=='copper': g=on&(t<4)&(low(M,z,plan)>1-green); g=on&(~near4(on).all(0)|~near4(on)[:2].all(0)|~near4(np.roll(on,1,0))[:1].all(0))&(z<.8) if margin else g; st=by&(z<green*.5); a[st]=stain(kind,ORE['patina'][1])
    if metal=='iron': g=on&(z>np.quantile(z[on],1-steel)); st=by&(z<rust); a[st]=stain(kind,ORE['iron'][2])
    a[on]=ORE[metal][t[on]]
    if metal=='copper': a[g]=ORE['patina'][t[g]]
    if metal=='iron': a[g]=ORE['steel'][np.maximum(t[g],1)]
    return few(a,14)
A='a'
# metal, name, host, layout, options, visible feature
PLANS=[
 ('iron','iron ore','stone',[L(2.4,11,1.9,1.9),L(4,14,1.8,1.9),L(5.4,11.6,1.6,1.8),L(8.6,3.4,2,2),L(10.8,1,1.6,1.7),L(11.3,4.4,1.9,1.9),L(12.2,7.4,1.3,1.4),L(14.2,11.4,1.6,1.7),L(13,13.6,1.4,1.5)],{},'rounded rusty red lumps bunched like grapes'),
 ('iron','iron ore','stone_warm',[V([2,3.2,2,3.4,2],(0,3),(4,5),(8,3),(12,6),(16,3)),V([2.2,1.6,2.6,1.8],(4,5),(7,10),(6,13),(8,19)),V(1.3,(7,10),(11,12),(13,11))],{},'rusty red veins that fork'),
 ('iron','iron ore','stone_dark',[L(4,4,2.7,3.3,-20,A),L(8.6,11.8,2.9,2.8,15,A),L(14,5.6,1.9,2.7,30,A),L(15,13.4,1.3,1.6,0,A)],dict(steel=.4),'angular chunks, rusty brown and steel gray'),
 ('iron','iron ore','stone',[V([3.2,3.6,2.8,3.8,3.2],(4,0),(3.4,4),(5,8),(5.6,12),(4,16)),V([1.6,2.6,3,1.6,1.6],(12,0),(12.6,4),(11.4,8),(11,12),(12,16))],dict(steel=.28,sheen=.3),'wavy rust red bands with steel gray streaks'),
 ('iron','iron ore in stone','stone',[L(3.5,4,1.6,4,-32),L(9,11.5,2,4.1,-28),L(13.6,3,1.3,2.8,-35),L(2,13,1.1,2.2,-30)],{},'slanted rusty lenses'),
 ('iron','iron ore in stone','stone_light',[L(3.6,12,2.6,2.7),L(10,4.6,3,2.5,30),L(14.4,11.4,1.8,2.3),L(3,4.6,1.4,1.6)],dict(rust=.6),'round rusty lumps with stained rock around them'),
 ('iron','iron ore in stone','stone_dark',[L(3.6,5,2.4,4.4,-15),L(6.4,10.4,2,2.8,25),V([1.6,1.2,1.6],(6.4,10.4),(10,11),(13,13)),L(13.4,13,1.8,2.8,-10),L(12,4,1.4,2.1,20)],dict(steel=.15),'broad rusty patches joined by a thin vein'),
 ('iron','iron ore in sandstone','sandstone',[L(4,5,1.5,3.6),L(4.6,12.6,1.2,2.2),L(11,11,1.9,3.7),L(12,2.6,1.2,2.2)],dict(rust=.7),'flat rusty lenses lying in the sand beds'),
 ('iron','iron ore in granite','granite_light',[L(4.4,10,2.9,3.6,10,A),L(11.6,3.6,2.8,3.4,-20,A),L(13.4,12.4,1.9,2.3,0,A)],dict(rust=0,steel=.12),'rusty angular chunks between the grains'),
 ('iron','iron ore in slate','slate',[V([1,2.4,2.2,1],(3,-1),(3,3),(4,7),(4,10)),V([1,2.2,1.8,1],(9,5),(8,9),(9,13),(9,16)),V([1,2,2.2,1],(14,-5),(13,-1),(14,3),(14,6))],{},'rusty streaks along the layers'),
 ('iron','iron ore in basalt','basalt',[V([2,2.6,1.6,2.4,2],(0,12),(4,10),(8,6),(12,4),(16,-4)),V(1.3,(8,6),(10,10),(9,13)),L(12,12,1.7,1.9)],dict(rust=.2),'a rusty vein with side branches'),

 ('copper','copper ore','stone',[L(4,4.4,2.6,2.9),L(10,11.6,2.9,2.6),L(13.6,3.6,1.7,2),L(3,12.4,1.4,1.7)],dict(green=.35),'round orange metal nuggets with green tarnish'),
 ('copper','copper ore','stone_dark',[V([2.4,3.2,2,3.2,2.4],(16,0),(11,4),(8,9),(4,12),(0,16)),V(1.2,(11,4),(8,2),(5,3)),V(1.2,(8,9),(11,12),(12,15))],dict(green=.35),'a thick slanted copper vein with green edges'),
 ('copper','copper ore','stone_warm',[V([4.4,6,4,6,4.4],(8,0),(9.6,4),(6.8,8),(8.4,12),(8,16)),L(1.4,5,1.6,2.2),L(1,13.4,1.3,1.8)],dict(margin=1,sheen=.35),'a broad orange copper band with green edges above and below'),
 ('copper','copper ore','stone_light',[L(3,3.4,1.9,2.9,35,A),L(6.6,10.6,2,3.2,-30,A),L(12,5.6,2,3.1,-15,A),L(13.4,13,1.8,2.4,40,A)],dict(green=.38),'chunky orange flakes with green patches'),
 ('copper','copper ore in stone','stone_blue',[L(3,4.6,1.6,3.6,8),L(7.4,11.6,1.6,3.6,8),L(11.6,3.4,1.5,3,8),L(14.6,10.6,1.3,2.6,8)],dict(green=.4),'flat copper lenses with green ends'),
 ('copper','copper ore in stone','stone',[V([1,3,2.6,1],(1,1),(4,5),(8,8),(10,12)),V([1,2.6,3,1],(8,-2),(11,2),(15,6),(18,9)),L(4,13,1.4,1.9,-40)],dict(green=.4),'short slanted copper veins, partly green'),
 ('copper','copper ore in stone','stone_dark',[L(3.4,10.4,1.9,1.9),L(5.4,13.4,1.9,2),L(10,2.8,2.2,2.2),L(12.6,5.8,1.9,2),L(13.6,12,1.6,1.9)],dict(green=.5),'small paired lumps, half orange and half green'),
 ('copper','copper ore in sandstone','sandstone',[V([1,2.4,2.6,1.4,1],(4,1),(4,4),(5,8),(4,11),(4,13)),V([1,2.4,2.4,1],(11,7),(12,10),(11,14),(11,18)),L(14.6,3.6,1,1.7)],dict(green=.55),'green and orange streaks along the sand beds'),
 ('copper','copper ore in granite','granite_gray',[L(4,4.6,2.8,3.4,25,A),L(11.6,11.4,3,3.4,-15,A),L(12.6,2.6,1.6,2,0,A)],dict(green=.35),'orange metal chunks with green undersides between the grains'),
 ('copper','copper ore in slate','slate',[V([1.8,2.4,1.6,2.2,1.8],(12,0),(9,4),(8,8),(4,12),(-4,16)),V(1.1,(9,4),(11,8),(12,11)),V(1.1,(4,12),(2,8),(2,5))],dict(green=.35),'a copper vein cutting across the layers'),
 ('copper','copper ore in basalt','basalt',[L(2.6,3,1.7,1.7),L(3.4,9.6,1.2,1.3),L(6.4,13.4,1.9,1.8),L(8.4,6.2,1.6,1.7),L(11.6,1.6,1.3,1.4),L(12.4,10.4,1.9,2),L(14.6,5.4,1.2,1.3)],dict(green=.3),'gas bubbles filled with orange copper and green tarnish'),

 ('gold','gold ore','stone_dark',[V([1.2,1.2,2,1.2,1.2],(16,1),(12,3),(8.6,7),(5,10),(0,17)),L(8.8,6.6,2,2.2,20),L(3,12.8,1.4,1.6),L(10.8,12.6,1.3,1.6,0),L(13.2,11.4,1.7,2.1,-20),L(3,4,1.3,1.6,20,A)],{},'thin gold threads swelling into small nuggets'),
 ('gold','gold ore','stone',[L(2.4,3.4,1.4,2.3,25,A),L(3.6,7.6,1.4,1.7,-20,A),L(6.4,5,1.4,2.1,10,A),L(9,13,1.6,2.3,-25,A),L(12.6,13.6,1.3,1.9,20,A),L(11,9.6,1.3,1.6,0,A),L(13.6,4,1.4,2,-15,A)],{},'groups of bright gold flakes'),
 ('gold','gold ore','stone_blue',[V([1.6,2.4,1.3,2.4,1.3,2.2,1.6],(1,0),(5,2),(5,6),(10,7),(9,11),(14,13),(17,16)),V(1.1,(5,6),(2,8),(1,11)),V(1.1,(10,7),(13,4))],{},'a crooked gold vein running down the rock'),
 ('gold','gold ore','stone_warm',[L(4.4,11,2.9,3.2,-20),L(11.4,4.4,3,2.8,20),L(13.6,12.6,1.6,2),L(3.4,3.4,1.4,1.6)],{},'fat rounded gold nuggets'),
 ('gold','gold ore','stone',[V(1.2,(1,0),(4,4),(6,8),(11,12),(17,16)),L(6,7.4,1.3,1.8,-40,A),L(12,12.6,1.4,1.9,-40,A)],dict(quartz=[V([4,5.4,3.6,5.6,4],(1,0),(4,4),(7,8),(11,12),(17,16)),V([2.6,1.6,1],(4,4),(9,3),(12,1))]),'a slanted white quartz vein carrying gold'),
 ('gold','gold ore','stone_dark',[L(3.6,3,1.3,1.8,0,A),L(4.4,8.6,1.2,1.6,0,A),L(5.4,13.4,1.4,1.7,20,A),L(12.6,10.4,1.4,1.9,20,A),L(12.6,4.4,1.1,1.5,0,A)],dict(quartz=[V([4,4.8,3.4,5,4],(4,0),(3.6,4),(5,8),(5.4,13),(4,16)),V([1.6,4,3.4,1],(14,1),(12.6,5),(12.6,10),(10,14))]),'white quartz veins dotted with gold'),
 ('gold','gold ore in stone','stone',[L(13,2.6,1.4,2.4,42),L(10,6.4,1.5,2.4,42),L(6.4,10,1.6,2.6,42),L(2.6,13.6,1.4,2.2,42),L(3,4,1,1.8,42),L(13.4,11.4,1.1,2,42)],{},'a slanted chain of gold lenses'),
 ('gold','gold ore in stone','stone_dark',[V([1.8,3,1.6,2.8,1.8],(0,9),(4,7),(8,9),(12,6),(16,9)),V([1.6,1,1],(4,7),(6,3),(5,0)),V([1.6,1],(12,6),(10,12)),L(2.4,14,1.3,1.6,0,A),L(13.4,12.4,1.4,1.7,0,A)],{},'a steep gold vein with side threads and loose nuggets'),
 ('gold','gold ore in stone','stone_light',[L(4,5,2.4,2.8,0,A),L(5,11.6,1.5,1.9,30,A),L(11,12.4,2.4,2.6,40,A),L(12.4,5.4,1.7,2.2,-20,A)],{},'chunky angular gold nuggets'),
 ('gold','gold ore in sandstone','sandstone_red',[L(4,3,1.4,2),L(4.4,7.6,1.2,1.5),L(3.6,12.4,1.5,2.2),L(11.4,5.6,1.6,2.3),L(12,10.6,1.2,1.5),L(11.4,14.6,1.4,1.8)],{},'rows of gold nuggets in brown sand beds'),
 ('gold','gold ore in granite','granite_gray',[V([1,3,2.2,3,1],(13,-1),(10,3),(7,7),(4,11),(3,15)),L(12.8,11,1.9,2.4,20,A),L(1.6,4.6,1.2,1.7,0,A)],{},'a short gold vein and nuggets between the grains'),
 ('gold','gold ore in slate','slate',[V([1,2,1.6,1],(3,2),(3,5),(4,9),(4,12)),V([1,1.8,2,1],(8,9),(8,12),(9,16),(9,19)),V([1,2,1.8,1],(13,0),(14,3),(13,7),(13,10))],{},'gold streaks along the dark layers'),
 ('gold','gold ore in basalt','basalt',[L(3,10.6,2.2,2.6,20,A),L(5.8,13.4,1.5,1.8,0,A),L(9.4,4,2.3,2.5,-20,A),L(12.4,6.6,1.4,1.7,0,A),L(13.6,13,1.6,2,10,A),L(3.4,2.4,1.3,1.6,30,A)],{},'clusters of gold nuggets in dark rock'),

 ('coal','coal ore','stone_light',[L(4.4,4.4,2.8,3.2,-15,A),L(10,11.4,3,3.1,20,A),L(13.4,3.6,1.9,2.4,0,A),L(2.6,12.4,1.5,2,0,A)],dict(sheen=.3),'black angular lumps with a blue gray shine'),
 ('coal','coal ore','stone',[V([3.4,4.6,3.2,4.4,3.4],(0,2),(4,5),(8,10),(12,13),(16,18)),V(1.3,(4,5),(5,1),(8,-2))],dict(sheen=.4),'a wide slanted black seam'),
 ('coal','coal ore','stone_warm',[L(4,5.4,2,4.6,4),L(9.4,12.6,1.9,4.2,-4),L(14,4.4,1.5,3.4,3)],dict(sheen=.35),'flat black pods with a soft shine'),
 ('coal','coal ore','stone_light',[L(2.4,9.6,1.7,1.9,0,A),L(3.4,13,1.9,1.8,0,A),L(6,10.6,1.8,2.2,0,A),L(10,2.6,2,1.9,0,A),L(10.4,6.2,1.7,1.8,0,A),L(13.6,3.6,1.6,2.4,0,A),L(13.8,7.6,1.3,1.5,0,A),L(12.4,13.6,1.4,1.6,0,A)],dict(sheen=.2),'blocky black pieces packed together'),
 ('coal','coal ore in stone','stone',[V([3,4,2.6,3.6,2.6],(0,0),(1.6,4),(4.4,8),(5.6,12),(8,16)),V([2.6,3,1.8,2.6,3],(8,0),(10,4),(11.6,8),(14.4,12),(16,16))],dict(sheen=.4),'black seams sloping gently down through the rock'),
 ('coal','coal ore in stone','stone_blue',[L(4.8,5.6,3.4,4.6,20),L(12.6,13,2.6,3.6,-15),L(13.4,5,1.2,1.7)],dict(sheen=.35),'two big black pockets with a blue gray shine'),
 ('coal','coal ore in stone','stone_light',[V([2.2,3.2,2,3,2.2],(16,3),(12,5),(8,9),(4,10),(0,3)),V([2,1.4,2],(8,9),(9,13),(12,16))],dict(sheen=.3),'broad black veins that fork'),
 ('coal','coal ore in sandstone','sandstone',[V([3,3.6,2.8,3.4,3],(5,0),(5,4),(6,8),(5,12),(5,16)),V([1,1.8,1.6,1],(12,3),(12,6),(13,10),(12,13))],dict(sheen=.4),'a black coal seam between pale sand beds'),
 ('coal','coal ore in granite','granite_pink',[L(3,4.8,1.9,4,-18,A),L(7.4,12,2.3,4,-18,A),L(12.8,4.6,2,3.6,-18,A),L(14.6,12.6,1.2,1.8,0,A)],dict(sheen=.3),'flat black pods between pink grains'),
 ('coal','coal ore in slate','slate_light',[V([1,3.4,3.2,1],(3,2),(3,6),(4,11),(4,16)),V([1,3,3.4,1],(9,-5),(9,-1),(8,4),(8,9)),V([1,2.8,2.6,1],(13,6),(14,10),(13,14),(13,19))],dict(sheen=.35),'black seams along the gray layers'),
 ('coal','coal ore in basalt','basalt_light',[L(4,4,2.6,3.4,30),L(10.4,11.6,2.8,3.4,30),L(14,3.6,1.4,2.2,30),L(3,12.4,1.3,2,30)],dict(sheen=.4),'black lumps with a blue gray shine in dark rock'),
]
# ---------------------------------------------------------------- crystals. Tones run 0 deepest gap .. 6 bright tip
GEM={'violet':h('27134F 45237F 6C38B0 9559D8 BE8AEE E5BCF6 FFEBFB'),'orchid':h('381452 5E2480 8C3CAA B660CD DA92E5 F2C0F0 FFEAFA'),'deep':h('1B1040 341C66 522F92 7649BD A276E2 D0A8F2 F9E0FA'),'lilac':h('4A3480 6B50A8 9072CC B297E4 D0BAF3 EAD9FA FFF4FD'),
 'white':h('A19EA8 BDBAC1 D3D0D4 E4E2E3 F0EEEC FAF9F7 FFFFFF'),'milk':h('AEA398 C8BEB4 DBD3C9 E8E2D9 F3EFE8 FBF8F3 FFFFFF'),'ice':h('98A4B0 B5C0CA CCD5DC E0E6EA EEF2F4 F9FBFC FFFFFF'),'rose':h('A8687C C88A9A DDA6B2 EBBFC8 F5D5DA FCE8EA FFF8F8'),'smoky':h('2C2625 48403D 685C57 8B7D75 AE9F96 D0C5BC F5F0EB')}
def points(C,q=6,fade=2,gap=0):
    """C: (y,x,ang,length,width[,tone]) foot of each six-sided crystal and the way its tip points (90 up). Crystals standing lower are in front.
    Every crystal: lit facet, middle facet, shaded facet, dark edge, bright tip; it sinks into the dark towards its foot."""
    t=np.full((N,N),gap); P=[(y+a*N,x+b*N,*c) for (y,x,*c) in C for a in(-1,0,1,2) for b in(-1,0,1)]
    for y,x,ang,L,W,*o in sorted(P):
        o=o[0] if o else 0; a=math.radians(ang); ax=np.array([-math.sin(a),math.cos(a)]); nr=np.array([ax[1],-ax[0]]); nr=nr if nr@[-.6,-.8]>=0 else -nr
        d=YX-(y,x); u=d@ax; w=d@nr/(W/2); tip=W*.9; ins=(np.abs(w)<=1)&(u>=0)&(u<=L-np.abs(w-.1)*tip); k=np.clip((L-tip-u)/max(1,L-tip),0,1); head=u>L-tip-.3
        body=np.where(w>1-3.5/W,q-2,np.where(w>-.15,q-3,np.where(w>-1+2.2/W,q-4,q-5)))-(k*fade+.25).astype(int)
        body=np.where(head,np.where(w>=-.05,q-1,np.where(w>-.6,q-3,q-4)),body); body=np.where(head&(u>L-1.6),q,body); t[ins]=np.clip(body+o,0,q)[ins]
    return t
def cells(r,n,M,rough):
    S=r.random((1,2))*N
    while len(S)<n: c=r.random((40,2))*N; S=np.vstack([S,c[far(c,S,M).min(1).argmax()]])
    S+=(r.random(S.shape)-.5)*rough; d=YX[...,None,None,:]-S[:,None,:]-OFF; D=np.sqrt(((d@M.T)**2).sum(-1)).reshape(N,N,-1); k=D.argmin(-1); return k//9,np.take_along_axis(d.reshape(N,N,-1,2),k[...,None,None],2)[:,:,0]
def druse(r,n,tone=3,amp=2.4,sides=(4,6),M=np.eye(2),edge=1,rough=.9,q=6):
    """crystal tips seen from above: every cell is one crystal, flat facets fan out from its tip, one side lit and one in shadow"""
    own,d=cells(r,n,M,rough); t=np.zeros((N,N),int); base=r.integers(-1,1,n)*.5
    for i in range(n):
        m=int(r.integers(sides[0],sides[1]+1)); a=r.random()*6.283; w=(np.arange(m)+.5+(r.random(m)-.5)*.3)*6.283/m+a; f=np.round(tone+base[i]+amp*np.cos(w+2.2)).astype(int); s=((np.arctan2(d[...,0],d[...,1])-a)%6.283/(6.283/m)).astype(int)%m; t=np.where(own==i,f[s],t)
    up,dn,lf,rt=near4(own)!=own; t=np.clip(t-edge*(dn|rt),0,q-1)
    for i in range(n):
        c=np.argwhere(own==i)
        if len(c)>6: t[tuple(c[(d[own==i]**2).sum(1).argmin()])]=q
    return t
def broken(r,n,tones,M=np.eye(2),rough=.6,shine=.5):
    """massive crystal broken into a few big flat faces: one tone per face, a bright line along some upper edges, shade along the lower ones"""
    own,d=cells(r,n,M,rough); T=collections.defaultdict(set); up,dn,lf,rt=near4(own); tone=np.full(n,-9)
    for a,b in [*zip(own.ravel(),dn.ravel()),*zip(own.ravel(),rt.ravel())]: T[a].add(b); T[b].add(a)
    for i in r.permutation(n): tone[i]=max(tones,key=lambda v:(min([3]+[abs(v-tone[j]) for j in T[i] if j!=i]),r.random()))
    t=tone[own]; lit=(up!=own)|(lf!=own); low=(dn!=own)|(rt!=own); go=r.random(n)<shine; t=t+(lit&~low)*np.where(go[own],2,1)-(low&~lit); return np.clip(t,0,6)
# ---------------------------------------------------------------- malachite: rings around several eyes, tones 0 darkest .. 5 palest
MALA={'deep':h('07301F 0D4F36 177552 2F9F72 6CCB9C B4EBCB'),'sea':h('09372F 0F5747 1A7E66 36A884 7AD2AE C0EED8'),'vivid':h('083A24 0E5F39 178A50 34B273 7DDAA4 C2F2D5')}
SEQ={'line':[5,4,3,1,0,3,4,4,2,0,1,3,5,3],'broad':[4,3,3,1,0,2,4,4,2,1,0,3,5,2],'dark':[4,1,0,2,2,3,1,0,2,4,3,0,2],'pale':[0,2,4,5,5,3,1,3,4,5,4,2,0,2],'fine':[3,0,4,2,1,5,3,0,2,4,1,3,0,4]}
def eyes(r,C,seq,warp=1.1,k=.95):
    """C: (y,x,ang,stretch,head start). Bands follow the distance to the nearest eye, so they nest around it, meet in cusps halfway and run on through the edges"""
    z=[patches(r,(3,2)),patches(r,(2,3))]; Y,X=[YX[...,i]+(z[i]-.5)*2*warp for i in(0,1)]; f=np.full((N,N),1e9)
    for y,x,ang,s,ph in C:
        a=math.radians(ang)
        for oy,ox in OFF: dy,dx=Y-y-oy,X-x-ox; f=np.minimum(f,np.hypot((dx*math.cos(a)-dy*math.sin(a))/s,(dx*math.sin(a)+dy*math.cos(a))*s)+ph)
    return calm(np.array(SEQ[seq])[np.floor(f*k).astype(int)])
def scallops(r,C,seq,k=.95):
    """C: (y,x,radius,flatness): rounded crusts that grew over each other, the lower one in front, each with its own nested rings"""
    t=np.zeros((N,N),int); P=[(y+a*N,x+b*N,R,s) for y,x,R,s in C for a in(-1,0,1,2) for b in(-1,0,1)]
    for y,x,R,s in sorted(P): d=np.hypot((YX[...,0]-y)*s,YX[...,1]-x)+.25*np.sin(np.arctan2(YX[...,0]-y,YX[...,1]-x)*3+x); m=d<R; t[m]=np.array(SEQ[seq])[np.floor((R-d[m])*k).astype(int)]
    return calm(t)

# ---------------------------------------------------------------- recipes
SLANT={  # which way the faces are drawn out
 'even':np.eye(2),'up':stretch(45,1.7),'down':stretch(-60,1.6),'blades':stretch(60,2.2),'wide':stretch(40,1.5),'flat':stretch(-30,2)}
POINTS={  # (y,x) foot, angle of the tip, length, width
 'lean':[(18,2,63.4,14,7),(16,10,63.4,13,6),(8,15,63.4,13,7),(8,6,63.4,12,6),(13,14,63.4,9,4)],
 'big':[(17,4,82,14,8),(16,11,98,12,6),(9,14,88,11,7),(8,8,92,10,6),(6,1,80,9,5)],
 'low':[(14,0,26.6,15,7),(8,3,26.6,15,6),(20,7,26.6,14,6),(4,9,26.6,13,6),(17,14,26.6,12,5)],
 'steep':[(18,3,104,16,7),(16,10,90,11,6),(20,15,104,14,6),(10,7,90,11,5),(9,12,76,10,5),(11,0,90,9,5)],
 'giant':[(19,6,63.4,18,9),(12,14,76,14,7),(10,3,104,11,6),(9,9,90,10,5)],
 'left':[(18,15,116.6,15,7),(15,8,116.6,12,6),(9,2,116.6,13,6),(7,12,116.6,12,7),(12,5,116.6,8,4),(20,3,104,9,4)],
 'lean2':[(18,4,76,15,7),(16,11,76,12,6),(8,1,76,12,6),(10,15,76,12,5),(7,8,76,10,6)],
 'lean3':[(17,5,63.4,15,8),(14,13,63.4,11,5),(8,2,63.4,12,6),(9,10,63.4,12,6),(19,0,76,10,4)],
 'left2':[(18,6,104,15,7),(16,13,104,13,6),(9,10,104,12,6),(8,2,104,12,7),(12,0,116.6,9,4)],
 'duo':[(18,11,82,15,8),(16,4,96,11,6),(10,1,88,12,7),(9,8,100,10,5),(6,14,90,9,5)],
 'trio':[(18,9,98,16,8),(16,2,84,12,6),(9,14,80,10,6),(8,4,96,9,5),(17,15,90,9,4)],
 'giant2':[(20,10,116.6,18,9),(11,3,104,13,7),(10,13,76,11,6),(8,8,90,9,5)],
 'giant3':[(20,8,90,19,8),(13,2,96,13,7),(14,14,82,13,7),(8,6,100,10,5),(7,11,84,9,5)],
 'crowd':[(17,2,90,12,7),(18,8,90,10,5),(16,13,76,13,6),(9,5,104,11,6),(8,11,90,9,5),(10,16,90,10,5)]}
EYES={'two':[(4,4,20,1.25,0),(12,11,-30,1.2,.6)],'three':[(3,3,0,1.1,0),(8,12,40,1.3,.4),(14,5,-20,1.15,1)],'flow':[(4,5,35,1.6,0),(11,13,35,1.5,.8)],'big':[(7,7,-25,1.3,0),(15,15,20,1.2,2)],'row':[(5,3,0,1.3,0),(6,11,10,1.2,.5),(13,7,0,1.6,1.2)],'tall':[(5,4,80,1.4,0),(12,12,100,1.35,.5)]}
LOBES={'pair':[(4,8,8,1.2),(12,1,8.5,1.2)],'many':[(4,3,5,1),(5,11,6.5,1.1),(10,6,5,1),(12,14,5.5,1),(15.5,8,4.5,1)]}

# name, drawing, colours, layout, seed, options, colour word, visible feature
def G(name,how,pal,plan,seed,colour,part,**k): return name,how,pal,plan,seed,k,colour,part
CRYSTALS=[
 G('quartz block',points,'white','duo',0,'white','big clear crystal points with bright and shaded facets',fade=1),
 G('quartz block',points,'ice','lean',0,'white','packed crystal points leaning to one side',fade=1),
 G('quartz block',points,'milk','left',0,'cream white','long milky crystals leaning left',fade=1),
 G('quartz block',points,'ice','giant',0,'white','one huge crystal point among smaller ones',fade=1),
 G('quartz block',druse,'white','down',38,'white','interlocking crystal faces, bright beside shaded',n=6,tone=3.7,amp=2.1),
 G('quartz block',druse,'ice','even',31,'white','crystal tips seen from above, facets lit on one side',n=6,tone=3.7,amp=2.1),
 G('quartz block',broken,'ice','blades',14,'white','long flat crystal faces with bright edges',n=11,tones=(2,3,4,5)),
 G('rose quartz block',broken,'rose','blades',9,'pink','long flat pink faces with bright edges',n=9,tones=(2,3,4,5)),
 G('rose quartz block',druse,'rose','even',7,'pink','interlocking pink crystal faces',n=8,tone=3.4,amp=2.),
 G('smoky quartz block',points,'smoky','trio',0,'brown gray','big smoky brown crystal points with pale tips'),
 G('smoky quartz block',points,'smoky','giant2',0,'brown gray','one huge smoky crystal among smaller ones'),
 G('smoky quartz block',points,'smoky','lean2',0,'brown gray','packed smoky crystal points leaning to one side'),
 G('amethyst block',points,'violet','lean3',0,'purple','packed purple crystal points leaning to one side'),
 G('amethyst block',points,'deep','left2',0,'dark purple','long dark violet crystals with bright tips'),
 G('amethyst block',points,'orchid','big',0,'pink purple','big orchid crystal points with pale pink tips'),
 G('amethyst block',points,'violet','crowd',0,'purple','upright purple points of many sizes'),
 G('amethyst block',points,'lilac','low',0,'light purple','pale lilac crystals lying at a slant'),
 G('amethyst block',points,'deep','giant3',0,'dark purple','one huge violet crystal among smaller ones'),
 G('amethyst block',druse,'violet','even',0,'purple','crystal tips seen from above, facets lit on one side',n=6),
 G('amethyst block',druse,'orchid','even',2,'pink purple','chunky orchid facets around bright tips',n=7),
 G('amethyst block',druse,'lilac','even',3,'light purple','pale lilac facets with crisp edges',n=6,amp=2.2),
 G('amethyst block',druse,'violet','down',37,'purple','big purple and lilac facets with dark gaps',n=6),
 G('amethyst block',broken,'violet','blades',8,'purple','long flat purple faces with bright edges',n=11,tones=(1,2,3,4)),
 G('amethyst block',broken,'deep','blades',15,'dark purple','large dark violet faces with pale edges',n=7,tones=(1,2,3,4)),
 G('malachite',eyes,'deep','two','twoline','green','nested rings around two eyes',seq='line'),
 G('malachite',eyes,'sea','big','bigbroad','blue green','one wide eye of concentric bands and a small one',seq='broad'),
 G('malachite',eyes,'deep','tall','tallfine','green','upright eyes with fine dark and pale rings',seq='fine'),
 G('malachite',scallops,'sea','pair',0,'blue green','overlapping rounded crusts with nested bands',seq='line'),
 G('malachite',eyes,'vivid','flow','flowline5','green','slanted bands flowing past two eyes',seq='line'),
 G('malachite',eyes,'deep','big','bigpale','green','pale rings around dark eyes',seq='pale'),
 G('malachite',eyes,'sea','two','twofine','blue green','fine concentric rings, dark and pale by turns',seq='fine'),
 G('malachite block',eyes,'vivid','row','rowline5','green','flat lying eyes between long wavy bands',seq='line'),
 G('malachite block',eyes,'vivid','tall','tallline','green','upright eyes in broad green bands',seq='line'),
 G('malachite block',scallops,'vivid','many',0,'green','round lobes of different sizes with nested rings',seq='line'),
 G('polished malachite',eyes,'deep','big','bigline','green','glossy concentric rings with a soft bevelled edge',seq='line',polish='bevel'),
 G('polished malachite',eyes,'deep','flow','flowbroad','green','glossy slanted bands with a diagonal sheen',seq='broad',polish='sheen'),
]
def crystal(name,how,pal,plan,seed,k):
    k=dict(k); polish=k.pop('polish',None)
    if how is points: t=points(POINTS[plan],**k)
    elif how in(druse,broken): t=how(rng(f"{'d' if how is druse else 'b'}{seed}"),M=SLANT[plan],**k)
    elif how is eyes: t=eyes(rng("m"+seed),EYES[plan],**k)
    else: t=scallops(0,LOBES[plan],**k)
    return finish((MALA if how in(eyes,scallops) else GEM)[pal][t],polish)
HAND={  # data/blocks_src/ores_<name>.pxg, placed by hand
 'quartz_block_1':('white','clear crystal points leaning together, each with a bright and a shaded facet'),
 'rose_quartz_block_1':('pink','big flat pink faces with white chipped edges'),
 'amethyst_block_1':('purple','a crowd of upright purple crystal points with pale pink tips'),
 'amethyst_block_2':('purple','one broad crystal leaning across smaller ones'),
 'malachite_1':('green','concentric green rings around two eyes'),
 'malachite_block_1':('green','wavy nested bands around flattened eyes'),
 'iron_ore_1':('red brown','large rusty masses with steel gray cores'),
 'iron_ore_in_stone_1':('red brown','a slanted rusty vein with a side branch'),
 'copper_ore_1':('orange and green','orange metal lumps with green tarnish underneath'),
 'copper_ore_in_stone_1':('orange and green','a wavy orange seam with green edges and two loose lumps'),
 'gold_ore_1':('gold','bright rounded gold nuggets'),
 'gold_ore_in_stone_1':('gold','a crooked branching gold vein'),
 'coal_ore_1':('black','broken black lumps with a blue gray shine'),
 'coal_ore_in_stone_1':('black','a wide soft black seam and a thin one'),
}
WORD={'iron':'red brown','copper':'orange and green','gold':'gold','coal':'black'}
WHY={'quartz':'crystals grew in an open crack until they met','amethyst':'purple quartz points grew inward from the walls of a hollow in the rock','malachite':'green copper mineral settled layer upon layer around small lumps',
 'iron':'iron minerals settled in the rock and rusted','copper':'copper metal filled cracks and pores and its surface turned green','gold':'hot water left gold in cracks in the rock','coal':'buried swamp plants were pressed into black layers'}
def textures():
    done=set(); mat=lambda name:next(m for m in WHY if m in name)
    def out(name,a,colour,part): return dict(name=name,px=np.clip(np.asarray(a,float),0,255).round().astype(np.uint8),tile=True,material=mat(name),colour=colour,part=part,why=WHY[mat(name)])
    def hand(name):
        if name in done: return
        done.add(name)
        for f in sorted(SRC.glob(f"ores_{name.replace(' ','_')}_[0-9].pxg")): yield out(name,to_image(load_pxg(f)).convert('RGB'),*HAND[f.stem[5:]])
    for name,how,pal,plan,seed,k,colour,part in CRYSTALS: yield from hand(name); yield out(name,crystal(name,how,pal,plan,seed,k),colour,part)
    n=collections.Counter()
    for metal,name,kind,plan,k,part in PLANS: yield from hand(name); yield out(name,ore(metal,kind,plan,n[name],**k),WORD[metal],part); n[name]+=1
if __name__=='__main__':
    O=pathlib.Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True); n=collections.Counter()
    for t in textures(): Image.fromarray(t['px']).save(O/f"{t['name'].replace(' ','_')}_{n[t['name']]}.png"); n[t['name']]+=1
    print(sum(n.values()),dict(n))
