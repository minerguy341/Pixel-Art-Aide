"""python generate.py "mossy obsidian bricks" --size 16 --type block --count 8 [--pack my_pack]"""
import argparse,json,pathlib,re,time,numpy as np,torch
from PIL import Image
from model import UNet,sample; from data import Text; from post import finish,grid,colours; import bucket
class Gen:
    def __init__(s,ckpt='runs/v1/best.pt',root='data',text=None):
        s.d='cuda' if torch.cuda.is_available() else 'cpu'; c=torch.load(ckpt,map_location=s.d); s.n=UNet(**c['cfg']).to(s.d).eval(); s.n.load_state_dict(c['ema']); s.t=text or Text(s.d); s.root=root; s.ref={}
    def __call__(s,prompt,size=16,type='item',count=8,seed=0,cfg=3.,steps=30,palette=14,mine=(),only=False):
        """mine: [(r,g,b)] colours to use; only=True: use nothing else, otherwise the model adds more up to `palette`"""
        p=bucket.parse(prompt)
        if p:
            k,f=p
            if size!=16: raise ValueError(f"A {k} is 16x16 only, because Mojang's texture is")
            if not f: return [bucket.empty(k)]
            rc=(lambda c:colours(c,palette,mine,only)) if mine else None; bucket.art(bucket.ITEM[k]) if k in bucket.ITEM else bucket.art()
            return [bucket.fill_item(x,k,rc) if k in bucket.ITEM else bucket.fill(x,f,rc) for x in s(f'{f} still fluid',16,'block',count,seed,cfg,steps,palette,mine,only)]
        h,m=s.t([prompt]); return [finish(x,palette,mine,only) for x in sample(s.n,h.expand(count,-1,-1),m.expand(count,-1),size,torch.full((count,),type=='block',device=s.d),steps,cfg,seed).cpu()]
    def nearest(s,im):
        """closest training texture: (similarity 0..1, row). Above ~.9 means it is probably a copy."""
        if im.info.get('bucket'): return 0.,dict(name=f"not from training: Mojang's {im.info['bucket']} + generated fluid",mod='your game file')
        k=im.size[0]
        if k not in s.ref:
            R=[r for r in map(json.loads,open(f'{s.root}/dataset.jsonl')) if r['size']==k and pathlib.Path(s.root,r['file']).exists()]; s.ref[k]=(R,np.stack([s.vec(Image.open(f"{s.root}/{r['file']}")) for r in R]))
        R,V=s.ref[k]; d=np.abs(V-s.vec(im)).mean(1); i=d.argmin(); return float(max(0,1-d[i]*4)),R[i]
    @staticmethod
    def vec(im): a=np.asarray(im.convert('RGBA')).astype(np.float32)/255; return (a[...,:]*np.concatenate([a[...,3:]]*3+[np.ones_like(a[...,3:])],-1)).ravel()
def hexes(L):
    """['#ff8800', ...] -> [(255,136,0), ...]"""
    if len(L)>64 or not all(re.fullmatch('#?[0-9a-fA-F]{6}',c) for c in L): raise ValueError('Colours must be codes like #ff8800, 64 at most')
    return list(dict.fromkeys(tuple(bytes.fromhex(c.lstrip('#'))) for c in L))
def slug(s): return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')[:60] or 'texture'
def tiled(im,n=3): w=im.size[0]; o=Image.new('RGBA',(w*n,w*n)); [o.paste(im,(x*w,y*w)) for x in range(n) for y in range(n)]; return o
def pack(folder,files,min_format=34,max_format=1000):
    """files: {'block/stone': image}. Names must match the game's own texture names to replace them."""
    f=pathlib.Path(folder); (f/'assets/minecraft/textures').mkdir(parents=True,exist_ok=True)
    (f/'pack.mcmeta').write_text(json.dumps({'pack':{'description':'AI generated textures','pack_format':min_format,'min_format':min_format,'max_format':max_format,'supported_formats':[min_format,max_format]}},indent=1))
    for n,im in files.items(): p=f/'assets/minecraft/textures'/(n+'.png'); p.parent.mkdir(parents=True,exist_ok=True); im.save(p)
if __name__=='__main__':
    p=argparse.ArgumentParser(); A=p.add_argument; A('prompt');A('--size',type=int,default=16,choices=[16,32,64]);A('--type',default='item',choices=['item','block']);A('--count',type=int,default=8);A('--seed',type=int,default=0);A('--cfg',type=float,default=3.);A('--steps',type=int,default=30);A('--palette',type=int,default=14);A('--colors',nargs='+',default=[],help='colours to use, e.g. ff8800 331100');A('--only-colors',action='store_true',help='use nothing but --colors');A('--ckpt',default='runs/v1/best.pt');A('--out',default='outputs');A('--pack',help='also write result 0 into this resource pack folder');A('--replace',help='game texture to replace, e.g. block/stone')
    a=p.parse_args(); g=Gen(a.ckpt); t=time.time(); L=g(a.prompt,a.size,a.type,a.count,a.seed,a.cfg,a.steps,a.palette,hexes(a.colors),a.only_colors); print(f'{time.time()-t:.1f}s'); o=pathlib.Path(a.out); o.mkdir(exist_ok=True)
    for i,im in enumerate(L):
        f=o/f'{slug(a.prompt)}_{a.size}_{a.seed+i}.png'; im.save(f); q,r=g.nearest(im); print(f,f"closest training texture {q:.2f}: {r['name']} ({r['mod']})"+('  <-- probably a copy' if q>.9 else ''))
    grid([tiled(x) for x in L] if a.type=='block' and not L[0].info.get('bucket') else L,4,o/f'{slug(a.prompt)}_sheet.png',196)
    if a.pack: pack(a.pack,{a.replace or f'{"item" if L[0].info.get("bucket") else a.type}/{slug(a.prompt)}':L[0]}); print('pack written to',a.pack)
