"""python generate.py "mossy obsidian bricks" --size 16 --type block --count 8 [--pack my_pack]"""
import argparse,json,pathlib,re,time,numpy as np,torch
from PIL import Image
from model import UNet,sample; from data import Text; from post import finish,grid; from copycheck import Practice,words; import bucket
class Gen:
    def __init__(s,ckpt='runs/v1/best.pt',root='data'):
        s.d='cuda' if torch.cuda.is_available() else 'cpu'; c=torch.load(ckpt,map_location=s.d); s.n=UNet(**c['cfg']).to(s.d).eval(); s.n.load_state_dict(c['ema']); s.t=Text(s.d); s.root=root; s.ref={}
    def __call__(s,prompt,size=16,type='item',count=8,seed=0,cfg=3.,steps=30,palette='auto'):
        f=bucket.fluid(prompt)
        if f is not None:
            if size!=16: raise ValueError("Buckets are 16x16 only, because Mojang's bucket is")
            if not f: return [bucket.mark(Image.fromarray(bucket.art()[0]))]
            bucket.art(); return [bucket.fill(x,f) for x in s(f'{f} still fluid',16,'block',count,seed,cfg,steps,palette)]
        h,m=s.t([prompt]); return [finish(x,palette,type) for x in sample(s.n,h.expand(count,-1,-1),m.expand(count,-1),size,torch.full((count,),type=='block',device=s.d),steps,cfg,seed).cpu()]
    def closest(s,im,block=False,name=''):
        """the practice picture most like this one, see copycheck.py. None for a bucket: that is Mojang's bucket and generated fluid"""
        if im.info.get('bucket'): return None
        k=im.size[0]
        if k not in s.ref: s.ref[k]=Practice(s.root,k)
        return s.ref[k].closest(im,block,name)
def slug(s): return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')[:60] or 'texture'
def tiled(im,n=3): w=im.size[0]; o=Image.new('RGBA',(w*n,w*n)); [o.paste(im,(x*w,y*w)) for x in range(n) for y in range(n)]; return o
def pack(folder,files,min_format=34,max_format=1000):
    """files: {'block/stone': image}. Names must match the game's own texture names to replace them."""
    f=pathlib.Path(folder); (f/'assets/minecraft/textures').mkdir(parents=True,exist_ok=True)
    (f/'pack.mcmeta').write_text(json.dumps({'pack':{'description':'AI generated textures','pack_format':min_format,'min_format':min_format,'max_format':max_format,'supported_formats':[min_format,max_format]}},indent=1))
    for n,im in files.items(): p=f/'assets/minecraft/textures'/(n+'.png'); p.parent.mkdir(parents=True,exist_ok=True); im.save(p)
if __name__=='__main__':
    p=argparse.ArgumentParser(); A=p.add_argument; A('prompt');A('--size',type=int,default=16,choices=[16,32,64]);A('--type',default='item',choices=['item','block']);A('--count',type=int,default=8);A('--seed',type=int,default=0);A('--cfg',type=float,default=3.);A('--steps',type=int,default=30);A('--palette',type=lambda v:v if v=='auto' else int(v),default='auto',help='auto = few colours and few stray pixels, like Minecraft; or a number of colours; 0 = all');A('--ckpt',default='runs/v1/best.pt');A('--out',default='outputs');A('--pack',help='also write result 0 into this resource pack folder');A('--replace',help='game texture to replace, e.g. block/stone')
    a=p.parse_args(); g=Gen(a.ckpt); t=time.time(); L=g(a.prompt,a.size,a.type,a.count,a.seed,a.cfg,a.steps,a.palette); print(f'{time.time()-t:.1f}s'); o=pathlib.Path(a.out); o.mkdir(exist_ok=True)
    for i,im in enumerate(L):
        f=o/f'{slug(a.prompt)}_{a.size}_{a.seed+i}.png'; im.save(f); r=g.closest(im,a.type=='block',a.prompt); print(f,*([f"{words(r)[0]}: {r['row']['name']} ({r['row']['mod']}) | {words(r)[1]}"] if r else ["Mojang's bucket + generated fluid"]))
    grid([tiled(x) for x in L] if a.type=='block' and not L[0].info.get('bucket') else L,4,o/f'{slug(a.prompt)}_sheet.png',196)
    if a.pack: pack(a.pack,{a.replace or f'{"item" if L[0].info.get("bucket") else a.type}/{slug(a.prompt)}':L[0]}); print('pack written to',a.pack)
