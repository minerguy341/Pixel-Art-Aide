"""Pixel-space text-conditioned U-Net (flow matching). RGBA in, velocity out. Handles 16/32/64 and wrap-around padding."""
import math,torch,torch.nn as nn,torch.nn.functional as F
class Conv(nn.Conv2d):
    """3x3 conv; samples with tile=1 wrap around the edges, others are zero padded."""
    def __init__(s,a,b,stride=1): super().__init__(a,b,3,stride=stride,padding=0)
    def forward(s,x,tile):
        z=F.pad(x,(1,1,1,1))
        if tile.any(): z=torch.where(tile[:,None,None,None],F.pad(x,(1,1,1,1),mode='circular'),z)
        return super().forward(z)
class Res(nn.Module):
    def __init__(s,a,b,e,drop):
        super().__init__(); s.n1=nn.GroupNorm(16,a); s.c1=Conv(a,b); s.n2=nn.GroupNorm(16,b); s.c2=Conv(b,b); s.e=nn.Linear(e,2*b); s.d=nn.Dropout(drop); s.sk=nn.Conv2d(a,b,1) if a!=b else nn.Identity()
        nn.init.zeros_(s.c2.weight); nn.init.zeros_(s.c2.bias)
    def forward(s,x,e,t):
        h=s.c1(F.silu(s.n1(x)),t); a,b=s.e(e)[:,:,None,None].chunk(2,1); return s.sk(x)+s.c2(s.d(F.silu(s.n2(h)*(1+a)+b)),t)
class Attn(nn.Module):
    """self attention over pixels, then cross attention to the prompt tokens"""
    def __init__(s,c,ctx,heads):
        super().__init__(); s.h=heads; s.n1=nn.GroupNorm(16,c); s.q1=nn.Linear(c,3*c); s.o1=nn.Linear(c,c); s.n2=nn.LayerNorm(c); s.q2=nn.Linear(c,c); s.kv=nn.Linear(ctx,2*c); s.o2=nn.Linear(c,c)
        nn.init.zeros_(s.o1.weight); nn.init.zeros_(s.o2.weight)
    def sp(s,x): return x.unflatten(-1,(s.h,-1)).transpose(1,2)
    def forward(s,x,c,m):
        B,C,H,W=x.shape; q,k,v=map(s.sp,s.q1(s.n1(x).flatten(2).transpose(1,2)).chunk(3,-1)); y=x.flatten(2).transpose(1,2)
        y=y+s.o1(F.scaled_dot_product_attention(q,k,v).transpose(1,2).flatten(2))
        k,v=map(s.sp,s.kv(c).chunk(2,-1)); y=y+s.o2(F.scaled_dot_product_attention(s.sp(s.q2(s.n2(y))),k,v,attn_mask=m[:,None,None]).transpose(1,2).flatten(2))
        return y.transpose(1,2).reshape(B,C,H,W)
