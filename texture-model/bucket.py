"""Buckets, potions (normal, splash, lingering), bottles and tipped arrows = Mojang's own item, read from YOUR Minecraft install, with only the fluid pixels replaced.
Nothing of Mojang's is stored in this project or used in training."""
import functools,io,os,pathlib,re,sys,zipfile
import numpy as np
from PIL import Image
THICK=re.compile(r'lava|molten|slime|slimy|honey|syrup|goo|sludge|tar\b|oil|glue|caramel|chocolate|magma|jam|jelly|glow',re.I)
SOLID=re.compile(r'\b(wood\w*|copper|gold\w*|iron|empty|diamond|clay|bronze|steel|leather|bamboo|oak|rusty|broken|old)$',re.I)
def fluid(prompt):
    """the fluid named in the prompt, '' for an empty bucket, None if this is not a filled/empty bucket prompt"""
    p=prompt.strip().lower()
    if re.fullmatch(r'(an? )?(empty )?bucket',p): return ''
    m=re.search(r'\bbucket (?:of|with|full of|filled with) (.+)',p)
    if m: return m[1]
    m=re.fullmatch(r'(?:an? )?(.+?) bucket',p); return m[1] if m and not SOLID.search(m[1]) else None
# what the game's own potions look like, because the model does not know that healing is red (or water blue)
EFFECT={'healing':'red','instant health':'red','health boost':'red','harming':'dark red','instant damage':'dark red','swiftness':'light blue','speed':'light blue','slowness':'gray','strength':'orange','weakness':'gray','poison':'green','regeneration':'pink','night vision':'dark blue','invisibility':'light gray','fire resistance':'orange','water breathing':'blue','leaping':'lime','jump boost':'lime','slow falling':'white','turtle master':'purple','the turtle master':'purple','luck':'green','decay':'brown','wind charging':'light blue','infestation':'gray','oozing':'lime','weaving':'brown',
    'water':'blue','milk':'white','lava':'orange','blood':'red','slime':'lime','honey':'orange','oil':'black'}
COLOR=re.compile(r'\b(red|orange|yellow|lime|green|cyan|blue|purple|magenta|pink|brown|black|white|gr[ae]y|golden|silver|teal|violet|turquoise|rainbow)\b')
ITEM={'potion':('potion_overlay','potion'),'splash potion':('potion_overlay','splash_potion'),'lingering potion':('potion_overlay','lingering_potion'),'tipped arrow':('tipped_arrow_head','tipped_arrow_base')}  # fluid layer, then the part drawn on top
def hint(f):
    e=re.sub(r'\b(long|strong|extended|potent|ii|iv)\b','',f).strip(); return f'{EFFECT[e]} {f}' if e in EFFECT and not COLOR.search(f) else f
def parse(prompt):
    """(item, fluid) if the prompt asks for a container Mojang already draws; fluid '' = empty. None = let the model draw all of it"""
    f=fluid(prompt)
    if f is not None: return 'bucket',hint(f)
    p=re.sub(r'^(an?|the) ','',' '.join(prompt.lower().split()))
    if re.fullmatch(r'(empty |glass |empty glass )?bottle|empty potion( bottle)?',p): return 'bottle',''
    if m:=re.fullmatch(r'(?:glass )?bottle (?:of|with|full of|filled with) (.+)|(water|honey) bottle',p): return 'potion',hint(m[1] or m[2])
    if m:=re.fullmatch(r'(.*?)\bpotions?(?: bottle)?(?: (?:of|with|full of|filled with|containing) (.+))?',p):
        k='splash potion' if re.search(r'\bsplash\b',m[1]) else 'lingering potion' if re.search(r'\blingering\b',m[1]) else 'potion'
        return k,hint(' '.join(re.sub(r'\b(splash|lingering)\b','',f'{m[1]} {m[2] or ""}').split()) or 'magic')
    if m:=re.fullmatch(r'tipped arrows?(?: of (.+))?',p): return 'tipped arrow',hint(m[1] or 'magic')
    m=re.fullmatch(r'arrows? of (.+)|(.+?) (?:tipped )?arrows?',p)
    return ('tipped arrow',hint(m[1] or m[2])) if m and (m[1] or m[2]) in EFFECT else None
def find():
    if os.environ.get('MINECRAFT_JAR'): return [pathlib.Path(os.environ['MINECRAFT_JAR'])]
    h=pathlib.Path.home(); roots=[pathlib.Path(os.environ.get('APPDATA',h/'AppData/Roaming'))/'.minecraft',h/'.minecraft',h/'Library/Application Support/minecraft']
    key=lambda f:tuple(map(int,re.findall(r'\d+',f.stem)))
    return sorted((f for r in roots for f in r.glob('versions/*/*.jar') if re.fullmatch(r'\d+(\.\d+)+',f.stem)),key=key,reverse=True)
@functools.lru_cache
def art(names=('bucket','water_bucket','lava_bucket')):
    for j in find():
        try:
            with zipfile.ZipFile(j) as z: return [np.array(Image.open(io.BytesIO(z.read(f'assets/minecraft/textures/item/{n}.png'))).convert('RGBA')) for n in names]
        except (OSError,KeyError,zipfile.BadZipFile): pass
    raise FileNotFoundError("Buckets, potions, bottles and tipped arrows use Mojang's own textures, but no Minecraft 1.13+ game file was found. Run Minecraft once, or set MINECRAFT_JAR to a file such as .minecraft/versions/1.20.1/1.20.1.jar")
def mark(im,item='bucket'): im.info['bucket']=item; return im
def fill(im,name,recolor=None):
    """im: RGBA picture of the fluid (its colours are used), name: decides thin (water shape) or thick (lava shape with drips)"""
    empty,water,lava=art(); ref=lava if THICK.search(name) else water; m=(ref!=empty).any(-1); return mark(Image.fromarray(pour(im,empty,ref,m,recolor)))
def fill_item(im,item,recolor=None):
    """same, for items the game itself draws as a grey fluid layer under a bottle (or arrow) layer"""
    ref,top=art(ITEM[item]); o=pour(im,np.zeros_like(ref),ref,ref[...,3]>0,recolor); k=top[...,3]>0; o[k]=top[k]; return mark(Image.fromarray(o),item)
def empty(item): return mark(Image.fromarray(art(('glass_bottle',))[0] if item=='bottle' else art()[0]),item)
def pour(im,base,ref,m,recolor=None):
    """base with the pixels m painted in the colours of im, shaded like ref"""
    L=np.array([.299,.587,.114])
    p=np.asarray(im.convert('RGBA')); c=p[p[...,3]>127][:,:3].astype(float); c=c[(c@L).argsort()]
    s=ref[m][:,:3]@L; r=(s-s.min())/max(1,s.max()-s.min()); lo,hi=(int(q*(len(c)-1)) for q in(.12,.92))
    o=base.copy(); rgb=c[(lo+r*(hi-lo)).astype(int)]; o[m,:3]=np.clip(rgb*(.84+.3*r[:,None]),0,255).round(); o[m,3]=255
    if recolor: o[m,:3]=recolor(o[m,:3].astype(float))  # shading changed the colours: put the chosen ones back
    return o
