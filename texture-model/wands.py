"""Our own drawings of wands and staffs: a straight shaft with caps, bands and tips of other materials, so the model learns to put a named part in a named place.   python wands.py
The captions say where each part is. HELD is never drawn: dark oak with gold caps on both ends, in any version, to test whether the model can put known parts together by itself."""
import re
import numpy as np
from crafting import main,tones,METALS,WOODS,GEMS
Y,X=np.mgrid[:16,:16]; A=(X-Y+15)/2; D=X+Y-15   # along the shaft (0 bottom left, 15 top right) and across it (negative towards the light, top left)
SHAFT=WOODS|{'bone':(224,218,190),'obsidian':(58,42,86),'stone':(134,134,136),'ebony':(48,42,46)}
def draw(shaft,cap=None,ends='both',bands=(),band=None,tip=None,thick=2):
    """shaft, cap, band, tip: colors. thick: half width of the shaft with its rim. bands: places along the shaft. tip: a gem held by the top cap"""
    hi=13 if tip is None else 10; w=thick+1; I=np.zeros((16,16),int); I[(A>=2)&(A<=hi)&(abs(D)<=thick)]=1   # 1 shaft, 2 cap, 3 band, 4 tip
    for at in bands: I[(A>=at)&(A<at+1)&(abs(D)<=thick)]=3
    for e,c in(('bottom',2.5),('top',hi-.5)):
        if cap is not None and ends in('both',e): I[(abs(A-c)+np.maximum(0,abs(D)-w+1)*.5<=1.5)&(abs(D)<=w)]=2
    if tip is not None: I[(abs(Y-3)+abs(X-12)<=3)&(abs(Y-3)<3)&(abs(X-12)<3)]=4
    P={1:tones(shaft),2:tones(cap if cap is not None else shaft),3:tones(band if band is not None else shaft),4:tones(tip if tip is not None else shaft)}; m=np.pad(I>0,1); a=np.zeros((16,16,4),np.uint8)
    up=~m[:-2,1:-1]|~m[1:-1,:-2]; down=~m[2:,1:-1]|~m[1:-1,2:]
    for y,x in zip(*np.nonzero(I)):
        i=I[y,x]; d=D[y,x]; k='O' if down[y,x] else 'o' if up[y,x] else 'l' if d<0 else 'm' if d==0 else 'd'
        if i==3: k={'O':'g','o':'d'}.get(k,'h' if d<0 else 'l' if d==0 else 'm')
        if i in(2,4) and k=='l' and up[max(0,y-1),x] : k='h'
        if i==4 and k in 'lmd': q=(y-3)+(x-12); k='h' if (y,x)==(2,11) else 'l' if q<0 else 'm' if q==0 else 'd'
        a[y,x]=(*np.clip(P[i][k],0,255).round(),255)
    return a
CAPS=('gold','iron','copper','silver','steel','bronze','brass'); HELD=('dark oak','gold','both')
PLACE={9:('near the top','near the top cap'),7:('in the middle','around the middle'),5:('near the bottom','near the lower end')}
def everything():
    """same rows as crafting.everything()"""
    g=np.random.default_rng(13); L=[]; seen=set(); adj=lambda m:'golden' if m=='gold' and g.random()<.5 else m
    def add(s,m,e,b,bm,tip,k,w=1.):
        wood=s in WOODS; kind='staff' if tip else 'wand'; ends={'both':[f'{m} caps on both ends',f'capped with {m} on both ends',f'both ends covered in {m}'],'top':[f'a {m} cap on top',f'{adj(m)} top cap',f'the top end covered in {m}'],'bottom':[f'a {m} cap at the bottom',f'{adj(m)} cap at the lower end',f'the lower end covered in {m}']}[e] if m else ['no caps','plain ends','nothing but the bare shaft']
        two=len(b)>1; band=[f'two {bm} bands',f'two {adj(bm)} lines around the shaft',f'two {bm} rings'] if two else [f'a {bm} band {PLACE[b[0]][0]}',f'a {adj(bm)} line {PLACE[b[0]][e!="bottom" and bool(m)]}',f'a {bm} ring {PLACE[b[0]][0]}'] if b else None
        if tip and e=='top': ends=[f'a {m} cap under the gem',f'a {m} collar below the gem',f'{m} holding the gem']
        gem=[f'a {tip} on top',f'a {tip} tip',f'a {tip} held at the top'] if tip else None; J=lambda i,q:q.join(x[i] for x in(gem,ends if m or not(gem or band) else None,band) if x)
        n=f'{s} {kind} with {J(0," and ")}' if m or gem or band else f'plain {s} {kind}'
        if n in seen: return
        seen.add(n); cap=[f'{s}{" wooden" if wood else ""} {kind}, {J(1,", ")}',f'{s} {kind}, {J(2,", ")}',f'{s}{" wood" if wood else ""} {kind} with {J(0,", ")}']; an=lambda q:re.sub(r'\ba (?=[aeiou])','an ',q); n=an(n); cap=list(map(an,cap))
        L.append((n,draw(SHAFT[s],METALS[m] if m else None,e,b,METALS[bm] if b else None,GEMS[tip] if tip else None,k),kind,kind,'casts spells',s,J(0,', '),cap,w))
    for s in SHAFT:
        for m in g.permutation(CAPS)[:6]:
            e=str(g.choice(['both','both','both','top','bottom'])); b=[(),(9,),(9,),(7,),(5,),(5,9)][g.integers(6)]; bm=str(m if g.random()<.7 else g.choice(CAPS))
            if (s,m,e)==HELD: e='top'
            add(s,str(m),e,b,bm,None,int(g.choice([1,2,2])))
        add(s,None,'both',(),None,None,2)
        for t in g.permutation(list(GEMS))[:2]: add(s,str(g.choice(CAPS[:4])),'top' if g.random()<.5 else 'both',[(),(5,)][g.integers(2)],'gold',str(t),int(g.choice([1,2])))
    for s in('oak','spruce','birch','obsidian','bone','ebony'): add(s,'gold','both',(9,),'gold',None,2,1.5)   # the same pattern on other shafts
    for m in('iron','silver','copper'): add('dark oak',m,'both',(9,),m,None,2,1.5)                              # and the same shaft in other metals
    assert not any(n.startswith('dark oak wand with gold caps on both') for n in seen); return L
if __name__=='__main__': main(everything,'synthetic8','wands.py')
