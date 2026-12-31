"""A stick handle looks the same on every tool, so it is set exactly instead of guessed: when a picture has the outline of one of our tools
(synth2.py), the pixels of its handle get the four browns of a stick. Owner's rule: "Unless a handle is using a different material than sticks, its
fine to use the same shape handle, and same color." A prompt that names another handle ("with a bone handle") keeps what the model drew."""
import re,numpy as np
from PIL import Image
from synth2 import T,HANDLE,TOOLS
ALIKE=.9   # share of the outline, handle aside, that has to match before the picture counts as that tool
G={t:np.array([list(l) for l in T[t][0].strip().split('\n')]) for t in TOOLS}
def near(g):
    """the handle and one pixel left and right of it, where a handle that sits a little off may be"""
    h=np.isin(g,list('1234')); w=h.copy(); w[:,1:]|=h[:,:-1]; w[:,:-1]|=h[:,1:]; return h,w&(h|(g=='.'))
Z={t:near(g) for t,g in G.items()}
PART=re.compile(r'([a-z -]*?)\b(?:handle[ds]?|grips?|hilts?|hafts?|shafts?)\b(?:(?: made)?(?: out)? (?:of|from) ([a-z -]+))?')
PLAIN=set('a an the its plain simple normal dark light brown wood wooden stick'.split())
def stick(prompt):
    """may this prompt have the plain stick handle? False if it names a handle of something else"""
    cut=lambda s,i: set(re.findall('[a-z]+',re.split(r'\b(?:with|and|has|on|of|in)\b',s or '')[i]))<=PLAIN|{'sticks'}
    return all(cut(m[1],-1) and cut(m[2],0) for m in PART.finditer(prompt.lower()))
def fix(im,prompt):
    """RGBA 16x16 item -> the same picture with an exact stick handle, or untouched if it is not one of our tools"""
    a=np.array(im.convert('RGBA')); m=a[...,3]>127
    if m.shape!=(16,16) or not stick(prompt): return im
    s={t:(m&(g!='.')&~Z[t][1]).sum()/max(1,((m|(g!='.'))&~Z[t][1]).sum()) for t,g in G.items()}; t=max(s,key=s.get); h,w=Z[t]
    if s[t]<ALIKE or (m&w).sum()<.6*h.sum(): return im
    a[w]=0
    for i,c in enumerate(HANDLE): a[G[t]==str(i+1)]=(*c,255)
    o=Image.fromarray(a); o.info.update(im.info); return o
