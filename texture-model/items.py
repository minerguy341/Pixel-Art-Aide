"""Add the hand-placed item icons (items_misc.py) to the dataset. Run after blocks.py and before mcstyle.py; safe to re-run.
usage: python items.py [--check REFS.npz]    --check drops any icon too close to the art in REFS (see too_close.py)"""
import collections,json,pathlib,re,sys
import numpy as np
from PIL import Image
ART=['items_misc']; SRC='items.py'; OUT=pathlib.Path('data/images/synthetic4')
# never trained on: the prompts we test with, and a few colour and content mixes seen only in other combinations
HELD={'cheese wheel','old map','bowl of mushroom stew','cooked shrimp','potion bottle filled with green liquid','green crystal cluster','blue spell book with a red gem','wooden staff with a purple gem','red tulip',
 'spool of blue thread','yellow pear','jar of strawberry jam','slice of blueberry pie','white daisy','folded green cloth','purple cloth bag'}
# data.py also trains on "material + category", so a lime must not be filed under "orange" (same trap as in blocks.py)
CAT={'lime':'lime','grapefruit':'grapefruit','peach':'peach','parsnips':'parsnip','magic orb':'magic orb','spring onion':'spring onion','slice of orange':'orange','sandwich in a round bun':'burger','burger':'burger','goldfish':'goldfish','mutton':'leg of meat','turkey leg':'leg of meat','leather satchel':'bag','bag':'bag','sack':'bag','clay jar':'clay jar','paper lantern':'paper lantern','vial':'glass vial','flask':'round flask','pelt':'pelt','roll of':'roll'}
def rows(T,g0):
    seen=collections.Counter()
    for i,t in enumerate(T):
        n=t['name'].replace('emerald-cut','oval-cut'); v=seen[n]; seen[n]+=1; m='rock' if t['material']=='stone' else t['material']; part=t['part']; why=t['why']
        cat=next((c for k,c in CAT.items() if re.search(rf'\b{k}\b',n)),t['cat'])
        yield dict(file=f"images/synthetic4/{n.replace(' ','_')}_{v}.png",size=16,kind='item',tile=False,group=g0+i,weight=1.,name=n,category=cat,purpose=t['pur'],materials=[m],recipe=None,parts=[dict(part=part,in_recipe=None,why=why)],colors=[],lore=[],
            captions=[n,f'minecraft item texture, {n}',f'{n}, {cat}, {t["pur"]}',f'{n}, shown with {part}, because {why}'],mod='original synthetic art',authors=['project'],license='CC0-1.0',source=SRC,original_path='',vanilla_similarity=0.,synthetic=True,**({'holdout':True} if n in HELD else {})),t['px']
if __name__=='__main__':
    import importlib
    T=[t for m in ART for t in importlib.import_module(m).textures()]; keep=[r for r in map(json.loads,open('data/dataset.jsonl')) if r['source']!=SRC]; R=None; new=[]; bad=[]
    if '--check' in sys.argv: from too_close import Refs,flat; R=Refs(sys.argv[sys.argv.index('--check')+1])
    OUT.mkdir(parents=True,exist_ok=True); [f.unlink() for f in OUT.glob('*.png')]
    for r,a in rows(T,max(r['group'] for r in keep)+1):
        assert a.shape==(16,16,4),(r['name'],a.shape); im=Image.fromarray(a)
        if R:
            k=a[...,3]>=128; m,mn,e,en=R.score(flat(im),k); r['vanilla_similarity']=round(m,3)
            if R.bad(flat(im),k): bad.append((r['name'],round(m,2),mn,round(e,2))); continue
        im.save('data/'+r['file']); new.append(r)
    assert HELD<={r['name'] for r in new},HELD-{r['name'] for r in new}
    open('data/dataset.jsonl','w').write('\n'.join(map(json.dumps,keep+new))+'\n'); print('dropped as too close',len(bad),bad[:10]); print('added',len(new),'held out',sum(r.get('holdout',False) for r in new),'total',len(keep)+len(new))
