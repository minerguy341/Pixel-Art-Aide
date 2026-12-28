"""Original (CC0) everyday blocks: earth, sand, gravel, snow, bricks, cobble, leaves, grass, planks, wool, concrete, simple rock and a few made blocks.
Minecraft's own textures are not in the training set, so without these the model has no plain example of the words people type first.
Every kind has its own rule or a hand-placed template; mcstyle.py then sets the contrast.   usage: blocks_basic.py OUTDIR"""
import pathlib,sys
import numpy as np
from PIL import Image
from blocks_ores import N,calm,few,h,near4,patches,rank,rng,steps
Y,X=np.mgrid[:N,:N]
def mix(r,*cells,fine=.35):
    """smooth patches with some single-pixel grain, ranked 0..1"""
    return rank(patches(r,*cells)+fine*r.random((N,N)))
def lay(z,pal,cuts=None): P=h(pal); return P[steps(z,cuts or np.linspace(0,1,len(P)+1)[1:-1])]
def dots(r,a,pal,n,sizes=(1,2)):
    """small lit pebbles: light pixel upper left, dark one lower right"""
    P=h(pal); used=np.zeros((N,N),bool); a=a.copy()
    for _ in range(200):
        if not n: break
        y,x=r.integers(0,N,2); w=int(r.integers(sizes[0],sizes[1]+1)); c=[(y%N,(x+i)%N) for i in range(w)]+([((y+1)%N,(x+i)%N) for i in range(w)] if w>1 and r.random()<.6 else [])
        if any(used[(p+i)%N,(q+j)%N] for p,q in c for i in(-1,0,1) for j in(-1,0,1)): continue
        for p,q in c: a[p,q]=P[1]; used[p,q]=True
        a[c[0]]=P[2]; a[c[-1]]=P[0] if len(c)>1 else P[1]; n-=1
    return a
def cells(r,n,sy=1.25,gap=.9,relax=4):
    """n rounded stones that wrap round -> (stone number or -1 in the gaps)"""
    p=r.random((n,2))*N
    def far(p): d=np.abs(np.stack([Y,X],-1)[None]-p[:,None,None]); d=np.minimum(d,N-d); return np.hypot(d[...,0]*sy,d[...,1])
    for _ in range(relax):   # spread the stones out evenly, keeping some irregularity
        c=far(p).argmin(0)
        for i in range(n):
            q=np.argwhere(c==i)
            if len(q): v=(q-p[i]+N/2)%N-N/2; p[i]=(p[i]+.7*v.mean(0))%N
    d=np.sort(far(p),0); c=far(p).argmin(0); return np.where(d[1]-d[0]<gap,-1,c)
def stones(r,c,pal,gap,lit=True,vary=1):
    """colour each stone: own base tone, light on its upper left edge, shade on its lower right"""
    P=h(pal); k=len(P); b=r.integers(1,1+vary+1,c.max()+1); t=b[np.maximum(c,0)]; u,d,l,q=near4(c)
    if lit: t=t+((u!=c)|(l!=c))*1-(((d!=c)|(q!=c))&(u==c)&(l==c))*1
    return np.where((c<0)[...,None],h(gap)[0],P[np.clip(t,0,k-1)])
def gravel(r,i):
    """loose stones only 1-3 pixels wide: every stone has its own tone, a few are lit on top, dark specks lie between them"""
    P=h(['5F5B59 716D6B 827E7C 938F8D A5A19F','5C5C5F 6E6E71 7F7F82 909093 A2A2A5','635B55 756D67 877F79 98908A AAA29C'][i]); n=46+6*i; c=cells(r,n,1.25,0,2); b=r.permutation(np.resize([1,2,2,3,1,3,2],n)); t=b[c]; u,d,l,q=near4(c)
    t=t+((u!=c)&(r.random((N,N))<.4)); t=t-((d!=c)&(q!=c)&(r.random((N,N))<.7)); return P[np.clip(t,0,4)]
