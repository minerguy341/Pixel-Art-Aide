"""Train. RTX 5060: python train.py --sizes 16 --out runs/v1   (re-run the same command to resume)"""
import argparse,copy,json,math,pathlib,random,re,time,torch,torch.nn.functional as F,symmetry
from model import UNet,sample; from data import load,pad,held
from post import finish,grid
p=argparse.ArgumentParser(); A=p.add_argument
A('--sizes',type=int,nargs='+',default=[16]);A('--steps',type=int,default=20000);A('--batch',type=int,default=128);A('--lr',type=float,default=2e-4);A('--ch',type=int,default=96);A('--blocks',type=int,default=2);A('--drop',type=float,default=.15);A('--generic',type=float,default=.3,help='share of prompts that leave out the texture name')
A('--out',default='runs/v1');A('--init',help='start from another run (e.g. 16x16 -> 32x32)');A('--limit',type=int);A('--every',type=int,default=1000);A('--minutes',type=float,default=1e9);A('--start',type=float,default=.1,help='share of practice spent on the first drawing steps, which set the overall colour');A('--fast-cpu',action='store_true',help='bfloat16 on processors that support it (AMX or AVX512-BF16)');A('--no-val',action='store_true');A('--items',type=float,default=.4,help='share of training draws that are items, so adding blocks does not crowd them out (0 = leave as is)')
A('--more',help='folder of a second, much larger set (atlas.py)');A('--more-share',type=float,default=.6,help='share of each batch taken from it')
A('--feedback',help='folder of your scored textures (feedback); those scored 4-5 join the training set');A('--feedback-share',type=float,default=.1,help='largest share of each batch taken from them')
A('--symmetry',type=float,default=0.,help='how much more it counts when the two halves of a symmetrical item (or the four turns of a round one) do not match. Each picture is measured, so uneven ones are left alone. 3 is a good start')
a=p.parse_args(); dev='cuda' if torch.cuda.is_available() else 'cpu'; out=pathlib.Path(a.out); out.mkdir(parents=True,exist_ok=True); torch.manual_seed(0); random.seed(0)
R,X,E=load(sizes=a.sizes,dev=dev,limit=a.limit)
if a.feedback:
    import feedback; Q=feedback.rows(a.feedback,a.sizes)
    if not Q: raise SystemExit('no usable textures scored 4 or 5 at these sizes yet')
    Q,X2,E2=load(a.feedback,a.sizes,dev,rows=Q)
    for r in Q: r['cap']=range(r['cap'].start+len(E),r['cap'].stop+len(E)); r['gen']=range(r['gen'].start+len(E),r['gen'].stop+len(E))
    print(f'{len(Q)} scored textures added',flush=True); R+=Q; X+=X2; E+=E2
own=len(R)
if a.more:
    Q,X2,E2=load(a.more,a.sizes,dev,limit=a.limit)
    for r in Q: r['cap']=range(r['cap'].start+len(E),r['cap'].stop+len(E)); r['gen']=range(r['gen'].start+len(E),r['gen'].stop+len(E))
    print(f'{len(Q)} more pictures',flush=True); R+=Q; X+=X2; E+=E2
