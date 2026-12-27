"""similarity of every 16/32/64 texture to vanilla. writes npz of scores"""
import pickle,sys,numpy as np,random
from PIL import Image
R=pickle.load(open(sys.argv[1],'rb'));V=pickle.load(open(sys.argv[2],'rb'))
random.seed(0)
tk=[i for i,r in enumerate(R) if r['mod']=='tinkers-construct']; keep=set(i for i,r in enumerate(R) if r['mod']!='tinkers-construct')|{i for i in tk if not R[i]['rel'].startswith('item/tool') and not R[i]['rel'].startswith('item/materials/')}
R=[r for i,r in enumerate(R) if i in keep]; print('after dropping tinkers generated part variants',len(R))
def small(a):
    if a.shape[0]==16: return a
    k=a.shape[0]//16; f=a.astype(float); al=f[...,3:]; p=(f[...,:3]*al).reshape(16,k,16,k,3).sum((1,3)); s=al.reshape(16,k,16,k,1).sum((1,3)); o=np.zeros((16,16,4),np.uint8); o[...,:3]=p/np.maximum(s,1); o[...,3]=(s[...,0]/k/k>=128)*255; o[o[...,3]==0]=0; return o
def feat(A):
    M=(A[...,3]>40).reshape(len(A),-1).astype(np.float32); L=(A[...,:3]@np.array([.299,.587,.114])).reshape(len(A),-1).astype(np.float32)
    C=(A[...,0].astype(np.int32)<<16|A[...,1].astype(np.int32)<<8|A[...,2]).reshape(len(A),-1); C=np.where(M>0,C,-1); return M,L*M,C
a=np.stack([small(r['px']) for r in R]);v=np.stack([x[1] for x in V])
Ma,La,Ca=feat(a);Mv,Lv,Cv=feat(v)
def corr(M1,L1,M2,L2):
    n=np.maximum(M1@M2.T,1);x=L1@M2.T;y=M1@L2.T;xy=L1@L2.T;xx=(L1**2)@M2.T;yy=M1@(L2**2).T
    vx=xx/n-(x/n)**2;vy=yy/n-(y/n)**2
    c=(xy/n-x*y/n/n)/np.sqrt(np.maximum(vx,4)*np.maximum(vy,4)); iou=n/(M1.sum(1)[:,None]+M2.sum(1)[None]-n); return c,iou
c,iou=corr(Ma,La,Mv,Lv)
score=np.where(iou>.6,c,0)*iou; b=score.argmax(1); I=np.arange(len(a))
ex=np.zeros(len(a));exi=np.zeros(len(a),int)
for s in range(0,len(a),64):
    e=np.zeros((min(64,len(a)-s),len(v)),np.int16)
    for p in range(256): e+=(Ca[s:s+64,p,None]==Cv[None,:,p])&(Ca[s:s+64,p,None]>=0)
    ex[s:s+64]=e.max(1)/Ma[s:s+64].sum(1);exi[s:s+64]=e.argmax(1)
for i,r in enumerate(R): r.update(sim=float(score[i,b[i]]),simref=V[b[i]][0],corr=float(c[i,b[i]]),iou=float(iou[i,b[i]]),copy=float(ex[i]),copyref=V[exi[i]][0],simi=int(b[i]),copyi=int(exi[i]))
pickle.dump(R,open(sys.argv[3],'wb'))
print('sim hist',np.histogram([r['sim'] for r in R],np.arange(-.05,1.06,.1))); print('copy hist',np.histogram([r['copy'] for r in R],np.arange(0,1.05,.1)))
# sheet: pairs near thresholds
from PIL import ImageDraw
def pairs(key,ref,lo,name):
    S=Image.new('RGBA',(8*136,len(lo)*84),(90,90,110,255));d=ImageDraw.Draw(S)
    for y,t in enumerate(lo):
        q=[r for r in R if t<=r[key]<t+.05]; 
        for x,r in enumerate(random.sample(q,min(8,len(q)))):
            S.alpha_composite(Image.fromarray(small(r['px'])).resize((64,64),0),(x*136,y*84));S.alpha_composite(Image.fromarray(V[r[ref]][1]).resize((64,64),0),(x*136+66,y*84));d.text((x*136,y*84+66),f"{r[key]:.2f} {r['rel'].split('/')[-1][:14]}",fill='white')
    S.convert('RGB').save(name)
pairs('sim','simi',[.5,.6,.65,.7,.75,.8,.85,.9,.95],sys.argv[4]+'/p_sim.png');pairs('copy','copyi',[.1,.2,.3,.4,.5,.6,.7,.8],sys.argv[4]+'/p_copy.png')
