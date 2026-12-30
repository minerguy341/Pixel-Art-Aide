"""Original (CC0) procedural art for ideas the permissive mods lack: plain building blocks, ores and basic tools.
usage: synth2.py [--check VANILLA.pkl]   run after synth.py; safe to re-run. --tools redraws only the tools, in place. --check drops anything too close to Mojang's art."""
import json,pathlib,pickle,sys,colorsys,zlib,collections
import numpy as np
from PIL import Image
from mcstyle import fit
N=16
MAT={'stone':(128,128,130),'obsidian':(38,28,58),'sandstone':(216,200,150),'red sandstone':(188,102,42),'granite':(156,108,90),'marble':(228,228,232),'basalt':(76,76,84),'slate':(82,92,108),'limestone':(204,196,176),'clay':(158,164,178),'terracotta':(164,92,66),'jade':(70,150,110),'quartz':(236,230,222),'ice':(150,190,244),'copper':(200,110,82),'iron':(204,204,206),'gold':(246,206,70),'amethyst':(142,100,200),'ruby':(196,34,56),'sapphire':(40,82,196),'emerald':(36,180,92),'bone':(224,218,190),'mud':(118,90,72),'nether':(92,34,40),'prismarine':(96,160,148),'moonstone':(180,192,220)}
WOOD={'oak':(176,142,88),'spruce':(116,84,50),'birch':(202,184,128),'jungle':(166,118,84),'acacia':(178,96,52),'dark oak':(74,48,24),'mangrove':(124,54,50),'cherry':(228,172,170),'bamboo':(206,184,84),'crimson':(126,56,82),'warped':(44,116,112),'maple':(196,120,60),'willow':(120,128,84),'palm':(204,160,100),'ebony':(48,42,46),'redwood':(150,70,48)}
COL={'red':(178,44,42),'orange':(228,120,34),'yellow':(240,196,54),'green':(80,130,50),'cyan':(34,146,152),'blue':(52,70,170),'light blue':(90,170,220),'purple':(126,50,176),'magenta':(188,72,180),'pink':(236,146,172),'white':(232,234,236),'gray':(92,96,102),'black':(34,34,40),'brown':(122,82,50)}
def ramp(c,n=6,span=.5):
    """dark to light with a slight hue shift, the way pixel artists shade"""
    h,l,s=colorsys.rgb_to_hls(*[v/255 for v in c]); o=[]
    for k in np.linspace(-1,1,n):
        L=min(.97,max(.03,l*(1+span*k) if k<0 else l+(1-l)*span*.55*k)); o.append([255*v for v in colorsys.hls_to_rgb((h+(.02 if k<0 else -.015)*abs(k))%1,L,min(1,s*(1+.12*-k)))])
    return np.array(o)
def noise(r,cells=(4,8,16)):
    """wrap-around smooth noise, 0..1"""
    z=np.zeros((N,N))
    for c in cells:
        g=r.random((c,c)); y=np.arange(N)*c/N; i=y.astype(int); f=y-i; j=(i+1)%c; a=g[i][:,i]*(1-f)+g[i][:,j]*f; b=g[j][:,i]*(1-f)+g[j][:,j]*f; z+=(a*(1-f[:,None])+b*f[:,None])/c**.6
    z=z.argsort(axis=None).argsort().reshape(N,N)/(N*N-1); return z
def shade(z,R): return R[np.clip((z*len(R)).astype(int),0,len(R)-1)]
def cellwork(rects,R,r,bevel=True):
    a=np.tile(R[0],(N,N,1)); z=noise(r)
    for y,x,h,w in rects:
        t=r.random()*.3
        for i in range(h):
            for j in range(w):
                v=.38+t+(z[(y+i)%N,(x+j)%N]-.5)*.36
                if bevel: v+=.2*(i==0)+.08*(j==0)-.2*(i==h-1)-.06*(j==w-1)
                a[(y+i)%N,(x+j)%N]=R[1:][int(np.clip(v,0,.99)*(len(R)-1))]
    return a
