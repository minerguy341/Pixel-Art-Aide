"""Decide keep/reject for each scored texture. usage: filter.py SIM.pkl KEPT.pkl"""
import pickle,sys,re,collections,json
import numpy as np
SIM,COPY=.80,.30
BRAND=re.compile(r'pok[eé]|cobblemon|mario|zelda|kirby|sonic|starwars|star_wars|lightsaber|disney|coca|pepsi|playtime|naruto|marvel',re.I)
FACE=re.compile(r'(cube|orientable|leaves|template_glazed|slab|stairs|carpet|tinted_cube|column|path|farmland)')
SPRITE=re.compile(r'(door|cross|crop|thin_block|ladder|rail|torch|lantern|vine|trapdoor)')
def why(r):
    a=r['px'][...,3]>40; cov=a.mean(); base=r['rel'].split('/')[-1]
    if r['mod']=='eating-animation': return 'vanilla food edits'
    if r['mod']=='tinkers-construct' and r['rel'].startswith('item/cast/'): return 'casting mould'   # a gold plate with a hole, named after the part it makes: taught the model that an ingot is a plate with a hole
    if r['copy']>=COPY: return 'copies vanilla pixels'
    if r['sim']>=SIM: return 'recolour/near match of vanilla'
    if BRAND.search(r['rel']+' '+(r['title'] or '')): return 'brand name'
    if cov<.06: return 'nearly empty'
    o=r['px'][a][:,:3]
    if len(np.unique(o,axis=0))<3: return 'flat colour'
    if re.fullmatch(r'[udlr]{1,4}|blank|none|empty',base) or '/models/' in r['rel']: return 'connected-texture piece'
    if re.search(r'(overlay|_emissive|_glow|_mask|particle|debug|missing)',base): return 'overlay/helper layer'
    if re.search(r'(pulling|standby|_loaded|casting|_blocking|_throwing)',base) and r['mod']=='spartan-weaponry': return 'animation frame'
    if r['kind']=='item' and r['use'] and not any(len(u['layers'])<=1 for u in r['use']) and r['use'][0]['slot']!='layer0': return 'partial item layer'
    if r['kind']=='block':
        roots=' '.join(str(u['root'])+' '+str(u['parent']) for u in r['use'])
        ok=SPRITE.search(roots+' '+base)
        if cov<.9 and not ok and not FACE.search(roots): return 'model part sheet'
        r['tile']=bool(cov>.97 and not re.search(r'door|cross|crop',roots+base) )
        if r['tile']:
            g=r['px'][...,:3].astype(float); seam=(abs(g[:,0]-g[:,-1]).mean()+abs(g[0]-g[-1]).mean())/2; ins=(abs(np.diff(g,axis=0)).mean()+abs(np.diff(g,axis=1)).mean())/2
            r['tile']=bool(seam<=1.6*ins+4 or re.search(r'brick|plank|tiles|paving|cobble|flagstone|basket_weave|herringbone',base))  # joints at the edge look like a seam but are not
    else: r['tile']=False
    return None
def norm(r):
    p=r['px'].astype(float);m=p[...,3]>40;l=p[...,:3]@[.299,.587,.114]; 
    v=np.zeros_like(l); x=l[m]-l[m].mean(); v[m]=x/(np.sqrt((x**2).sum())+1e-6); return m.tobytes(),v.ravel()
if __name__=='__main__':
    R=pickle.load(open(sys.argv[1],'rb')); seen=set();K=[];rej=collections.Counter();log=[]
    for r in sorted(R,key=lambda r:(r['mod'],r['rel'])):
        w=why(r)
        if not w and r['md5'] in seen: w='exact duplicate'
        if w: rej[w]+=1; log.append(dict(mod=r['mod'],texture=r['rel'],reason=w,sim=round(r['sim'],3),copy=round(r['copy'],3))); continue
        seen.add(r['md5']); K.append(r)
    g={}  # recolour groups: same silhouette + shading
    n=0
    for r in K:
        k,v=norm(r); k=(r['size'],k)
        for gid,u in g.get(k,[]):
            if u@v>.93: r['group']=gid;break
        else: r['group']=n; g.setdefault(k,[]).append((n,v)); n+=1
    pickle.dump(K,open(sys.argv[2],'wb')); json.dump(log,open('data/rejected.json','w'),indent=0)
    print('kept',len(K),'groups',n,collections.Counter((r['kind'],r['size']) for r in K)); print('tileable',sum(r['tile'] for r in K)); print(rej.most_common())
