"""Download the training textures from the original mods (exact files, checked by sha512) into data/images/.
They are not stored in this repository. usage: python restore.py   (about 100 MB of downloads; safe to re-run)"""
import collections,hashlib,io,json,pathlib,sys,urllib.request,zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
OUT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'data')
def one(m,rows):
    todo=[r for r in rows if not (OUT/r['file']).exists()]
    if not todo: return m['title'],0
    b=urllib.request.urlopen(urllib.request.Request(m['url'],headers={'User-Agent':'texture-restore/1.0'}),timeout=300).read()
    if hashlib.sha512(b).hexdigest()!=m['sha512']: raise ValueError('downloaded file does not match the pinned hash')
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        for r in todo:
            a=np.array(Image.open(io.BytesIO(z.read(r['original_path']))).convert('RGBA'))[:r['size'],:r['size']]; a[a[...,3]==0]=0  # first animation frame
            f=OUT/r['file']; f.parent.mkdir(parents=True,exist_ok=True); Image.fromarray(a).save(f)
    return m['title'],len(todo)
if __name__=='__main__':
    by=collections.defaultdict(list)
    for r in [json.loads(l) for f in('dataset','retired') for l in open(f'data/{f}.jsonl')]:   # retired: no longer practised, kept for the copy check
        if not r.get('synthetic'): by[r['mod']].append(r)
    M={m['title']:m for m in json.load(open('data/mods.json')) if not m['reject']}; bad=0
    with ThreadPoolExecutor(6) as ex:
        for t,f in [(t,ex.submit(one,M[t],v)) for t,v in by.items()]:
            try: print(*f.result())
            except Exception as e: bad+=1; print('FAILED',t,repr(e))
    sys.exit(f'{bad} mods failed; run again to retry' if bad else 0)