val=set() if a.no_val else {i for i,r in enumerate(R) if held(r)}; tr=[i for i in range(len(R)) if i not in val]
by={s:[i for i in tr if R[i]['size']==s] for s in a.sizes}; W={s:[R[i]['weight']*R[i].get('fit',1) for i in v] for s,v in by.items()}; sw=[len(by[s])**.5 for s in a.sizes]
for s,v in by.items():
    n=sum(i<own for i in v); M=W[s][n:]; W[s]=W[s][:n]   # the --more rows come last and are weighed on their own, or 67,000 sprites would count as our items below
    F=[R[i].get('feedback',False) for i in v[:n]]; I=[R[i]['kind']=='item' for i in v[:n]]; wi=sum(w for w,t,f in zip(W[s],I,F) if t and not f); wb=sum(w for w,f in zip(W[s],F) if not f)-wi
    if a.items and wi and wb: W[s]=[w if f else w*(a.items/wi if t else (1-a.items)/wb) for w,t,f in zip(W[s],I,F)]
    q=[w for w,f in zip(W[s],F) if f]; w=[w for w,f in zip(W[s],F) if not f]
    if q: k=min(a.feedback_share/(1-a.feedback_share)*sum(w)/sum(q),10*sum(w)/len(w)/max(q)); W[s]=[x*k if f else x for x,f in zip(W[s],F)]  # aim for the chosen share, but never show one texture more than 10x as often as an average one, or it gets memorised
    if M: k=a.more_share/(1-a.more_share)*sum(W[s])/sum(M) if W[s] else 1; W[s]+=[w*k for w in M]
    T=sum(W[s]); g=lambda f:f'{sum(w for w,i in zip(W[s],v) if f(i))/T:.1%}'; print(f"size {s}, share of practice: our items {g(lambda i:i<own and R[i]['kind']=='item')}, our blocks {g(lambda i:i<own and R[i]['kind']!='item')}, more {g(lambda i:i>=own)}",flush=True)
net=UNet(a.ch,blocks=a.blocks,drop=a.drop).to(dev); step=0
if (out/'last.pt').exists(): ck=torch.load(out/'last.pt',map_location=dev); net.load_state_dict(ck['net'])
elif a.init: ck=None; net.load_state_dict(torch.load(a.init,map_location=dev)['ema'])
else: ck=None
ema=copy.deepcopy(net).eval().requires_grad_(False); opt=torch.optim.AdamW(net.parameters(),lr=a.lr,weight_decay=.01,betas=(.9,.99))
if ck: ema.load_state_dict(ck['ema']); opt.load_state_dict(ck['opt']); step=ck['step']
print(f"{sum(q.numel() for q in net.parameters())/1e6:.1f}M params on {dev}; train {len(tr)} val {len(val)}; start step {step}",flush=True)
# seamless natural blocks look right from any starting point, so every draw starts somewhere else. Bricks, planks, frames and doors keep their place
SHIFT={'rock','ore','soil','wet soil','gravel','sand','red sand','clay','snow','moss','soul sand','grass','ice','packed ice','cobbles','leaves','wool','concrete','terracotta','log','stripped log','glowing crystal'}
LOOSE=[bool(r.get('synthetic')) and r['tile'] and r['category'] in SHIFT and not re.search(r'brick|tile|polished|chisel|pillar|column|smooth|cut |face|side|top|lamp|crack',r['name']) for r in R]
SYM={}
def partners(i):
    """for picture i: 3 maps from each pixel to the one it should match (itself where there is none), and how much each map counts"""
    if i not in SYM:
        n=X[i].shape[1]; me=torch.arange(n*n); L=symmetry.maps(((X[i].permute(1,2,0).numpy()+1)*127.5).round().astype('uint8')) if R[i].get('symmetry') else []
        q=[torch.from_numpy(m.ravel()) for m,_ in L]; SYM[i]=torch.stack([torch.where(m<0,me,m) for m in q]+[me]*(3-len(q))),torch.tensor([w for _,w in L]+[0.]*(3-len(L)))
    return SYM[i]
def batch(ids,aug=True):
    xs=[];cs=[]
    for i in ids:
        x=X[i]
        if aug and LOOSE[i]: x=torch.roll(x,(random.randrange(x.shape[1]),random.randrange(x.shape[2])),(1,2))
        xs.append(x); cs.append(E[random.choice(R[i]['gen'] if random.random()<a.generic else R[i]['cap']) if aug else R[i]['cap'][0]])
    c,m=pad(cs); q=[torch.stack(z).to(dev) for z in zip(*map(partners,ids))] if aug and a.symmetry else None; return torch.stack(xs).to(dev),c.to(dev),m.to(dev),torch.tensor([R[i]['tile'] for i in ids]).to(dev),q
