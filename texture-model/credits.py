"""Write data/CREDITS.md from the dataset"""
import json,collections,re,pathlib
R=[json.loads(l) for l in open('data/dataset.jsonl')]; M={m['title']:m for m in json.load(open('data/mods.json')) if not m['reject']}; 
def holder(m):
    f=pathlib.Path(f"data/licenses/{m.get('slug')}.txt"); q=re.search(r'Copyright \(c\) [\d\-, ]*(.+)',f.read_text('utf8','ignore')) if f.exists() else None
    return q[1].strip() if q else 'unknown (see project page)'
c=collections.Counter(r['mod'] for r in R)
miss=[k for k,m in M.items() if m['title'] in c and not pathlib.Path('data/licenses/'+m['slug']+'.txt').exists()]
o=['# Training texture credits','','Every texture in `images/` comes from one of these projects. Per-file sources are in `dataset.jsonl`.','']
for k,n in c.most_common():
    r=next(x for x in R if x['mod']==k); m=M.get(k,{}); o.append(f"- **{k}** by {', '.join(r['authors']) or holder(m)}: {n} textures, {r['license']}, [project]({r['source']})"+(f", version {m['version']}, [source]({m['source']})" if m.get('source') else ''))
o+=['','No license text was found in the mod file or repository for these (the license is only declared on the project page), so check them before publishing: '+', '.join(miss)] if miss else []
open('data/CREDITS.md','w',encoding='utf-8').write('\n'.join(o)+'\n'); print(len(c),'sources')