def bricks(R,r):
    H,W=4,8; return cellwork([(y,(x+(W//2)*((y//H)%2)),H-1,W-1) for y in range(0,N,H) for x in range(0,N,W)],R,r)
def tiles(R,r): k=[4,8,8][r.integers(3)]; return cellwork([(y,x,k-1,k-1) for y in range(0,N,k) for x in range(0,N,k)],R,r)
def planks(R,r):
    a=np.zeros((N,N,3)); 
    for b in range(4):
        t=r.random()*.22; cut=int(r.integers(16)); g=np.repeat(r.random((3,8)),2,1); g=np.roll(g,int(r.integers(4)),1)
        for i in range(4):
            for j in range(N): a[b*4+i,j]=R[0] if i==3 or j==cut and i<3 else R[1:][int(np.clip(.42+t+(g[i,j]-.5)*.5+.12*(i==0),0,.99)*(len(R)-1))]
    return a
def rough(R,r): return shade(.5+(noise(r)-.5)*.8,R)
def polished(R,r):
    a=shade(.5+(noise(r,(4,8))-.5)*.4,R); a[0]=R[-1]; a[:,0]=R[-2]; a[-1]=R[0]; a[:,-1]=R[1]; return a
def cobble(R,r):
    P=np.array([[(i+.5+.7*(r.random()-.5))*N/4,(j+(.5 if i%2 else 0)+.5+.7*(r.random()-.5))*N/4] for i in range(4) for j in range(4)]); yy,xx=np.mgrid[:N,:N]+.5; d=abs(np.stack([yy,xx],-1)[:,:,None]-P); d=np.minimum(d,N-d); D=np.sqrt((d**2).sum(-1)); s=np.sort(D,-1); k=D.argmin(-1); t=r.random(16)*.35
    v=np.clip(.35+t[k]+(s[...,1]-s[...,0])*.12+.06*(noise(r)-.5),0,.99); a=R[1:][(v*(len(R)-1)).astype(int)]; a[s[...,1]-s[...,0]<.75]=R[0]; return a
def chiseled(R,r):
    q=r.integers(0,5,(8,8)); q=np.triu(q)+np.triu(q,1).T; q=np.block([[q,q[:,::-1]],[q[::-1],q[::-1,::-1]]]); a=R[1:][np.where(q>2,3,1)]; a[[0,-1]]=R[-1];a[:,[0,-1]]=R[-1];a[[1,-2],1:-1]=R[0];a[1:-1,[1,-2]]=R[0]; return a
def moss(a,r,c=(92,124,48)):
    z=noise(r,(4,8)); m=z>.62; o=a.copy(); G=ramp(c,5,.45); o[m]=G[np.clip(((a[m].mean(-1)/max(1,a.max()))*3+z[m]*1.9).astype(int),0,4)]; return o
def crack(a,r,c=None):
    o=a.copy(); d=np.array(c) if c else a.reshape(-1,3)[a.sum(-1).argmin()]*.55
    for _ in range(3):
        y,x=r.integers(N,size=2); dy,dx=r.choice([-1,1]),r.choice([-1,1])
        for _ in range(int(r.integers(7,13))): o[y%N,x%N]=d; q=r.random(); y+=dy*(q<.65); x+=dx*(q>.4)
    return o
def ore(R,r,c):
    a=rough(R,r); G=ramp(c,5,.5); P=[]
    for _ in range(40):
        y,x=r.integers(1,13,2)
        if all(abs(y-p)+abs(x-q)>4 for p,q in P): P.append((y,x))
        if len(P)==6: break
    for y,x in P:
        for i,j,k in [(0,0,4),(0,1,3),(1,0,2),(1,1,1),(0,2,2),(1,2,1),(2,1,0)]:
            if k in(3,4,1) or r.random()<.7: a[y+i,x+j]=G[k]
        for i,j in((2,0),(2,2)): a[y+i,x+j]=R[0]
    return a
F={'bricks':(bricks,'building block','sturdy wall and house building block'),'tiles':(tiles,'building block','covers floors, walls and roofs'),'cobblestone':(cobble,'building block','rough building block made of broken stones'),'':(rough,'building block','natural terrain and building block'),'polished':(polished,'building block','smooth building block'),'chiseled':(chiseled,'building block','carved decorative building block')}
OV={'mossy':(moss,'moss grew on it in a damp place'),'cracked':(crack,'it is old and damaged'),'snowy':(lambda a,r:moss(a,r,(232,242,250)),'snow settled on it'),'glowing blue cracked':(lambda a,r:crack(a,r,(90,220,255)),'magic energy glows through the cracks'),'glowing orange cracked':(lambda a,r:crack(a,r,(255,160,40)),'hot lava glows through the cracks')}
HOLD=[('mossy','obsidian'),('cracked','sandstone')]  # kept out on purpose: used to test new combinations
T={'pickaxe':("""
................
................
......ooooo.....
.....ohlmmmO23..
......OOOOmm41..
..........2dmO..
.........24OmmO.
........231.OmO.
.......241..omO.
......231...olO.
.....241....ohO.
....231......O..
...241..........
..231...........
..11............
................""",'pickaxe','mines stone and ores','a wooden stick handle'),
'sword':("""
.............oo.
............ohlO
...........ohlmO
..........ohlmO.
.........ohlmO..
........ohlmO...
...oo..ohlmO....
..oggOohlmO.....
...OgdhlmO......
....OdmmO.......
....24dgO.......
...231OggO......
.o241..OgO......
odgO....O.......
oggO............
.OO.............""",'sword','melee weapon for fighting','a crossguard and pommel'),
'axe':("""
................
.........oo.....
........ohlO....
.......ohlmO....
......ohlmm23...
......olmmdm1...
.......OO2dmmO..
........241ddO..
.......231.OO...
......241.......
.....231........
....241.........
...231..........
..241...........
..11............
................""",'axe','chops wood','a wooden stick handle'),
'shovel':("""
................
................
...........ooo..
..........ohhlO.
.........ohlmmO.
........ohlmdmO.
.........2mmmO..
........241mO...
.......231.O....
......241.......
.....231........
....241.........
..2231..........
..241...........
...11...........
................""",'shovel','digs dirt and sand','a wooden stick handle'),
'gem':("""
................
................
.....oooooo.....
....ohhllmmo....
...ohhllllmmo...
..ohhhllllmmdo..
..oooooooooooo..
..olhhlllmmddo..
..oolhllmmmdoo..
...oolhlmmdoo...
....olhlmmdo....
.....olhmdo.....
......olmo......
.......oo.......
................
................""",'raw material','cut jewel used to craft and trade','bright facets'),
'crystal':("""
................
.......oo.......
......ohlo......
......ohlo......
.....ohhlmo.....
..oo.ohhlmo.....
.ohloohhlmo.oo..
.ohlmohhlmoohlo.
.ohlmohhlmohlmo.
..olmdhhlmohlmo.
..olmdhhlmdlmdo.
...olddhlmdlmo..
...oolddmddmdo..
....oooddddoo...
.......oooo.....
................""",'raw material','magical crafting material','a cluster of points'),
'potion':("""
................
......oooo......
......oWwo......
......oooo......
......oGgo......
......oGgo......
.....oGggGo.....
....oGgggggo....
...oGllllllgo...
...oGhllmmmgo...
...oGhlmmmmgo...
...oGlmmmmdgo...
...ogmmmmddgo...
....oggddggo....
.....oooooo.....
................""",'potion','drink that gives a magic effect','a corked glass bottle, because liquid needs a container'),
'fish':("""
................
................
.......ooo......
......ommmoo....
.oo..ollmmmmo...
.omoohhlmmmmmo..
.ommhhllmlmmkmo.
..omlhlllmmmmmo.
..omdlllhlldmo..
.omdodhhhhhoo...
.oo..oddhdo.....
......oddo......
.......oo.......
................
................
................""",'food','eaten to restore hunger','fins and an eye'),
'soup':("""
................
................
................
.....oooooo.....
...oommhmmmoo...
..ommlmmmkmmmo..
.obmmmkmmmlmmbo.
.obbmmmmhmmmbbo.
.oBbbbbbbbbbbBo.
..oBBbbbbbbBBo..
..oBBBBBBBBBBo..
...oBBBBBBBBo...
....ooBBBBoo....
......oooo......
................
................""",'food','warm meal that restores hunger','a wooden bowl, because soup needs a container')}
GEMS={k:MAT[k] for k in('ruby','sapphire','emerald','amethyst','jade','quartz','obsidian')}|{'topaz':(236,160,40),'diamond':(110,224,220)}
METAL={k:MAT[k] for k in('copper','iron','gold','stone','obsidian','bone','emerald','amethyst','sapphire','jade')}|{'steel':(140,148,162),'bronze':(186,132,62),'silver':(214,222,232),'cobalt':(44,90,190),'diamond':(110,224,220)}
SOUP={'tomato':(206,56,36),'pumpkin':(230,140,40),'pea':(112,160,60),'beetroot':(156,34,66),'potato':(226,204,140),'onion':(200,150,90),'fish':(224,196,176),'carrot':(236,134,44)}
FISH={'salmon':(204,92,76),'trout':(130,150,120),'tuna':(70,100,150),'golden':(240,184,50),'piranha':(150,50,60),'cave':(150,130,190),'cod':(178,152,116)}
TOOLS=('pickaxe','sword','axe','shovel'); WTOOL=.9   # 59 pictures only: at the .3 of the other rows here each would be practised a few dozen times
# wooden handles, darkest to lightest. Minecraft's way: strong dark browns, three pixels wide, shaded by the wood itself with no other outline
HANDLE=[((44,31,15),(77,55,25),(108,79,36),(141,105,48)),((38,26,14),(68,45,22),(98,66,31),(128,88,42)),((47,35,19),(82,62,31),(114,88,42),(146,115,56))]
def tones(c):
    """the way Minecraft shades a tool: one colour strength throughout, three head tones close together, then a jump to two dark rims (o above and left, O below and right). g is for guard and end knob"""
    h,l,s=colorsys.rgb_to_hls(*[v/255 for v in c]); l=max(l,.2); f=lambda L: np.array([255*v for v in colorsys.hls_to_rgb(h,min(1,max(0,L)),s)])
    return dict(o=f(max(.13,l*.34)),O=f(max(.075,l*.19)),g=f(l*.55),d=f(l*.74),m=f(l),l=f(l+(1-l)*.3),h=f(l+(1-l)*.72))
def tool(t,c,r):
    """head, guard and end knob in the tool's own material, handle in wood. The outlines follow vanilla's on purpose, so a tool is recognised at once (owner's rule, as most mods do); shades and colours are our own. Already in Minecraft's contrast, so mcstyle.py must leave it alone (the row is marked `styled`)"""
    P=tones(c)|{str(i+1):v for i,v in enumerate(HANDLE[r.integers(3)])}; a=np.zeros((N,N,4),np.uint8)
    for y,l in enumerate(T[t][0].strip().split('\n')):
        for x,ch in enumerate(l):
            if ch!='.': a[y,x]=(*np.clip(P[ch],0,255).round(),255)
    return a
def sprite(t,c,r,wood=(134,96,54)):
    R=ramp(c,6,.55); w=ramp(wood); o=R[0]*.55; P=dict(o=o,d=R[1],m=R[2+int(r.integers(2))],l=R[4],h=R[5]*.4+153,s=w[4],S=w[1],g=ramp((172,140,72))[3],k=R[0]*.7,G=(222,238,244),g2=0,W=(170,124,80),w=(136,94,58),b=w[3],B=w[1])
    if t=='potion': P['g']=(160,190,204)
    a=np.zeros((N,N,4))
    for y,l in enumerate(T[t][0].strip().split('\n')):
        for x,ch in enumerate(l):
            if ch!='.': a[y,x]=(*P[ch],255)
    return a
def main():
    rows=[json.loads(l) for l in open('data/dataset.jsonl') if '"source": "synth2.py"' not in l]; g0=max(r['group'] for r in rows)+1; gid={}; new=[]; out=pathlib.Path('data/images/synthetic2'); out.mkdir(parents=True,exist_ok=True); [f.unlink() for f in out.glob('*.png')]
    def add(name,a,kind,tile,cat,pur,mats,part,why,key,cap,var=0):
        a=np.clip(a,0,255).round().astype(np.uint8); 
        if a.shape[2]==3: a=np.dstack([a,np.full((N,N),255,np.uint8)])
        fn=name.replace(', ','_').replace(' ','_')+f'_{var}.png'; k='seamless block' if tile else kind
        C=[name,f'minecraft {k} texture, {name}',f'{name}, {cat}, {pur}']+cap+([f'{name}, shown with {part}'+(f', because {why}' if why else '')] if part else [])
        new.append((dict(file='images/synthetic2/'+fn,size=16,kind=kind,tile=tile,group=g0+gid.setdefault(key,len(gid)),weight=WTOOL if cat in TOOLS else .3,name=name,category=cat,purpose=pur,materials=mats,recipe=None,parts=[dict(part=part,in_recipe=None,why=why)] if part else [],colors=[],lore=[],captions=C,mod='original synthetic art',authors=['project'],license='CC0-1.0',source='synth2.py',original_path='',vanilla_similarity=None,synthetic=True,**({'styled':True} if cat in TOOLS else {})),a))
    R=lambda s:np.random.default_rng(zlib.crc32(s.encode()))
    pat=[p for p in F]
    for m,c in MAT.items():
        for p in pat:
            if p=='cobblestone' : nm=f'{m} cobble' if m!='stone' else 'cobblestone'
            else: nm=f'{p} {m}' if p in('polished','chiseled') else f'{m} {p}'.strip()
            f,cat,pur=F[p]; r=R(nm)
            opts=['']+list(r.choice(list(OV),2,replace=False))
            for o in opts:
                if o and any(o==h and m==k for h,k in HOLD): continue
                full=f'{o} {nm}'.strip(); q=R(full); a=f(ramp(c,6,.42),q); why=None
                if o: a=OV[o][0](a,q); why=OV[o][1]
                add(full,a,'block',True,cat,pur,[m],{'mossy':'green moss patches','snowy':'white snow patches'}.get(o,'thin cracks' if o else None),why,(p,full) if p in('','chiseled') else (p,m),[f'{full}, block made of {m}'])
    for m,c in WOOD.items():
        for v in range(2):
            r=R(m+str(v))
            if m=='cherry': continue
            add(f'{m} planks',planks(ramp(c,6,.36),r),'block',True,'planks','wooden building block',[m],None,None,('planks',m),[f'{m} wood planks, boards cut from {m} logs'],v)
    for m,c in {**GEMS,'copper':MAT['copper'],'iron':(222,180,150),'gold':MAT['gold'],'coal':(44,44,48)}.items():
        for st in ('stone','sandstone','basalt','nether','slate'):
            if m==st or (m=='amethyst' and st=='basalt'): continue
            nm=f'{m} ore in {st}'; add(nm,ore(ramp(MAT[st],6,.36),R(nm),c),'block',True,'ore',f'mined to get {m}',[m,st],f'bits of {m} in the rock','that is what is mined from it',('ore',nm),[f'{m} ore, {st} rock with {m} bits'])
    for n,c in COL.items():
        for p,f in(('glazed tiles',chiseled),('bricks',bricks),('wool',lambda R,r:shade(.5+(noise(r,(8,16))-.5)*.55,R))):
            if n=='blue' and p=='glazed tiles': continue
            nm=f'{n} {p}'; R1=ramp(c,6,.42); a=f(R1,R(nm))
            if p=='glazed tiles': z=chiseled(np.vstack([ramp((236,232,220),6,.2)]),R(nm+'x')); a=np.where((a.sum(-1)>np.median(a.sum(-1)))[...,None],z,a)
            add(nm,a,'block',True,'building block','coloured decorative block',[],None,None,(p,nm),[f'{n} coloured {p}'])
    for t,D in(('pickaxe',METAL),('sword',METAL),('axe',METAL),('shovel',METAL),('gem',GEMS),('crystal',GEMS|{k:COL[k] for k in('pink','green','white')}),('potion',COL),('fish',FISH),('soup',SOUP)):
        _,cat,pur,part=T[t]; pa,_,why=part.partition(', because ')
        for m,c in D.items():
            if (t,m) in(('pickaxe','copper'),('sword','ruby'),('potion','green')): continue
            nm={'potion':f'{m} potion','gem':f'{m} gem','fish':f'raw {m} fish' if m not in('salmon','trout','tuna','cod','piranha') else f'raw {m}','soup':f'bowl of {m} soup'}.get(t,f'{m} {t}'); w=[(134,96,54),(92,62,36),(170,130,84)][R(nm).integers(3)]
            add(nm,tool(t,c,R(nm)) if t in TOOLS else sprite(t,c,R(nm),w),'item',False,cat,pur,[m] if t not in('potion','soup','fish') else [],pa,why or None,t,[f'{m} coloured liquid in a potion bottle, {cat}' if t=='potion' else f'{nm}, made of {m}' ])
    if '--check' in sys.argv:
        V=np.stack([x[1] for x in pickle.load(open(sys.argv[sys.argv.index('--check')+1],'rb'))]).astype(float); vn=[x[0] for x in pickle.load(open(sys.argv[sys.argv.index('--check')+1],'rb'))]; mv=(V[...,3]>40).reshape(len(V),-1).astype(float); lv=(V[...,:3]@[.299,.587,.114]).reshape(len(V),-1)*mv; keep=[];drop=collections.Counter()
        for r,a in new:
            m=(a[...,3]>40).ravel().astype(float); l=(a[...,:3]@[.299,.587,.114]).ravel()*m; n=np.maximum(mv@m,1); x=lv@m; y=mv@l; cc=(lv@l/n-x*y/n/n)/np.sqrt(np.maximum((lv**2)@m/n-(x/n)**2,4)*np.maximum(mv@(l**2)/n-(y/n)**2,4)); iou=n/(m.sum()+mv.sum(1)-n); s=np.where(iou>.6,cc,0)*iou
            ex=((a[None,...,:3]==V[...,:3]).all(-1)&(a[None,...,3]>0)&(V[...,3]>0)).reshape(len(V),-1).sum(1).max()/m.sum(); r['vanilla_similarity']=round(float(s.max()),3)
            if s.max()>=.8 and r['category'] not in TOOLS or ex>=.3:   # tools may have vanilla's shape (owner's rule), never its pixels
                drop[(r['category'],vn[s.argmax()])]+=1
            else: keep.append((r,a))
        print('dropped as too close to vanilla',sum(drop.values()),drop.most_common(12)); new=keep
    for r,a in new: Image.fromarray(a).save('data/'+r['file']); rows.append(r)
    open('data/dataset.jsonl','w').write('\n'.join(map(json.dumps,rows))); print('added',len(new),'total',len(rows)); return new
def redraw():
    """only the tools, in place: every other row and picture stays as it is"""
    L=[json.loads(l) for l in open('data/dataset.jsonl')]; n=0
    for r in L:
        if r.get('source')=='synth2.py' and r['category'] in TOOLS: a=tool(r['category'],METAL[r['materials'][0]],np.random.default_rng(zlib.crc32(r['name'].encode()))); Image.fromarray(a).save('data/'+r['file']); r['styled']=True; r['weight']=WTOOL; r['fit']=fit(a,'item',r['name']); n+=1
    open('data/dataset.jsonl','w').write(''.join(json.dumps(r)+'\n' for r in L)); print('redrew',n,'tools')
if __name__=='__main__': redraw() if '--tools' in sys.argv else main()
