"""Original (CC0) 16x16 blocks that mods add but Minecraft does not have, drawn in Minecraft's manner: few close tones, soft contrast, light from the upper left.
storage blocks:  metal (brushed panel, framed ingots, riveted plate) and gem (one cut stone, four cut stones, slanted facets)
ores:            tin, silver, ruby, uranium ... as small clusters in a calm host rock, painted with ore() from blocks_ores.py
usage: blocks_modded.py OUTDIR   saves every texture as a PNG.   textures() yields them."""
import collections,pathlib,sys
import numpy as np
from PIL import Image
import blocks_ores as B
from blocks_ores import h,rng,patches,L,N
# dark, middle, light. The dark end leans cool, the light end warm, as in the game's own ramps
METAL={'iron':'8C8C94 C6C6C8 EEEEEA','gold':'B0701E EDB932 FFEE8C','copper':'8A4231 C46C4E EBA07C','steel':'4C525E 767E8A A6AEB6','silver':'7E8CA0 B8C6D2 EAF2F4','bronze':'6E4522 A8713A D6A565','brass':'7C5F22 BC9A42 E6CD7C','tin':'76868C A6B5B8 D4DEDC','lead':'3C3F58 5C6080 868CA6','cobalt':'1E3A84 3563B4 6C9ADC',
 'nickel':'7C775C AEA886 D9D4B4','platinum':'7C9298 B0C8CA E2F0EC','mithril':'3C7C90 72B4C0 BCE6E4','titanium':'5A5E6C 8C90A0 BEC0CA'}
GEM={'diamond':'2A9C9C 5EDCD4 C4FAF0','emerald':'127A3C 2EBE62 94F0A8','ruby':'7C1230 C0284A F07C86','sapphire':'1C2F8C 3458C8 86A8F2','topaz':'B0621A EC9C34 FFDC8A','jade':'2C6E50 58A67C A6DAB4','opal':'8CA2BC C6D4E2 F6EEF0','onyx':'16161E 2C2C38 5A5A6C','peridot':'567818 90B434 D2E886','garnet':'541020 8C2434 C8626A'}
OREMETAL={'tin':METAL['tin'],'silver':METAL['silver'],'lead':'2E3150 565B80 8E94B4','nickel':'8E8250 C4B87E EEE6B8','cobalt':METAL['cobalt'],'mithril':METAL['mithril'],'zinc':'6E8478 A2B8A6 D6E4D2','uranium':'3E7A1C 74BC34 C6F27C','ruby':GEM['ruby'],'sapphire':GEM['sapphire'],'emerald':GEM['emerald'],'topaz':GEM['topaz'],'diamond':GEM['diamond'],'jade':GEM['jade']}
def ramp(s,n=7):
    c=h(s); t=np.linspace(0,2,n); return np.array([np.interp(t,[0,1,2],c[:,k]) for k in range(3)]).T
Y,X=np.mgrid[:N,:N]
def bevel(t,y0,x0,y1,x1,lit=5,dark=1,mid=3):
    """raised plate: lit top and left edge, dark bottom and right edge, middle tone in the two corners where they meet"""
    t[y0,x0:x1]=lit; t[y0:y1,x0]=lit; t[y1-1,x0:x1]=dark; t[y0:y1,x1-1]=dark; t[y1-1,x0]=t[y0,x1-1]=mid; return t
def soft(r,a,b,cells=(8,3)): return np.where(patches(r,cells)>b,1,np.where(patches(r,cells)<a,-1,0))
def brushed(r):
    t=3+soft(r,.3,.68,(16,3)); y=int(r.integers(3,6)); t[y:y+2]+=1; t[y+6:y+8]-=1; return bevel(np.clip(t,2,5),0,0,N,N)
def bars(r):
    """three long ingots lying in a shallow frame, tapered at the ends"""
    t=bevel(np.full((N,N),2),0,0,N,N,lit=4,dark=1); a=int(r.integers(0,2))
    for i,y in enumerate((2,6,11)):
        b=3 if i<2 else 3; x0,x1=(2,13) if (i+a)%2 else (3,14); t[y,x0+1:x1-1]=5; t[y+1,x0:x1]=4; t[y+2,x0:x1]=3; t[y+1,x0]=5; t[y+2,x1-1]=2; t[y+b,x0+1:x1]=1; g=int(r.integers(x0+2,x1-4)); t[y+1,g:g+2]=5; t[y,g+1]=6
    return t