def temb(t,d):
    f=torch.exp(-math.log(1e4)*torch.arange(d//2,device=t.device)/(d//2)); a=t[:,None]*1000*f; return torch.cat([a.sin(),a.cos()],-1)
class UNet(nn.Module):
    def __init__(s,ch=128,mult=(1,2,3),blocks=2,ctx=768,drop=.1,pos=True):
        super().__init__(); s.cfg=dict(ch=ch,mult=list(mult),blocks=blocks,ctx=ctx,drop=drop,pos=pos); e=ch*4; s.ch=ch
        s.te=nn.Sequential(nn.Linear(ch,e),nn.SiLU(),nn.Linear(e,e)); s.se=nn.Embedding(3,e); s.ke=nn.Embedding(2,e); s.pool=nn.Linear(ctx,e); s.null=nn.Parameter(torch.zeros(1,1,ctx)); s.cn=nn.LayerNorm(ctx)
        s.inp=Conv(4+(6 if pos else 0),ch); cs=[ch]; c=ch; s.down=nn.ModuleList(); s.up=nn.ModuleList()
        for i,m in enumerate(mult):
            for _ in range(blocks): s.down.append(nn.ModuleList([Res(c,ch*m,e,drop),Attn(ch*m,ctx,max(1,ch*m//64)) if i else None])); c=ch*m; cs.append(c)
            if i<len(mult)-1: s.down.append(nn.ModuleList([Conv(c,c,2)])); cs.append(c)
        s.m1=Res(c,c,e,drop); s.ma=Attn(c,ctx,max(1,c//64)); s.m2=Res(c,c,e,drop)
        for i,m in reversed(list(enumerate(mult))):
            for j in range(blocks+1): s.up.append(nn.ModuleList([Res(c+cs.pop(),ch*m,e,drop),Attn(ch*m,ctx,max(1,ch*m//64)) if i else None])); c=ch*m
            if i: s.up.append(nn.ModuleList([Conv(c,c)]))
        s.no=nn.GroupNorm(16,c); s.out=Conv(c,4); nn.init.zeros_(s.out.weight); nn.init.zeros_(s.out.bias)
    def forward(s,x,t,ctx,mask,tile,drop=None):
        """ctx B,L,768; mask B,L bool; tile B bool; drop B bool = use the empty prompt"""
        B,_,H,_=x.shape; L=ctx.shape[1]
        if drop is not None:
            nm=torch.zeros_like(mask); nm[:,0]=True; ctx=torch.where(drop[:,None,None],s.null.to(ctx.dtype).expand(B,L,-1),ctx); mask=torch.where(drop[:,None],nm,mask)
        c=s.cn(ctx); p=(c*mask[...,None]).sum(1)/mask.sum(1,keepdim=True)
        e=F.silu(s.te(temb(t,s.ch))+s.se(torch.full((B,),{16:0,32:1,64:2}[H],device=x.device))+s.ke(tile.long())+s.pool(p))
        if s.cfg['pos']:  # position hints: straight ramps for items; sin/cos for tiles, which join up at the edges so tiles stay seamless
            g=torch.linspace(-1,1,H,device=x.device); w=(torch.arange(H,device=x.device)+.5)*2*math.pi/H; f=lambda g:torch.stack(torch.meshgrid(g,g,indexing='ij'))[None].expand(B,-1,-1,-1); k=tile[:,None,None,None]
            x=torch.cat([x,(f(g)*~k).to(x.dtype),(f(w.sin())*k).to(x.dtype),(f(w.cos())*k).to(x.dtype)],1)
        h=s.inp(x,tile); hs=[h]
        for b in s.down:
            if len(b)==1: h=b[0](h,tile)
            else:
                h=b[0](h,e,tile); h=b[1](h,c,mask) if b[1] is not None else h
            hs.append(h)
        h=s.m2(s.ma(s.m1(h,e,tile),c,mask),e,tile)
        for b in s.up:
            if len(b)==1: h=b[0](F.interpolate(h,scale_factor=2.,mode='nearest'),tile)
            else:
                h=b[0](torch.cat([h,hs.pop()],1),e,tile); h=b[1](h,c,mask) if b[1] is not None else h
        return s.out(F.silu(s.no(h)),tile)
@torch.no_grad()
def sample(net,ctx,mask,size,tile,steps=30,cfg=3.,seed=0,rescale=.8):
    """Heun solver from noise (t=1) to image (t=0) with guidance"""
    B=len(ctx); d=ctx.device; x=torch.stack([torch.randn(4,size,size,generator=torch.Generator().manual_seed(seed+i)) for i in range(B)]).to(d); T=torch.linspace(1,0,steps+1); T=T*1.; dr=torch.arange(2*B,device=d)>=B
    def v(x,t):
        o=net(torch.cat([x,x]),torch.full((2*B,),float(t),device=d),torch.cat([ctx,ctx]),torch.cat([mask,mask]),torch.cat([tile,tile]),dr).float(); a,b=o.chunk(2); g=b+cfg*(a-b)
        # guidance inflates contrast: work on the predicted image and pull its spread back to the unguided one
        tt=max(float(t),1e-3); i0,i1=x-tt*a,x-tt*g; k=i0.std((1,2,3),keepdim=True)/i1.std((1,2,3),keepdim=True).clamp(min=1e-4); m1=i1.mean((2,3),keepdim=True); m0=i0.mean((2,3),keepdim=True)
        i2=(i1-m1)*k+m0; i1=rescale*i2+(1-rescale)*i1; return (x-i1)/tt
    for a,b in zip(T[:-1],T[1:]):
        k=v(x,a); y=x+(b-a)*k; x=y if b==0 else x+(b-a)*(k+v(y,b))/2
    return x.clamp(-1,1)
