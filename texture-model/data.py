"""Dataset loading + frozen CLIP text embeddings (cached on disk so CLIP never takes training memory)."""
import json,numpy as np,torch,materials,symmetry
from PIL import Image
CLIP='openai/clip-vit-large-patch14'
class Text:
    def __init__(s,dev):
        from transformers import CLIPTokenizer,CLIPTextModel
        s.t=CLIPTokenizer.from_pretrained(CLIP); s.m=CLIPTextModel.from_pretrained(CLIP).eval().to(dev); s.d=dev
    @torch.no_grad()
    def __call__(s,L):
        b=s.t(L,padding=True,truncation=True,max_length=77,return_tensors='pt').to(s.d); return s.m(**b).last_hidden_state,b.attention_mask.bool()
def generic(r):
    """captions without the texture's own name, so many different textures share one prompt and the model learns variety"""
    c=r['category']; k='seamless block' if r['tile'] else r['kind']; m=' '.join(r['materials'][:1]); col=(r['colors'] or [''])[0]; G=[f'minecraft {k} texture']
    if c: G+=[c]+[f'{col} {c}']*bool(col)+[f'{m} {c}']*bool(m)
    elif col: G+=[f'{col} {k}']
    return G
def held(r):
    """never practised on: test pictures, and one mod group in twenty that measures the error on unseen art"""
    return bool(r.get('holdout') or r['group']%20==7 and not r.get('synthetic'))
def load(root='data',sizes=(16,),dev='cpu',limit=None,rows=None):
    R=rows if rows is not None else [r for r in map(json.loads,open(f'{root}/dataset.jsonl')) if r['size'] in sizes]
    if limit: R=[r for i,r in enumerate(R) if i%max(1,len(R)//limit)==0][:limit]
    X=[]; P=np.load(f'{root}/pixels.npz')['px'] if R and 'pixels' in R[0] else None   # atlas.py keeps all its pictures in one file
    for r in R:
        a=np.array(P[r['pixels']] if P is not None else Image.open(f"{root}/{r['file']}").convert('RGBA')); r['symmetry']=symmetry.words(a) if r['kind']=='item' and not r['tile'] else None; a=a.astype(np.float32)/127.5-1; a[a[...,3]<-.9,:3]=0; X.append(torch.from_numpy(a).permute(2,0,1))
    for r in R:
        if r.get('plain'): r['captions']+=[f"{r['name']}, {r['symmetry']}"]*bool(r['symmetry']); r['nc']=len(r['captions']); r['captions']+=[r['name']]; continue   # its own captions only, and never the general 'minecraft item texture'
        d=materials.describe(r); w=r['symmetry']; c=r['captions']+d[:len(d)//2]+[f"{r['name']}, {w}"]*bool(w); r['nc']=len(c); r['captions']=c+generic(r)+d[len(d)//2:]+[f'minecraft item texture, {w}']*bool(w)  # with the name first, then without it
    L=[c for r in R for c in r['captions']]; f=f'{root}/text_cache.pt'  # one entry per distinct caption, so new textures only cost their new captions
    try: T=torch.load(f)
    except FileNotFoundError: T={}
    new=sorted(set(L)-set(T),key=len)
    if new:
        print('encoding',len(new),'new captions',flush=True); enc=Text(dev)
        for i in range(0,len(new),64):
            h,m=enc(new[i:i+64]); T.update((c,a[b].half().cpu().clone()) for c,a,b in zip(new[i:i+64],h,m))
            if i//64%600==599: torch.save(T,f)
        torch.save(T,f)
    E=[T[c] for c in L]
    n=0
    for r in R: r['cap']=range(n,n+r['nc']); r['gen']=range(n+r['nc'],n+len(r['captions'])); n+=len(r['captions'])
    return R,X,E
def pad(L):
    n=max(map(len,L)); c=torch.zeros(len(L),n,L[0].shape[1]); m=torch.zeros(len(L),n,dtype=torch.bool)
    for i,e in enumerate(L): c[i,:len(e)]=e.float(); m[i,:len(e)]=True
    return c,m