def cobbles(r,i):
    """rounded stones: bright upper left, shaded foot, uneven dark gaps"""
    P=h('525355 67686A 7C7D7F 929395 AAABAD'); n=[11,12,10][i]; c=cells(r,n,1.2,0,4); b=r.choice([2,2,3],n); t=b[c]; u,d,l,q=near4(c); w=r.random((N,N))
    e=(d!=c)|(q!=c); top=((u!=c)|(l!=c))&~e; t=np.where(top,b[c]+1,t); t=np.where(e,np.where(w<.35,1,0),t); k=~e&~top&(np.roll(e,-1,0)|np.roll(e,-1,1)); t=np.where(k&(w<.75),b[c]-1,t); t=np.where(~e&(w>.93),t-1,t); return P[np.clip(t,0,4)]
def grow(r,a,pal,share=.4,where=None):
    """moss, snow: clumps on top, gathering in `where` (the gaps)"""
    z=patches(r,(4,4),(8,8))+(.35*where if where is not None else 0); m=rank(z)>1-share; m&=(near4(m).sum(0)>0); q=h(pal)[steps(mix(r,(8,8)),(.3,.72))]; return np.where(m[...,None],q,a)
def courses(r,H,W,pal,mortar,off=.5,wild=0,seam=1):
    """brickwork. H: course heights, W: brick length; every brick has its own tone, lit top row, darker foot"""
    a=np.zeros((N,N,3)); P=h(pal); M=h(mortar); y=0
    for i,e in enumerate(H):
        x0=int(round((i%2)*W*off+(r.integers(-wild,wild+1) if wild else 0))); L=[]; s=0
        while s<N: w=W if N%W==0 and not wild else min(N-s,max(3,int(W+r.integers(-wild,wild+1)))); w=N-s if N-s-w<3 else w; L.append(w); s+=w
        for w in L:
            b=int(r.integers(1,len(P)-1)); t=np.full((e,w),b); n=r.random((e,w)); t[n<.13]-=1; t[n>.9]+=1; t[0,:-1]=np.minimum(t[0,:-1]+1,len(P)-1); t[e-1-seam,:]=np.maximum(b-1,0); q=P[np.clip(t,0,len(P)-1)]
            if seam: q[-1]=M[r.integers(0,len(M),w)]; q[:,-1]=M[r.integers(0,len(M),e)]
            for j in range(w): a[y:y+e,(x0+j)%N]=q[:,j]
            x0+=w
        y+=e
    return a
def crack(r,a,c,n=2):
    a=a.copy()
    for _ in range(n):
        y,x=r.integers(0,N,2); dy,dx=r.choice([-1,1],2)
        for _ in range(int(r.integers(5,10))):
            a[y%N,x%N]=h(c)[0]
            if r.random()<.55: y+=dy
            else: x+=dx
    return a
def boards(r,pal,joint):
    """four boards with sideways grain, a dark seam under each and one joint per board. joint: x of each"""
    P=h(pal); t=1+steps(patches(r,(16,3),(16,6)),(.3,.78))
    for i in range(4): t[i*4]=np.minimum(t[i*4]+(r.random(N)<.6),4); t[i*4+3]=0; t[i*4:i*4+3,joint[i]]=0; t[i*4+1,(joint[i]+2)%N]=1
    return P[np.clip(t,0,len(P)-1)]
