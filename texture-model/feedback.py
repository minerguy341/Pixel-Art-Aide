"""Your scores and notes on generated textures. Everything is in feedback/: ratings.jsonl (one line per scored texture) and images/.
Textures scored 4 or 5 for both shape and colour can be added to training: python train.py --init runs/v1/best.pt --feedback feedback --out runs/v1-tuned --steps 2000 --lr 5e-5"""
import base64,hashlib,io,json,pathlib,time
from PIL import Image
GOOD=4; COPY=.9  # early ratings have a similarity instead of the copy check's answer
def key(im,prompt): return hashlib.sha1(im.convert('RGBA').tobytes()+prompt.strip().lower().encode()).hexdigest()[:16]
def read(root='feedback'):
    """{id: row}; the last line for a texture wins, so scoring it again replaces the old score"""
    f=pathlib.Path(root,'ratings.jsonl')
    return {r['id']:{'shape':r['score'],'color':r['score'],**r} for r in map(json.loads,f.read_text(encoding='utf-8').splitlines())} if f.exists() else {}  # early ratings had one score: it counts for both
def usable(r): return r['score']>=GOOD and not(r['copy'] if 'copy' in r else r['sim']>COPY) and not r['bucket']  # no near-copies, no Mojang pixels
def save(q,root='feedback'):
    im=Image.open(io.BytesIO(base64.b64decode(q['png'].split(',',1)[1]))).convert('RGBA'); shape,color=(int(q.get(k) or 0) for k in('shape','color')); prompt=str(q['prompt']).strip()[:400]
    if im.size not in((16,16),(32,32),(64,64)) or not(0<=shape<=5 and 0<=color<=5 and shape+color) or not prompt: raise ValueError('bad rating')
    i=key(im,prompt); f=pathlib.Path(root,'images',i+'.png'); f.parent.mkdir(parents=True,exist_ok=True); im.save(f)
    r=dict(id=i,file=f'images/{i}.png',size=im.size[0],kind='block' if q['type']=='block' else 'item',prompt=prompt,shape=shape,color=color,score=min(shape,color),shows=str(q.get('shows','')).strip()[:300],comment=str(q.get('comment','')).strip()[:1000],
        copy=bool(q.get('copy')),near=str(q['near'])[:200],bucket=bool(q.get('bucket')),seed=int(q['seed']),cfg=float(q['cfg']),palette=int(q['palette']) if q.get('palette') else 'auto',colors=[str(c)[:7] for c in q.get('colors',[])][:64],only=bool(q.get('only')),model=str(q.get('model','')),time=time.strftime('%Y-%m-%d %H:%M:%S'))
    with open(pathlib.Path(root,'ratings.jsonl'),'a',encoding='utf-8') as h: h.write(json.dumps(r,ensure_ascii=False)+'\n')
    return r
def counts(root='feedback'): R=read(root).values(); return dict(scored=len(R),good=sum(map(usable,R)))
def rows(root,sizes):
    """good textures in the training-data format. 'Shows' goes into a second caption: the plain prompt can still give any version, the longer one asks for this version."""
    return [dict(file=r['file'],size=r['size'],kind=r['kind'],tile=r['kind']=='block',group=-1,synthetic=True,feedback=True,weight=2. if r['score']==5 else 1.,name=r['prompt'],category=None,materials=[],colors=[],
        captions=[r['prompt']]+[f"{r['prompt']}, {r['shows']}"]*2*bool(r['shows'])) for r in read(root).values() if usable(r) and r['size'] in sizes]
