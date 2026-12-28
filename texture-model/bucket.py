"""'bucket of X' = Mojang's own bucket, read from YOUR Minecraft install, with only the fluid pixels replaced.
Nothing of Mojang's is stored in this project or used in training."""
import io,os,pathlib,re,sys,zipfile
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
def find():
    if os.environ.get('MINECRAFT_JAR'): return [pathlib.Path(os.environ['MINECRAFT_JAR'])]
    h=pathlib.Path.home(); roots=[pathlib.Path(os.environ.get('APPDATA',h/'AppData/Roaming'))/'.minecraft',h/'.minecraft',h/'Library/Application Support/minecraft']
    key=lambda f:tuple(map(int,re.findall(r'\d+',f.stem)))
    return sorted((f for r in roots for f in r.glob('versions/*/*.jar') if re.fullmatch(r'\d+(\.\d+)+',f.stem)),key=key,reverse=True)
def art():
    for j in find():
        try:
            with zipfile.ZipFile(j) as z: return [np.array(Image.open(io.BytesIO(z.read(f'assets/minecraft/textures/item/{n}.png'))).convert('RGBA')) for n in('bucket','water_bucket','lava_bucket')]
        except (OSError,KeyError,zipfile.BadZipFile): pass
    raise FileNotFoundError("Buckets use Mojang's own bucket texture, but no Minecraft 1.13+ game file was found. Run Minecraft once, or set MINECRAFT_JAR to a file such as .minecraft/versions/1.20.1/1.20.1.jar")
def mark(im): im.info['bucket']='1'; return im
def fill(im,name):
    """im: RGBA picture of the fluid (its colours are used), name: decides thin (water shape) or thick (lava shape with drips)"""
    empty,water,lava=art(); ref=lava if THICK.search(name) else water; m=(ref!=empty).any(-1); L=np.array([.299,.587,.114])
    p=np.asarray(im.convert('RGBA')); c=p[p[...,3]>127][:,:3].astype(float); c=c[(c@L).argsort()]
    s=ref[m][:,:3]@L; r=(s-s.min())/max(1,s.max()-s.min()); lo,hi=(int(q*(len(c)-1)) for q in(.12,.92))
    o=empty.copy(); base=c[(lo+r*(hi-lo)).astype(int)]; o[m,:3]=np.clip(base*(.84+.3*r[:,None]),0,255).round(); o[m,3]=255; return mark(Image.fromarray(o))
