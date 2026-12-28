"""Add the structured stone and log textures (blocks_stone.py, blocks_wood.py) to the dataset. Run after synth2.py; safe to re-run.
usage: python blocks.py [--check REFS.npz]    --check drops anything too close to the art in REFS (see too_close.py)
Replaces synth2's plain noise version of every material drawn here, and holds some out so validation can see natural blocks."""
import collections,json,pathlib,sys
import numpy as np
from PIL import Image
HELD={'willow','pink marble','gray granite'}  # whole materials never trained on: does the model carry the idea over?
SRC='blocks.py'; OUT=pathlib.Path('data/images/synthetic3')
def rows(T,g0):
    seen=collections.Counter(); gid={}
    for t in T:
        n=t['name']; v=seen[n]; seen[n]+=1; wood='face' in t; m=t['material']; stone=not wood; part=t['part']; why=t.get('why')
        cat='log' if wood else 'stone'; pur='tree trunk block' if wood else 'natural terrain and building block'
        C=[n,f'minecraft seamless block texture, {n}',f'{n}, {cat}, {pur}',f'{n}, shown with {part}'+(f', because {why}' if why else '')]
        if wood: C+=[{'bark':f'{m} bark, side of a {m} tree trunk','core':f'{m} log core, cut end with growth rings','stripped':f'{m} log with the bark removed, smooth {m} wood','stripped core':f'cut end of a stripped {m} log, growth rings'}[t['face']]]
        else: C+=[f'{t["colour"]} {m} rock' if t.get('colour') else f'{m} rock']
        yield dict(file=f"images/synthetic3/{n.replace(', ','_').replace(' ','_')}_{v}.png",size=16,kind='block',tile=bool(t['tile']),group=g0+gid.setdefault((n,v),len(gid)),weight=2.5,name=n,category=cat,purpose=pur,materials=[m],recipe=None,parts=[dict(part=part,in_recipe=None,why=why)],colors=[t['colour']] if t.get('colour') else [],lore=[],captions=C,mod='original synthetic art',authors=['project'],license='CC0-1.0',source=SRC,original_path='',vanilla_similarity=None,synthetic=True,holdout=v%6==5 or m in HELD or n in HELD),np.asarray(t['px'],np.uint8)
if __name__=='__main__':
    import blocks_stone,blocks_wood
    T=list(blocks_stone.textures())+list(blocks_wood.textures()); mats={t['material'] for t in T if 'face' not in t}
    old=[json.loads(l) for l in open('data/dataset.jsonl')]; old=[r for r in old if r['source']!=SRC]
    drop=[r for r in old if r['source']=='synth2.py' and r['category']=='building block' and r['materials'] and r['materials'][0] in mats and not any(k in r['name'] for k in('brick','tile','cobble','chiseled'))]
    keep=[r for r in old if r not in drop]; R=None; bad=[]
    if '--check' in sys.argv: from too_close import Refs; R=Refs(sys.argv[sys.argv.index('--check')+1])
    OUT.mkdir(parents=True,exist_ok=True); [f.unlink() for f in OUT.glob('*.png')]; new=[]
    for r,a in rows(T,max(r['group'] for r in keep)+1):
        assert a.shape==(16,16,3),(r['name'],a.shape)
        if R:
            m,mn,e,en=R.score(a); r['vanilla_similarity']=round(m,3)
            if R.bad(a): bad.append((r['name'],round(m,2),mn,round(e,2))); continue
        Image.fromarray(a).convert('RGBA').save('data/'+r['file']); new.append(r)
    for r in drop: pathlib.Path('data',r['file']).unlink(missing_ok=True)
    open('data/dataset.jsonl','w').write('\n'.join(map(json.dumps,keep+new))+'\n')
    print('replaced',[r['name'] for r in drop]); print('dropped as too close',len(bad),bad[:10]); print('added',len(new),'held out',sum(r['holdout'] for r in new),'total',len(keep)+len(new))
