"""Original CC0 block textures for materials the mods barely cover (leather, glass, woven cloth, metal plates, crystal), each in many colours,
so the model can tell a material by its pattern and not by its colour. python synth3.py [preview.png]   (adds to data/, safe to re-run; run after synth2.py)"""
import json,pathlib,sys,zlib
import numpy as np
from PIL import Image
COL={'red':(178,40,42),'orange':(214,116,38),'yellow':(220,186,58),'lime':(122,184,48),'green':(56,116,52),'cyan':(38,140,148),'light blue':(96,162,212),'blue':(48,72,164),'purple':(116,52,158),'pink':(222,136,166),'brown':(112,72,44),'black':(38,38,44),'gray':(108,112,116),'white':(216,218,220)}
Y,X=np.mgrid[:16,:16]
def soft(rng,n=2):
    """smooth noise that wraps around, 0..1"""
    a=rng.random((16,16))
    for _ in range(n): a=(a+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/5
    return (a-a.min())/np.ptp(a)
def bevel(): v=np.full((16,16),3.); v[0]=v[:,0]=5; v[-1]=v[:,-1]=1; v[0,-1]=v[-1,0]=3; return v
# each returns shade steps 0 (darkest) .. 6 (lightest); -1 = see-through
def glass(r):
    v=np.full((16,16),3.); v[[0,-1]]=5; v[:,[0,-1]]=5; k=r.integers(9,13); d=X+Y; v[(d==k)&(X>1)&(Y>1)]=6; v[(d==k+1)&(X>2)&(Y>2)]=5; v[(d==k+7)&(X<14)&(Y<14)]=6; return v
def clear(r): v=glass(r); v[v==3]=-1; return v
def leather(r): a=soft(r,3); b=soft(r,1); v=2+2*a; v[np.abs(b-.5)<.045]=1; return np.round(v)
def stitched(r): v=leather(r); v[[1,14]]=1; v[:,[1,14]]=1; v[[1,14],1::3]=5; v[1::3,[1]]=5; v[1::3,[14]]=5; return v
def woven(r): p=r.integers(2); v=np.where((X//2+Y//2+p)%2,np.where(Y%2,2,4),np.where(X%2,2,3)).astype(float); v[r.random((16,16))<.06]+=1; return v
def canvas(r): v=np.where(Y%2,3.,2.)+np.where((X+Y)%4==0,1,0); v[r.random((16,16))<.08]-=1; return v
def plate(r):
    v=bevel(); v[1:15,1:15]=np.round(3.6-.09*(X+Y)[1:15,1:15]); 
    for y in(2,13):
        for x in(2,13): v[y,x]=6; v[y+(1 if y<8 else 0),x+(1 if x<8 else 0)]=0 if y<8 or x<8 else 6
    return v
def panel(r): v=bevel(); v[1:15,1:15]=3; k=r.integers(5,9); v[1:15,1:15][(X+Y)[1:15,1:15]//2==k]=5; v[7]=1; v[8]=5; v[7:9,0]=[1,5]; return v
def brushed(r): v=3+np.round(np.repeat(r.normal(0,.7,(16,1)),16,1)); n=r.random((16,16)); v[(n+np.roll(n,1,1)+np.roll(n,2,1))/3>.72]+=1; return v
def facets(r):
    P=r.integers(0,16,(8,2)); d=np.stack([np.minimum(abs(X-x),16-abs(X-x))+np.minimum(abs(Y-y),16-abs(Y-y))*(.7+.1*i) for i,(x,y) in enumerate(P)]); c=d.argmin(0); s=r.permutation([1,2,2,3,3,4,5,5])[c].astype(float)
    s[(c!=np.roll(c,1,1))|(c!=np.roll(c,1,0))]+=1.5; s[(c!=np.roll(c,-1,1))&(c!=np.roll(c,-1,0))]-=1; return s
KIND={'{} glass':(glass,'glass'),'clear {} glass':(clear,'glass'),'{} leather':(leather,'leather'),'stitched {} leather':(stitched,'leather'),'{} woven cloth':(woven,'cloth'),'{} canvas cloth':(canvas,'cloth'),'riveted {} metal plate':(plate,'metal'),'{} metal panel':(panel,'metal'),'brushed {} metal':(brushed,'metal'),'faceted {} crystal':(facets,'crystal')}
def paint(v,rgb,contrast):
    """shade steps -> colours; shadows drift to blue, highlights to yellow"""
    k=np.clip(np.round(v),0,6); t=((k-3)/3*contrast)[...,None]; b=np.array(rgb,float); o=np.where(t<0,b*(1+t)+np.array([4,2,18])*-t,b+(np.array([255,250,232])-b)*t)
    return np.dstack([o.clip(0,255).round(),np.where(v<0,0,255)]).astype(np.uint8)
CON={'glass':.62,'leather':.3,'cloth':.36,'metal':.62,'crystal':.72}
def make():
    for t,(f,m) in KIND.items():
        for c,rgb in COL.items():
            n=t.format(c); a=paint(f(np.random.default_rng(zlib.crc32(n.encode()))),rgb,CON[m]); a[a[...,3]==0]=0; yield n,c,m,a
if __name__=='__main__':
    D=pathlib.Path('data'); f=D/'dataset.jsonl'; rows=[json.loads(l) for l in open(f,encoding='utf-8')]; rows=[r for r in rows if r['source']!='synth3.py']; g=max(r['group'] for r in rows)+1; out=[]; new=[]
    (D/'images/synthetic5').mkdir(parents=True,exist_ok=True); base={k:v for k,v in next(r for r in rows if '/synthetic2/' in r['file']).items() if k not in('styled','fit')}  # mcstyle.py sets those
    for i,(n,c,m,a) in enumerate(make()):
        p=f"images/synthetic5/{n.replace(' ','_')}.png"; im=Image.fromarray(a); im.save(D/p); out.append(im)
        new.append({**base,'file':p,'size':16,'source':'synth3.py','vanilla_similarity':None,'kind':'block','tile':True,'group':g+i,'weight':.5,'name':n,'category':'building block','purpose':'decorative building block','materials':[m],'recipe':None,'parts':[],'colors':[c],'lore':[],'captions':[n,f'minecraft seamless block texture, {n}',f'{n}, block made of {m}']})
    t=f.with_suffix('.tmp'); t.write_text(''.join(json.dumps(r)+'\n' for r in rows+new),encoding='utf-8',newline='\n'); t.replace(f); print(len(new),'added,',len(rows)+len(new),'total')
    if len(sys.argv)>1:
        from post import grid; from generate import tiled; grid([tiled(x) for x in out],14,sys.argv[1],76)
