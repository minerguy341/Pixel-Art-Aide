"""Original (CC0) layered sprites: one shared bag + a changing seed marking. (Buckets are not trained at all: see bucket.py.) Appends to data/dataset.jsonl; safe to re-run after caption.py."""
import json,pathlib
import numpy as np
from PIL import Image
# legend: . empty  o outline  d dark  m mid  l light  h highlight  F fluid surface  D drip  s string
BAG="""
................
.....o....o.....
....olo..olo....
....omlooldo....
.....omlmdo.....
.....ssssss.....
....oomlmdoo....
...olllmmmmdo...
..ollmmmmmmmdo..
..olmmmSSmmmdo..
..olmmSTTSmmdo..
..olmmSTTSmmdo..
..olmmmSSmmddo..
..oommmmmmddoo..
....oooooooo....
................"""
C=dict(o=(74,52,34),d=(140,104,66),m=(176,138,92),l=(208,172,122),s=(112,40,36))
SD={'wheat':(214,184,84),'tomato':(226,120,50),'cabbage':(110,150,70),'pumpkin':(238,226,190),'melon':(60,44,36),'carrot':(236,130,30),'beetroot':(160,50,60),'cotton':(238,238,230),'rice':(230,220,180),'chili pepper':(206,44,30),'blueberry':(70,84,176),'grape':(120,60,150),'sunflower':(60,56,60),'corn':(246,204,60),'lettuce':(130,200,80),'flax':(130,150,214)}
def sh(c,k): return tuple(int(max(0,min(255,x*k))) for x in c)
def draw(t,p,rng):
    a=np.zeros((16,16,4),np.uint8)
    for y,l in enumerate(t.strip().split('\n')):
        for x,ch in enumerate(l):
            if ch!='.': c=p[ch]; a[y,x]=(*(c[rng.integers(len(c))] if isinstance(c,list) else c),255)
    return a
rows=[json.loads(l) for l in open('data/dataset.jsonl') if '"synthetic": true' not in l]; g=max(r['group'] for r in rows)+1; out=pathlib.Path('data/images/synthetic'); out.mkdir(parents=True,exist_ok=True); n=0
def add(fn,a,name,cat,pur,cols,part,why,recipe,gid):
    global n; Image.fromarray(a).save(out/fn); n+=1
    cap=[name,f'minecraft item texture, {name}',f'{name}, {cat}, {pur}',f'{name}, shown with {part}, because {why}']
    rows.append(dict(file='images/synthetic/'+fn,size=16,kind='item',tile=False,group=gid,weight=.35,name=name,category=cat,purpose=pur,materials=[],recipe=recipe,parts=[dict(part=part,in_recipe=False if recipe else None,why=why)],colors=cols,lore=[],captions=cap,mod='original synthetic art',authors=['project'],license='CC0-1.0',source='synth.py',original_path='',vanilla_similarity=None,synthetic=True))
rng=np.random.default_rng(0)
for f,c in SD.items():
    add('seedbag_'+f.replace(' ','_')+'.png',draw(BAG,{**C,'S':sh(c,.7),'T':c},rng),f'bag of {f} seeds','seeds','planted to grow a new plant',[],'a tied cloth bag marked with the seed colour','loose seeds are tiny, so the bag makes them easy to recognise',f'made from {f}',g)
open('data/dataset.jsonl','w').write('\n'.join(map(json.dumps,rows))); print('synthetic',n,'total',len(rows))