def weave(r,pal,kind):
    P=h(pal); z=patches(r,(8,8),(4,4)); w=((X+2*Y)%4<2) if kind==0 else ((X//2+Y)%2==0); return P[np.clip(1+(w*1)+(z>.82)*1-(z<.16)*1,0,len(P)-1)]
def leaves(r,pal,n,shape):
    """little leaves laid over each other from back to front, see-through where none fell"""
    P=h(pal); a=np.zeros((N,N,4)); S={'broad':[(0,0,1),(0,1,2),(1,0,0),(1,1,1),(0,-1,0)],'long':[(0,0,2),(1,0,1),(1,1,1),(2,1,0)],'needle':[(0,0,2),(1,-1,1),(1,0,1),(1,1,0),(2,0,0)],'small':[(0,0,2),(0,1,1),(1,0,0)]}[shape]
    for k in range(n):
        y,x=r.integers(0,N,2); up=int(k>n*.45)+int(k>n*.8); f=r.choice([-1,1])
        for dy,dx,t in S: a[(y+dy)%N,(x+dx*f)%N]=(*P[min(len(P)-1,t+up)],255)
    return a
def rim(a,l=1.14,d=.8): a=a.copy(); a[0]*=l; a[1:,0]*=l; a[-1]*=d; a[1:-1,-1]*=d; return np.clip(a,0,255)
def fringe(r,top,below,shadow,lo=2,hi=5):
    """grass or snow hanging over the edge of the soil"""
    d=np.clip(np.round(lo+(hi-lo)*r.random(N)),lo,hi).astype(int); a=below.copy(); a[Y<d[None]]=top[Y<d[None]]; e=(Y==d[None]); a[e]=a[e]*shadow; return a
def shelf(r,wood,gaps=1):
    P=h(wood); a=np.zeros((N,N,3)); a[:]=P[0]; B=[h(c) for c in('5A2420 8E3A30 B65A48','22345E 38538C 5C7AB4','2A4A2C 44703F 6A965A','4E3420 755032 9A7048','6A5A38 A08C5C CBBA8A','43305A 66497F 8A6BA4')]; last=-1
    for y0,y1 in((1,7),(9,15)):
        x=0; miss=int(r.integers(3,12)) if gaps else -9
        while x<N:
            w=int(r.integers(1,4)); w=min(w,N-x); k=int(r.choice([i for i in range(6) if i!=last])); last=k; H=int(r.integers(4,7))
            if not(x<=miss<x+w): C=B[k]; a[y1-H:y1,x:x+w]=C[1]; a[y1-H:y1,x]=C[2] if w>1 else C[1]; a[y1-H:y1,x+w-1]=C[0] if w>2 else a[y1-H,x+w-1]; a[y1-H+1+int(r.integers(0,2)),x:x+w]=C[2] if r.random()<.6 else C[0]
            x+=w
    for y in(0,8): a[y]=P[2+(r.random(N)<.35)]
    a[7]=a[15]=P[1]; return a
def draw(rows,keys):
    """hand-placed template: one character per pixel, keys: character -> colour"""
    R=rows.strip('\n').split('\n'); assert len(R)==N and all(len(q)==N for q in R),[(i,len(q)) for i,q in enumerate(R) if len(q)!=N]; D={k:h(v)[0] for k,v in(e.split(':') for e in keys.split())}; return np.array([[D[c] for c in q] for q in R])
DIRT='5F4432 765540 8A664B 9F7A5A'; STONE='5E5F61 747577 88898B 9C9D9F AFB0B1'; GRASS='47702B 588536 699742 7DAB50'; MOSS='435A28 567233 6D8C42'
FURNACE=['''
4443444434443443
4322222222222231
4233322333223321
3222222222222211
4211111111111121
3210000000000121
4210000000000121
3211111111111121
4222222222222211
3223332223333221
4211111111111121
321000yy00y00121
42100yooyyoy0121
3210yorooroyo121
4211111111111121
3111211112111111
''','''
4434443444344431
4322232222322221
4232222222222321
3222000000002221
4220011111100221
3200111111110021
4201111111111021
3201111111111021
420111y11y111021
32011yo1yoy11021
4201yoroyoroy021
3200000000000021
4222222222222221
4322333222233221
3222222232222211
2111121111211111
''']
BARREL=['''
0111111111111110
1433343334333431
1322222222222221
1332dddddddd2331
132d44344434d221
133d33333333d321
142d22222222d231
132d44443444d321
133d333kk333d221
142d222kk222d331
132d43444434d221
133d33333333d321
132d22222222d231
1422dddddddd2321
1323332333233321
0111111111111110
''','''
1111111111111111
14i3343i3433i341
1ii2222i2222ii21
1322222222222221
1344434444344431
1333333333333331
1222222222222221
i43443dddd44343i
i33333dkkd33333i
i22222dddd22222i
1344344443444341
1333333333333331
1222222222222221
1ii2222i2222ii21
14i3343i3433i341
1111111111111111
''']
TABLE=['''
dddddddddddddddd
d43443d34443d34d
d33333d33333d33d
d22222d22222d22d
ddddddddddddddd1
d44344d43444d43d
d33333d33333d33d
d22222d22222d22d
dddddddddddddddd
d34434d44344d44d
d33333d33333d33d
d22222d22222d22d
ddddddddddddddd1
d44344d34434d34d
d22222d22222d22d
dddddddddddddddd
''','''
1111111111111111
1cccccccccccccc1
1c43444344434431
1c4dddddddddd3c1
1c3d44d34d43d3c1
1c4d33d33d33d2c1
1c4dddddddddd3c1
1c3d34d44d34d3c1
1c4d33d33d33d2c1
1c4dddddddddd3c1
1c3d44d43d44d3c1
1c4d22d22d22d2c1
1c4dddddddddd3c1
1c3323332333223c
1cccccccccccccc1
1111111111111111
''']
CHEST='''
1111111111111111
1444344443444341
1433333333333321
1333333333333321
1322222222222221
1111111111111111
14434ii66ii34431
133336i77i633321
13332ii66ii23321
1333333dd3333321
1322222222222221
1343444344434431
1333333333333321
1322222222222221
1222222222222211
1111111111111111
'''
WOOD='1:2E1F12 2:7A5A34 3:93703F 4:AA8750 0:1E140C d:4A331C k:C9B27C i:5E6066 c:A34A34 6:9FA2A8 7:D5D7DA'
def textures():
    def T(name,cat,mat,colour,part,why,pur,*px,face=None):
        for a in px:
            a=np.asarray(a,float); a=few(a,9) if a.shape[2]==3 else a
            yield dict(name=name,px=a.round().clip(0,255).astype(np.uint8),tile=True,material=mat,colour=colour,cat=cat,pur=pur,part=part,why=why,weight=2.5)
    R=lambda s:rng('basic '+s); V=lambda s,f,n: [f(R(f'{s} {i}'),i) for i in range(n)]; G='natural ground'; B='building'
    dirt=lambda r,i=0,p=4: dots(r,lay(mix(r,(8,8),(16,16),fine=.5),DIRT,(.2,.55,.86)),'6E645C 8C8279 A39A90',p,(1,1+i%2))
    yield from T('dirt','soil','dirt','brown','loose brown crumbs with a few small pebbles','it is soft earth',G,*V('dirt',dirt,4))
    yield from T('coarse dirt','soil','dirt','brown','brown earth with many gray stones','stones are mixed into the earth',G,*V('coarse',lambda r,i:dirt(r,1,11),2))
    yield from T('mud','wet soil','mud','dark brown','smooth dark wet patches','water has soaked the earth',G,*V('mud',lambda r,i:lay(mix(r,(6,4),(8,8),fine=.12),'332D2E 3F3839 4B4444 5A5352',(.2,.6,.9)),2))
    yield from T('gravel','gravel','gravel','gray','many small loose stones','it is broken rock from rivers',G,*V('gravel',gravel,3))
    yield from T('sand','sand','sand','pale yellow','fine even grains','wind and water ground the rock to grains',G,*V('sand',lambda r,i:lay(mix(r,(8,4),(16,16),fine=.6),'CDBA86 D8C794 E1D2A3 EBDEB6',(.18,.55,.88)),3))
    yield from T('red sand','red sand','rusty sand','orange','fine even orange grains','iron in the grains has rusted',G,*V('rsand',lambda r,i:lay(mix(r,(8,4),(16,16),fine=.6),'9E5320 AE6027 BC6E31 C97E40',(.18,.55,.88)),2))
    yield from T('clay','clay','clay','blue gray','smooth flat patches','it is very fine and sticky',G,*V('clay',lambda r,i:lay(patches(r,(8,3),(16,4)),'939AA9 9DA4B2 A8AEBB B3B9C5',(.2,.6,.9)),2))
    yield from T('snow','snow','snow','white','soft white with faint blue shade','fresh snow is almost even',G,*V('snow',lambda r,i:lay(patches(r,(6,4),(8,8)),'DDE7EF E9F0F5 F4F8FB FFFFFF',(.1,.4,.85)),3))
    def ice(r,pal,n):
        a=lay(patches(r,(4,4),(8,8)),pal,(.25,.75,.97)); P=h(pal)
        for _ in range(n):
            y,x=r.integers(0,N,2)
            for k in range(int(r.integers(3,7))): a[(y-k)%N,(x+k)%N]=P[3]
        return a
    yield from T('ice','ice','ice','light blue','pale slanted streaks','light glides over its smooth surface','frozen water',*V('ice',lambda r,i:ice(r,'7FA6EA 90B4F2 A2C3F8 C2D8FF',4),2))
    yield from T('packed ice','packed ice','ice','blue','solid blue with a few pale streaks','the ice is pressed so hard that it is not see-through','frozen water',*V('pice',lambda r,i:ice(r,'7596D6 84A5E2 94B4EC ACC8F6',3),2))
    top=lambda r,i=0:lay(mix(r,(8,16),(16,16),fine=.45),GRASS,(.22,.58,.88)); snow=lambda r:lay(patches(r,(6,4),(8,8)),'DDE7EF E9F0F5 F4F8FB FFFFFF',(.1,.4,.85))
    yield from T('grass block, top face','grass','grass','green','short green blades seen from above','grass covers the soil',G,*V('gtop',top,3))
    yield from T('grass block, side face','grass-topped soil','dirt','green and brown','a ragged green fringe hanging over brown dirt','grass grows on top of the soil',G,*V('gside',lambda r,i:fringe(r,top(r),dirt(r,0,3),.78),3))
    yield from T('snowy grass block, side face','snow-topped soil','dirt','white and brown','white snow hanging over brown dirt','snow has settled on the soil',G,*V('sside',lambda r,i:fringe(r,snow(r),dirt(r,0,3),.78),2))
    yield from T('moss block','moss','moss','green','thick soft clumps','moss grows in damp shade',G,*V('moss',lambda r,i:lay(mix(r,(5,5),(8,8),fine=.22),'435628 526930 627C39 748F45',(.2,.55,.86)),2))
    LV=dict(why='light falls between the leaves',pur='tree foliage')
    for n,c,p,s,k in(('oak leaves','green','2F5A20 41752C 55903A 6CAA4B','broad',4),('birch leaves','light green','4C6E2A 648A38 7DA64A 98BF62','small',2),('spruce leaves','dark green','20402C 2D553A 3C6B4A 4E815B','needle',2),('dark oak leaves','dark green','22451A 30591F 406E2A 528338','broad',2),('jungle leaves','green','2A6A1A 388526 4CA134 64BA46','long',2),('cherry leaves','pink','B8698E D08AA9 E5ABC2 F6CDDB','small',2),('maple leaves','orange','8A3414 B24E1C D06C28 E88F42','broad',2)):
        yield from T(n,'leaves',n.split(' leaves')[0],c,'small overlapping leaves with gaps between them',LV['why'],LV['pur'],*V(n,lambda r,i:leaves(r,p,{'broad':64,'long':74,'needle':64,'small':96}[s],s),k))
    # every brick wall shares one grid (and synth2 the same one): with a new layout in each picture the model averaged them into stripes
    G4=([4]*4,8); BR='7E4032 954F3D A7604C B87460'; yield from T('bricks','brick wall','clay','red','rows of red bricks with pale mortar','each row is shifted so the joints do not line up',B,courses(R('b0'),*G4,BR,'A89B8D 9A8D80'),courses(R('b1'),*G4,BR,'A3978A 93887C'),courses(R('b2'),*G4,'70382F 86473A 9A5847 AD6B58','B0A496 A09486'),courses(R('b3'),*G4,BR,'9C9084 8E8276'))
    yield from T('nether bricks','brick wall','netherrack','dark red','rows of dark red bricks with black joints','they are baked from hot red rock',B,courses(R('n0'),*G4,'2A1218 361820 431F28 512832','180A0E'),courses(R('n1'),*G4,'2A1218 361820 431F28 512832','180A0E'))
    SB=lambda r,i:courses(r,*G4,STONE,'56575A 606164'); yield from T('stone bricks','brick wall','stone','gray','large cut gray stones with thin dark joints','cut stones lock together',B,*V('sb',SB,3))
    yield from T('cracked stone bricks','brick wall','stone','gray','cut gray stones with dark cracks','age has split the stones',B,*V('csb',lambda r,i:crack(r,SB(r,i),'47484B',3),2)); yield from T('mossy stone bricks','brick wall','stone','gray and green','cut gray stones with moss in the joints','moss grows where water sits',B,*V('msb',lambda r,i:grow(r,SB(r,i),MOSS,.34),2))
    yield from T('cobblestone','cobbles','stone','gray','rounded gray stones packed together','rough stones fill the gaps between each other',B,*V('cob',cobbles,3)); 
    mossy=lambda r,i:grow(r,cobbles(r,i),MOSS,.36)
    yield from T('mossy cobblestone','cobbles','stone','gray and green','rounded gray stones with green moss in the gaps','moss grows where water sits',B,*V('mcob',mossy,2)); yield from T('smooth stone','smooth block','stone','light gray','an almost even gray with very soft patches','it is baked and polished flat',B,*V('smooth',lambda r,i:lay(patches(r,(3+2*i,3),(8,6)),'94959A 9C9EA1 A3A5A8 AAACAE',(.16,.5,.86)),2))
    for n,c,p,q,w in(('diorite','white','A3A3A6 BBBBBE D1D1D3 E6E6E8',((8,8),(16,16)),'white and gray crystals'),('andesite','gray','77797A 848788 929596 A2A5A5',((8,6),(16,8)),'fine gray speckles'),('tuff','gray green','555951 62675E 70756B 7F847A',((8,5),(16,8)),'gray green ash with small patches'),('calcite','white','CFD1CC DCDEDA E7E9E5 F2F3F0',((16,4),(8,6)),'pale soft layers'),('deepslate','dark gray','3B3B40 47474C 545459 626268',((16,3),(16,6)),'dark layers lying flat'),('blackstone','black','211C25 2B2630 37313C 454049',((8,5),(16,8)),'rough dark patches')):
        f=lambda r,i:lay(mix(r,*q,fine=.25),p,(.2,.55,.87)); yield from T(n,'rock',n,c,w,'it is '+('molten rock that cooled' if n in('diorite','andesite','blackstone') else 'pressed ash' if n=='tuff' else 'rock pressed deep underground'),'natural terrain',*V(n,f,2))
        if n not in('tuff','calcite'): yield from T('polished '+n,'polished block',n,c,'a smooth face with a light upper edge and a dark lower edge','it is cut and polished',B,*V('p'+n,lambda r,i:rim(lay(mix(r,*q,fine=.1),p,(.12,.6,.95)),1.12,.76),1))
    yield from T('netherrack','rock','netherrack','red','rough dark red folds','it is hot crumbling rock','natural terrain',*V('nr',lambda r,i:lay(mix(r,(8,5),(16,8),fine=.25),'521D1F 682829 7F3837 974C49',(.22,.55,.86)),2)); yield from T('soul sand','soul sand','dark sand','dark brown','dark sand with sunken hollows','it sinks when stepped on',G,*V('ss',lambda r,i:lay(mix(r,(5,4),(8,8),fine=.25),'34261F 46352B 574437 695546',(.2,.5,.85)),2))
    yield from T('end stone','rock','end stone','pale yellow','pale rock with small darker pits','it is dry and full of pits','natural terrain',*V('es',lambda r,i:lay(mix(r,(6,6),(8,8),fine=.2),'BDB982 D3D09A DEDCA8 EAE9BC',(.17,.45,.85)),2)); yield from T('glowstone','glowing crystal','glowstone','yellow','bright yellow lumps with brown gaps','the lumps shine from inside','giving light',*V('gs',lambda r,i:stones(r,cells(r,13+3*i,1.1,.8),'B27A3A D6A050 F0CB78 FFEFB4','7C5228',vary=2),2))
    for n,c,p,s in(('oak planks','light brown','6E5230 9A7A48 AD8C56 BE9D66 CBAC78',2),('spruce planks','brown','4A331C 6C4E2C 7C5B36 8C6A42 9A7850',2),('birch planks','pale yellow','8E7C50 BCA874 CBB885 D8C798 E2D3A8',2),('dark oak planks','dark brown','281808 3C2612 4A3119 593D22 674A2C',1),('acacia planks','orange','6E361A 9C5430 AE6239 BE7146 CA8056',1),('jungle planks','reddish brown','6A4A34 946C4C A67C5A B68C68 C49B78',1),('cherry planks','pink','A46A66 D0958E DDA8A0 E8BBB2 F0CBC3',1)):
        yield from T(n,'planks',n[:-7],c,'four flat boards with dark seams','logs are sawn into boards',B,*[boards(R(f'{n}{i}'),p,[(3,11,6,14),(9,2,13,5)][i]) for i in range(s)])
    for c,p in(('white','CDD2D4 DADFE0 E6EAEB F2F5F5'),('gray','3A3F43 44494D 4F5458 5A6064'),('black','131418 1A1B20 222329 2B2C33'),('red','8A1F1F 9B2726 AC302D BB3D38'),('orange','CF650F DE7419 EC842A F6963F'),('yellow','DDAE22 EBBD30 F5CB45 FCD960'),('green','44601A 506F20 5E7F29 6D8F36'),('blue','2B3080 353B92 4047A3 4F57B3'),('light blue','2F94BF 3BA4CD 4CB3DA 63C2E5'),('purple','63237F 722D91 8239A2 934AB2'),('pink','D67490 E286A0 ED99B0 F6AEC1')):
        yield from T(f'{c} wool','wool','spun yarn',c,'soft woven threads','wool is spun and woven','decoration and bedding',weave(R('w'+c),p,len(c)%2))
        if c not in('light blue','pink','purple'): q=h(p); yield from T(f'{c} concrete','concrete','cement',c,'one flat even colour','it is poured smooth',B,(q[1]*.8+q[2]*.2)+(patches(R('c'+c),(6,6))>.5)[...,None]*2.)
    for c,p in(('orange','8E4A2A 98522F A25A35'),('white','C4A797 CDB1A1 D5BBAC'),('brown','4A3022 523627 5A3D2D'),('red','84382C 8E3F32 984839')): yield from T(f'{c} terracotta','terracotta','clay',c,'smooth baked clay in one dull colour','it is clay hardened by fire',B,lay(patches(R('t'+c),(8,4)),p,(.3,.8)))
    yield from T('bookshelf, side face','bookshelf','wood','many colours','two rows of coloured book spines between wooden shelves','books stand side by side','storing books',*V('bs',lambda r,i:shelf(r,'3A2816 6E5230 A5834F BB9A64',i%2),3))
    def hay(r,i): a=lay(patches(r,(4,16),(3,16)),'8E6C16 B08A22 CBA632 E2C24E',(.2,.55,.85)); b=h('6E3A1C 8E5028 5A2E16'); [a.__setitem__(slice(y,y+1),b[(X[0]//2+y)%2]) for y in((3,12),(5,11))[i]]; [a.__setitem__(y,a[y]*.8) for y in((4,13),(6,12))[i]]; return a
    yield from T('hay bale, side face','hay bale','straw','yellow','upright straw held by two dark ropes','the straw is pressed and tied','animal food',*V('hay',hay,2))
    def ribs(r,i,pal,n): q=(X+np.round(.8*np.sin(Y/N*2*np.pi+i)).astype(int))%N%(N//n)/(N//n); t=np.select([q<.13,q<.38,q<.76],[0,3,2],1); z=patches(r,(8,8)); return h(pal)[np.clip(t+(z>.88)-(z<.1),0,3)]
    yield from T('pumpkin, side face','pumpkin','pumpkin','orange','rounded orange ribs with dark grooves','a pumpkin grows in ribs','food and lanterns',*V('pk',lambda r,i:ribs(r,i,'94500F B96A16 D18222 E59B38',[4,2][i]),2))
    def melon(r,i): w=X+np.round(1.3*np.sin(Y/N*2*np.pi*(1+i)+2*i)).astype(int); s=(w//2)%4; z=patches(r,(16,8)); return h('3C5E17 547A20 73972E 93B23E')[np.clip(np.select([s==0,s==2],[0,3],1)+(z>.75)-(z<.12),0,3)]
    yield from T('melon, side face','melon','melon','green','wavy light and dark green stripes','a melon rind is striped','food',*V('ml',melon,2))
    K='0:1C1C1F 1:55565A 2:737478 3:86878B 4:9A9B9F y:FFD75A o:F08A28 r:C2431C'; yield from T('furnace, front face','furnace','stone','gray','a dark opening with a fire inside a stone front','fuel burns in the opening','smelting',*[draw(f,K) for f in FURNACE])
    yield from T('barrel, top face','barrel','wood','brown','boards framed by a dark hoop with a small plug','a lid closes the barrel','storage',*[draw(f,WOOD) for f in BARREL]); yield from T('crafting table, top face','crafting table','wood','brown','a wooden top cut into a grid of squares','items are laid out on the grid','making things',*[draw(f,WOOD) for f in TABLE]); yield from T('chest, front face','chest','wood','brown','wooden boards with a metal lock in the middle','the lid is held shut by a lock','storage',draw(CHEST,WOOD))
if __name__=='__main__':
    import collections; O=pathlib.Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True); n=collections.Counter()
    for t in textures(): Image.fromarray(t['px']).save(O/f"{t['name'].replace(', ','_').replace(' ','_')}_{n[t['name']]}.png"); n[t['name']]+=1
    print(sum(n.values()),'textures,',len(n),'names')
