"""Make the training set look like it belongs in Minecraft. Last step of the data pipeline: python mcstyle.py [--dry]
1. our own art keeps its shapes but gets the light-dark spread (and for wood the brightness) that Minecraft uses for that kind of block or item
2. every row gets `fit`, a factor on its training weight: textures noisier or harsher than nearly all of Minecraft's are drawn less often
The numbers are medians and percentiles measured over the 1.21.1 textures on our own machine. No Minecraft pixels are stored or used here.
Safe to re-run: a row already done is marked `styled`, and synth*.py / blocks.py drop the mark when they redraw it."""
import json,pathlib,re,sys
import numpy as np
from PIL import Image
LUM=np.array([.2126,.7152,.0722])*100/255
# (pattern on "kind name", spread to aim for = standard deviation of lightness 0-100, factor on brightness). first match wins
FAMILY=[(r'block snowy grass',22,1),(r'block .*coal ore',14,1),(r'block .* ore\b',12,1),(r'block stripped birch log, top face',6,.92),(r'block stripped birch log',4.5,.92),(r'block birch log, top face',14,.93),(r'block birch log',19,1),
 (r'block stripped .* log, top face',6,.82),(r'block stripped .* log',4.5,.82),(r'block .* log, top face',11,.86),(r'block .* log',7.5,.84),(r'block .*(marble|quartz)',8,1),(r'block .*(amethyst|malachite|prismarine|ruby|sapphire|emerald|jade|diamond)',12.5,.97),
 (r'block .*basalt',8.5,1),(r'block .*obsidian',7.5,.85),(r'block .*brick',7.5,.92),(r'block .*cobble',9.5,.92),(r'block .*(tile|polished)',8,.95),(r'block .*sandstone',7,1),(r'block .*planks',8,1),(r'block .*gneiss',9.5,.95),(r'block .*(iron|gold|copper|bronze|silver|steel|cobalt)',10,1),(r'block ',8,.95),
 (r'item .*(iron|gold|golden|silver|steel).*(sword|dagger)',29,1),(r'item .*(sword|axe|shovel|hoe)',21,1),(r'item .*(soup|stew|fish|salmon|trout|tuna|cod|apple|bread)',19,1),(r'item ',24,1)]
OVERLAY=r'\b(glowing|mossy|snowy)\b'   # a second colour on purpose, so more spread is right
def family(kind,name): return next((s,b) for p,s,b in FAMILY if re.match(p,f'{kind} {name}'))
def calm(a,kind,name):
    """a: H,W,4 uint8 -> same picture, pulled towards its own mean colour until its spread is what Minecraft uses for this family"""
    m=a[...,3]>=128; c=a[...,:3].astype(float); t,b=family(kind,name); t*=1.35 if re.search(OVERLAY,name) else 1; s=(c[m]@LUM).std(); o=a.copy()
    k=min(1,t/max(s,1e-6)); k=k+(1-k)*.12   # keep a little of what makes one texture bolder than another
    mu=c[m].mean(0); o[m,:3]=np.clip((mu+(c[m]-mu)*k)*b,0,255).round(); return o
# Minecraft's median and 85th percentile: neighbour contrast, share of pixels with no similar neighbour, spread, bright end
RANGE={'block':((6.4,10.8),(21,39.5),(8,15.7),(63,86)),'cutout':((7.5,11.4),(37,57),(9.2,17.2),(61,88)),'tool':((17.5,29),(63,73),(17,27.6),(72,97)),'item':((12.8,19.2),(27,43),(18.4,27.3),(81,97))}
TOOL=r'.*\b\w*(sword|axe|shovel|hoe|knife|dagger|hammer|mace|spear|scythe|sickle|staff|wand|rod|arrow|bow|trident|stick|bone|brush|wrench|machete|katana|blade|saw|paxel)\b'   # thin diagonals, so nearly every pixel touches an edge
def group(a,kind,name): return ('tool' if re.match(TOOL,name.lower()) else 'item') if kind=='item' else 'block' if (a[...,3]>=128).all() else 'cutout'
def numbers(a):
    c=a[...,:3].astype(float); m=a[...,3]>=128; l=c@LUM; full=m.all(); same=np.zeros(m.shape,bool); d=[]
    for s,ax in((1,0),(-1,0),(1,1),(-1,1)):
        m2=np.roll(m,s,ax).copy()
        if not full: ix=[slice(None)]*2; ix[ax]=0 if s==1 else -1; m2[tuple(ix)]=False
        ok=m&m2; d.append(np.abs(l-np.roll(l,s,ax))[ok]); same|=ok&(np.abs(c-np.roll(c,s,ax)).sum(-1)<=12)
    return np.concatenate(d).mean(),100*(~same[m]).mean(),l[m].std(),np.percentile(l[m],98)
def fit(a,kind,name):
    """1.25 for a texture as calm as Minecraft's typical one, down to .2 far outside its range"""
    if (a[...,3]>=128).sum()<12: return 1.   # nearly all see-through: nothing to measure
    z=sum(max(0,x-hi)/(hi-md) for x,(md,hi) in zip(numbers(a),RANGE[group(a,kind,name)])); return round(float(max(.2,1.25*np.exp(-.9*z))),3)
if __name__=='__main__':
    dry='--dry' in sys.argv; R=[json.loads(l) for l in open('data/dataset.jsonl')]; n=0
    for r in R:
        f=pathlib.Path('data',r['file'])
        if not f.exists(): continue
        a=np.asarray(Image.open(f).convert('RGBA'))
        if r.get('synthetic') and not r.get('styled') and r['size']==16:
            a=calm(a,r['kind'],r['name']); n+=1; r['styled']=True
            if not dry: Image.fromarray(a).save(f)
        r['fit']=fit(a,r['kind'],r['name'])
    if not dry: open('data/dataset.jsonl','w').write(''.join(json.dumps(r)+'\n' for r in R))
    v=np.array([r.get('fit',1) for r in R if not r.get('synthetic')]); print('restyled',n,'| mod textures drawn at under half weight:',(v<.5).sum(),'of',len(v))
