"""Add the structured natural blocks (the modules in ART) to the dataset. Run after synth2.py; safe to re-run.
usage: python blocks.py [--check REFS.npz]    --check drops anything too close to the art in REFS (see too_close.py)
Replaces synth2's plain noise version of every material drawn here, and holds some out so validation can see natural blocks."""
import collections,json,pathlib,sys,zlib
import numpy as np
from PIL import Image
ART=['blocks_stone','blocks_wood','blocks_layered','blocks_dark','blocks_ores','blocks_modded','blocks_basic']  # each has textures()
HELD={'willow','pink marble','gray granite'}  # whole materials never trained on: does the model carry the idea over?
# weights: marble counts extra because its thin pale veins were the one thing the first run did not learn,
# plain stone because it is the commonest block of all and only has 8 textures against 340 of other rock
SRC='blocks.py'; OUT=pathlib.Path('data/images/synthetic3')
WOOD={'bark':'{m} bark, side of a {m} tree trunk','core':'{m} log core, cut end with growth rings','stripped':'{m} log with the bark removed, bare trunk with straight grain','stripped core':'cut end of a stripped {m} log, growth rings'}
# data.py also trains on "material + category", so each face needs its own category: with plain 'log' for all four, cut ends were taught as "oak log"
# for the same reason natural rock is 'rock', not 'stone', or the word "stone" comes to mean marble and amethyst too
CAT={'bark':'log','core':'log end','stripped':'stripped log','stripped core':'stripped log end'}
def plain_stone():
    """ordinary gray stone: the calm host rock of blocks_ores on its own. synth2's own stone textures stay as they are"""
    from blocks_ores import HOST,rng,stone
    for i,(k,c) in enumerate([('stone','gray'),('stone_dark','dark gray'),('stone_light','light gray'),('stone','gray'),('stone_blue','blue gray'),('stone_dark','dark gray'),('stone_light','light gray'),('stone_warm','gray')]):
        yield dict(name='stone',material='stone',colour=c,tile=True,px=HOST[k][stone(rng(f'plain stone {i}'))].round().astype(np.uint8),part='calm soft patches in a few close grays',why='it is solid rock with no large crystals')
MODDED={'tin','silver','lead','nickel','cobalt','mithril','zinc','uranium','ruby','sapphire','emerald','topaz','diamond','jade'}
def worn(T):
    """mossy, cracked, snowy and glowing versions of the new stones, made with synth2's overlays; skips the combinations it keeps back as tests"""
    from synth2 import OV,HOLD
    o=[]; base=collections.defaultdict(list)
    for t in T:
        if t.get('face') not in WOOD and t['material']!='stone' and not t.get('cat') and ' ore' not in t['name'] and 'top face' not in t['name'] and t['name'] in(t['material'],'polished '+t['material'],t['material']+' block'): base[t['name']].append(t)
    for n,L in base.items():
        q=np.random.default_rng(zlib.crc32(n.encode())); K=[k for k in OV if not any(k==h and L[0]['material']==m for h,m in HOLD)]
        for k in q.choice(K,2,replace=False): t=L[int(q.integers(len(L)))]; o.append(dict(t,name=f'{k} {n}',px=np.clip(OV[k][0](t['px'].astype(float),q),0,255).round().astype(np.uint8),part={'mossy':'green moss patches','snowy':'white snow patches'}.get(k,'thin cracks'),why=OV[k][1]))
    return o
def rows(T,g0):
    seen=collections.Counter(); gid={}
    for t in T:
        n=t['name']; v=seen[n]; seen[n]+=1; wood=t.get('face') in WOOD; m=t['material']; stone=not wood; part=t['part']; why=t.get('why')
        ore=n.endswith(' ore') or ' ore in ' in n; cat=t.get('cat') or(CAT[t['face']] if wood else 'ore' if ore else 'rock'); pur=t['pur'] if t.get('pur') else 'tree trunk block' if wood else 'compact way to store '+m if t.get('cat') else f'mined to get {m}' if ore else 'natural terrain and building block'
        C=[n,f'minecraft seamless block texture, {n}',f'{n}, {cat}, {pur}',f'{n}, shown with {part}'+(f', because {why}' if why else '')]
        if wood: C+=[WOOD[t['face']].format(m=m)]
        elif t.get('pur'): C+=[f"{t['colour']} {cat} with {part}"]
        elif t.get('cat'): C+=[f'block of {m}, {part}']
        elif ore: C+=[f'rock with {m} in it, {part}']
        else: C+=[' '.join(filter(None,[t.get('colour'),m,'rock']))+{'side':', seen from the side','top':', seen from above'}.get(t.get('face'),'')]
        yield dict(file=f"images/synthetic3/{n.replace(', ','_').replace(' ','_')}_{v}.png",size=16,kind='block',tile=bool(t['tile']),group=g0+gid.setdefault((n,v),len(gid)),weight=t.get('weight') or {'marble':4.,'stone':12.}.get(m,1.5 if t.get('cat') or m in MODDED else 2.5),name=n,category=cat,purpose=pur,materials=[m],recipe=None,parts=[dict(part=part,in_recipe=None,why=why)],colors=[t['colour']] if t.get('colour') else [],lore=[],captions=C,mod='original synthetic art',authors=['project'],license='CC0-1.0',source=SRC,original_path='',vanilla_similarity=None,synthetic=True,holdout=v%6==5 or m in HELD or n in HELD),np.asarray(t['px'],np.uint8)
if __name__=='__main__':
    import importlib
    T=[t for m in ART for t in importlib.import_module(m).textures()]+list(plain_stone()); T+=worn(T); mats={t['material'] for t in T if t['material']!='stone' and not t.get('cat') and t.get('face') not in WOOD and ' ore' not in t['name']}; names={t['name'] for t in T}
    old=[json.loads(l) for l in open('data/dataset.jsonl')]; old=[r for r in old if r['source']!=SRC]
    drop=[r for r in old if r['source']=='synth2.py' and (r['category']=='building block' and r['materials'] and r['materials'][0] in mats and not any(k in r['name'] for k in('brick','tile','cobble','chiseled')) or r['category']=='ore' and r['name'] in names)]
    keep=[r for r in old if r not in drop]; R=None; bad=[]
    if '--check' in sys.argv: from too_close import Refs,flat; R=Refs(sys.argv[sys.argv.index('--check')+1])
    OUT.mkdir(parents=True,exist_ok=True); [f.unlink() for f in OUT.glob('*.png')]; new=[]
    for r,a in rows(T,max(r['group'] for r in keep)+1):
        assert a.shape in((16,16,3),(16,16,4)),(r['name'],a.shape)
        if R:
            g=a if a.shape[2]==3 else flat(Image.fromarray(a)); m,mn,e,en=R.score(g); r['vanilla_similarity']=round(m,3)
            if R.bad(g): bad.append((r['name'],round(m,2),mn,round(e,2))); continue
        Image.fromarray(a).convert('RGBA').save('data/'+r['file']); new.append(r)
    for r in drop: pathlib.Path('data',r['file']).unlink(missing_ok=True)
    open('data/dataset.jsonl','w').write('\n'.join(map(json.dumps,keep+new))+'\n')
    print('replaced',[r['name'] for r in drop]); print('dropped as too close',len(bad),bad[:10]); print('added',len(new),'held out',sum(r['holdout'] for r in new),'total',len(keep)+len(new))