def riveted(r):
    t=3+soft(r,.34,.66,(5,5)); t=np.where((X+Y+int(r.integers(0,6)))%16<3,np.minimum(t+1,4),t); t=bevel(np.clip(t,2,4),0,0,N,N)
    for y in(3,12):
        for x in(3,12): t[y,x]=6; t[y+1,x]=t[y,x+1]=2; t[y+1,x+1]=1
    return t
def cut(r,y0=0,x0=0,n=16,rim=4):
    """a square-cut stone seen from above: four slanted sides, each with its own light, round a flat table"""
    y,x=np.mgrid[:n,:n]; e=np.minimum(np.minimum(y,n-1-y),np.minimum(x,n-1-x)); top=(y<=x)&(y<n-1-x); left=(x<y)&(x<=n-1-y); right=(x>=n-1-y)&(y<=x)&~top
    t=np.where(top,5,np.where(left,4,np.where(right,2,1))); t=np.where(e>=rim,3,t); t=np.where((e==0),np.maximum(t-1,0),t); a=int(r.integers(0,3)); t[rim:n-rim,rim:n-rim]+=((x+y)[rim:n-rim,rim:n-rim]+a)%(n//2)<2; k=rim+int(r.integers(0,2)); t[k,k]=6; return t
def four(r): t=np.zeros((N,N),int); [t.__setitem__((slice(y,y+8),slice(x,x+8)),cut(r,n=8,rim=2)) for y in(0,8) for x in(0,8)]; return t
def slanted(r):
    p=int(r.choice([1,2])); k=(X*p+Y+int(r.integers(0,16)))%16; w=np.array([4,4,5,5,3,3,3,2,2,4,4,3,1,1,2,3]); t=w[k]+(soft(r,.25,.8,(4,4))); q=np.argwhere(k==3); t=np.clip(t,1,5); t[tuple(q[int(r.integers(len(q)))])]=6; return t
STYLE={'metal':[(brushed,'brushed metal panel with a lit upper edge'),(bars,'three ingots lying in a metal frame'),(riveted,'metal plate with four rivets')],'gem':[(cut,'one large square-cut stone'),(four,'four cut stones'),(slanted,'slanted polished facets')]}
def scatter(r,n,big):
    """n small lumps kept apart, also across the edges"""
    P=[]
    for _ in range(400):
        q=r.random(2)*N
        if all(np.hypot(*np.minimum(abs(q-p),N-abs(q-p)))>13/n**.5 for p in P): P.append(q)
        if len(P)==n: break
    return [L(round(y,1),round(x,1),round(big*(.8+.4*r.random()),1),round(big*(1+.6*r.random()),1),int(r.integers(-40,40)),'a') for y,x in P]
def textures():
    for kind,D in(('metal',METAL),('gem',GEM)):
        for m,s in D.items():
            for i,(f,part) in enumerate(STYLE[kind]):
                C=ramp(s); yield dict(name=f'{m} block',material=m,cat='storage block',tile=True,px=C[f(rng(f'{m}{i}'))].round().astype(np.uint8),part=part,why=f'it is made of nine {"ingots" if kind=="metal" else "gems"} pressed together')
    for m,s in OREMETAL.items():
        B.ORE[m]=ramp(s,5)
        for i,(name,host,n,big,part) in enumerate([('','stone',6,1.35,'small angular clusters'),('','stone_light',4,1.8,'a few chunky lumps'),('','stone_dark',8,1.05,'many small flecks'),(' in stone','stone',5,1.55,'scattered lumps'),(' in slate','slate',5,1.5,'scattered lumps in dark rock')]):
            yield dict(name=f'{m} ore{name}',material=m,tile=True,px=np.clip(B.ore(m,host,scatter(rng(f'{m} plan {i}'),n,big),i),0,255).round().astype(np.uint8),part=f'{part} of {m}',why=f'{m} collected in cracks and pockets of the rock')
if __name__=='__main__':
    O=pathlib.Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True); n=collections.Counter()
    for t in textures(): Image.fromarray(t['px']).save(O/f"{t['name'].replace(' ','_')}_{n[t['name']]}.png"); n[t['name']]+=1
    print(sum(n.values()))