def loss(n,b,t,drop):
    x,c,m,tl,q=b; e=torch.randn_like(x); tt=t[:,None,None,None]
    with torch.autocast(dev,torch.bfloat16,enabled=dev=='cuda' or a.fast_cpu): v=n((1-tt)*x+tt*e,t,c,m,tl,drop)
    w=torch.cat([(x[:,3:]>-.9).float().expand(-1,3,-1,-1)*.8+.2,torch.ones_like(x[:,3:])],1)  # hidden colour matters less
    r=v.float()-(e-x); l=(w*r**2).mean()
    if q:   # the part of the error that differs between a pixel and its partner counts more. It is zero for a perfect picture, uneven details included, so nothing is forced to be symmetrical
        r=r.flatten(2); w=w.flatten(2)
        for j in range(3): l=l+a.symmetry*((w*((r-r.gather(2,q[0][:,j,None].expand(-1,4,-1)))/2)**2).mean((1,2))*q[1][:,j]).mean()
    return l
best=ck.get('best',9e9) if ck else 9e9
def save():
    """last.pt = resume point; best.pt = lowest val so far (use this one)"""
    global best; v=vloss(); print(f'  val {v:.4f}'+(' (best)' if v<best or not val else ''),flush=True); b=v<best or not val; best=min(best,v)
    if b: torch.save(dict(ema=ema.state_dict(),step=step,cfg=net.cfg,val=v),out/'tmp.pt'); (out/'tmp.pt').replace(out/'best.pt')
    torch.save(dict(net=net.state_dict(),ema=ema.state_dict(),opt=opt.state_dict(),step=step,cfg=net.cfg,best=best),out/'tmp.pt'); (out/'tmp.pt').replace(out/'last.pt')
def preview():
    for s in a.sizes:
        ids=(sorted(i for i in val if R[i]['size']==s) or by[s]); ids=ids[::max(1,len(ids)//24)][:24]; x,c,m,tl,_=batch(ids,False); y=sample(ema,c,m,s,tl).cpu()
        grid([f for q in range(0,len(ids),8) for f in [finish(X[i],0) for i in ids[q:q+8]]+[finish(z) for z in y[q:q+8]]],8,out/f'sample_{s}_{step:06d}.png')
def vloss():
    if not val: return 0
    st=torch.random.get_rng_state(); torch.manual_seed(1); tot=[]
    with torch.no_grad():
        for s in a.sizes:
            v=sorted(i for i in val if R[i]['size']==s)
            for q in range(0,len(v),128): b=batch(v[q:q+128],False); tot.append(loss(ema,b,torch.linspace(.02,.98,len(b[0]),device=dev),None).item())
    torch.random.set_rng_state(st); return sum(tot)/max(1,len(tot))
t0=time.time(); run=0.; net.train()
while step<a.steps and time.time()-t0<a.minutes*60:
    s=random.choices(a.sizes,sw)[0]; b=batch(random.choices(by[s],W[s],k=max(8,a.batch//(s//16)**2) if s>16 else a.batch)); n=len(b[0])
    t=torch.sigmoid(torch.randn(n,device=dev)+.2*(s//16-1)); t=torch.where(torch.rand(n,device=dev)<a.start,.9+.1*torch.rand(n,device=dev),t); l=loss(net,b,t,torch.rand(n,device=dev)<.12)
    for g in opt.param_groups: g['lr']=a.lr*min(1,(step+1)/500)*(.1+.9*.5*(1+math.cos(math.pi*min(1,step/a.steps))))
    opt.zero_grad(); l.backward(); gn=torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
    if torch.isfinite(gn): opt.step()
    step+=1; d=min(.9995,(1+step)/(10+step))
    with torch.no_grad():
        for p1,p2 in zip(ema.parameters(),net.parameters()): p1.lerp_(p2,1-d)
    run+=l.item()
    if step%100==0: print(f'{step} loss {run/100:.4f} {(time.time()-t0)/60:.1f}min',flush=True); run=0.
    if step%a.every==0: preview(); save()
preview(); save(); print('done',step)
