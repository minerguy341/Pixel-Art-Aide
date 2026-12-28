"""Pull textures + facts out of the mod jars. usage: extract.py JARDIR OUT.pkl"""
import sys,json,re,io,zipfile,pathlib,collections,pickle,hashlib
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS=5_000_000
TEX=re.compile(r'^assets/([^/]+)/textures/((blocks?|items?)/.*)\.png$')
def J(b):
    try: return json.loads(b.decode('utf-8-sig'))
    except Exception: return None
def rid(s,ns='minecraft'): return s if ':' in s else ns+':'+s
def ings(x,out):
    """collect ingredient ids / #tags from any recipe layout"""
    if isinstance(x,str):
        if re.fullmatch(r'#?[a-z0-9_.\-]+:[a-z0-9_./\-]+',x): out.append(x)
    elif isinstance(x,list):
        if x: ings(x[0],out) if all(isinstance(i,(dict,str)) for i in x) and len(x)>1 and getattr(ings,'alt',False) else [ings(i,out) for i in x]
    elif isinstance(x,dict):
        if isinstance(x.get('item'),str): out.append(rid(x['item']))
        elif isinstance(x.get('tag'),str): out.append('#'+rid(x['tag']))
        elif isinstance(x.get('id'),str): out.append(rid(x['id']))
        elif isinstance(x.get('fluid'),str): out.append('~'+rid(x['fluid']))
        elif isinstance(x.get('ingredient'),(dict,str,list)): ings(x['ingredient'],out)
def result(d):
    r=[]
    for k in('result','results','output'):
        t=[];v=d.get(k); v=v if isinstance(v,list) else [v]
        for i in v:
            if isinstance(i,dict) and isinstance(i.get('item'),dict): i=i['item']
            ings(i,t)
        r+=t
    return [x for x in r if x[0] not in '#~']
def jar(path):
    z=zipfile.ZipFile(path); names=z.namelist(); slug=path.stem
    lang={};models={};rec=collections.defaultdict(list);tags=collections.defaultdict(set)
    for n in names:
        if re.match(r'^assets/[^/]+/lang/en_us\.json$',n): lang.update({k:v for k,v in (J(z.read(n)) or {}).items() if isinstance(v,str)})
        elif m:=re.match(r'^assets/([^/]+)/models/(.*)\.json$',n):
            d=J(z.read(n))
            if isinstance(d,dict): models[m[1]+':'+m[2]]=d
        elif m:=re.match(r'^data/([^/]+)/recipes?/(.*)\.json$',n):
            d=J(z.read(n))
            if not isinstance(d,dict): continue
            i=[]
            for k in('key','ingredients','ingredient','input','inputs','base','addition','template','item_input','main_input','itemInput','mainInput'):
                v=d.get(k)
                if k=='key' and isinstance(v,dict): v=list(v.values())
                if v is not None: ings(v,i)
            c=[];ings(d.get('container'),c) if d.get('container') else None
            ty=str(d.get('type','')).split(':')[-1]
            for r in result(d): rec[r].append(dict(type=ty,ing=sorted(set(i)),container=c,id=m[2]))
        elif m:=re.match(r'^data/([^/]+)/tags/(items?|blocks?)/(.*)\.json$',n):
            for v in (J(z.read(n)) or {}).get('values',[]):
                v=v.get('id') if isinstance(v,dict) else v
                if isinstance(v,str) and v[0]!='#': tags[rid(v)].add(m[1]+':'+m[3])
    use=collections.defaultdict(list)
    def resolve(mid,depth=0):
        """merged textures, chain of parents, has custom elements"""
        d=models.get(mid)
        if d is None or depth>8: return {},[mid],False
        t,ch,el=resolve(rid(d['parent']),depth+1) if isinstance(d.get('parent'),str) else ({},[],False)
        t={**t,**{k:(v if isinstance(v,str) else v.get('sprite','') if isinstance(v,dict) else '') for k,v in (d.get('textures') or {}).items()}}
        return t,[mid]+ch,el or bool(d.get('elements'))
    for mid in models:
        t,ch,el=resolve(mid)
        d=models[mid]
        for k,v in t.items():
            h=0
            while v.startswith('#') and h<6: v=t.get(v[1:],'');h+=1
            if v and v[0]!='#': use[rid(v)].append(dict(model=mid,slot=k,parent=ch[1] if len(ch)>1 else None,root=ch[-1],elements=el,layers=[rid(x) for kk,x in sorted(t.items()) if kk.startswith('layer') and x and x[0]!='#'],loader=str(d.get('loader','')),fluid=d.get('fluid')))
    out=[]
    for n in names:
        m=TEX.match(n)
        if not m or m[1]=='minecraft': continue
        try: im=Image.open(io.BytesIO(z.read(n))).convert('RGBA')
        except Exception: continue
        w,h=im.size; frames=1
        if w not in(16,32,64) or h%w: continue
        if h>w:
            if n+'.mcmeta' not in names: continue
            frames=h//w
        a=np.array(im.crop((0,0,w,w))); a[a[...,3]==0]=0
        if not a[...,3].any(): continue
        ns,rel=m[1],m[2]; kind='item' if rel.startswith('item') else 'block'
        u=use.get(ns+':'+rel,[])
        ids=[ns+':'+rel.split('/')[-1]]+[re.sub(r':(item|block)s?/',':',x['model']) for x in u]
        ids=list(dict.fromkeys(ids)); title=None;iid=ids[0]
        for i in ids:
            a1,b1=i.split(':',1)
            for t in('item','block'):
                title=lang.get(f"{t}.{a1}.{b1.replace('/','.')}")
                if title: iid=i;break
            if title: break
        a1,b1=iid.split(':',1); b1=b1.replace('/','.')
        desc=[v for k,v in lang.items() if re.match(rf'^(item|block|tooltip|{a1})?\.?.*{re.escape(a1)}\.{re.escape(b1)}\.(desc|tooltip|description|lore|info)',k)][:2]
        out.append(dict(mod=slug,path=n,ns=ns,rel=rel,kind=kind,size=w,frames=frames,px=a,title=title,item=iid,desc=desc,use=u[:12],recipes=rec.get(iid,[])[:4],tags=sorted(tags.get(iid,[])),md5=hashlib.md5(a.tobytes()).hexdigest()))
    return out
if __name__=='__main__':
    P=[p for p in sorted(pathlib.Path(sys.argv[1]).glob('*.jar')) if p.stem not in('dynamic-trees-quark','dynamic-trees-biomes-o-plenty')]
    with ProcessPoolExecutor(4) as ex: R=[x for r in ex.map(jar,P) for x in r]
    pickle.dump(R,open(sys.argv[2],'wb'))
    c=collections.Counter
    print(len(R),c((r['kind'],r['size']) for r in R)); print('titled',sum(bool(r['title']) for r in R),'recipes',sum(bool(r['recipes']) for r in R),'desc',sum(bool(r['desc']) for r in R),'model use',sum(bool(r['use']) for r in R))
