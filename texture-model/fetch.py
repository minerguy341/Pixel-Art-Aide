"""Download the candidate mods (pinned by hash) and scan their licence texts. usage: fetch.py CAND.json JARDIR"""
import json,sys,urllib.request,urllib.parse,re,io,zipfile,hashlib,pathlib,time
from concurrent.futures import ThreadPoolExecutor
def raw(u,t=60):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'texture-license-survey/0.1'}),timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code==404: raise
            err=e; time.sleep(2)
        except Exception as e: err=e; time.sleep(2)
    raise err
BAD=re.compile(r'all rights reserved|(assets?|textures?|art)\b[^.\n]{0,80}\b(not (be|covered|licensed)|except|permission|cc[- ]by|reserved)',re.I)
SKIP={'dramatic-doors':'taller copies of doors from other sources','farmers-delight-refabricated':'port of farmers-delight','farmers-delight-fabric':'port of farmers-delight'}
def one(p):
    s=p['slug']; r={'slug':s,'title':p['title'],'license':p['license']['id'],'page':'https://modrinth.com/mod/'+s,'source':p.get('source_url'),'reject':SKIP.get(s)}
    if r['reject']: return r
    try:
        texts=[('project page',p.get('body') or '')]
        m=re.match(r'https?://github\.com/([^/]+)/([^/#?]+)',p.get('source_url') or '')
        for f in('LICENSE','LICENSE.md','LICENSE.txt','LICENSE_ASSETS','README.md') if m else ():
            try: texts.append((f,raw(f"https://raw.githubusercontent.com/{m[1]}/{m[2].removesuffix('.git')}/HEAD/{f}",10).decode('utf8','ignore')))
            except Exception: pass
        r['authors']=[t['user']['username'] for t in json.loads(raw(f"https://api.modrinth.com/v2/project/{p['id']}/members"))]
        v=json.loads(raw(f"https://api.modrinth.com/v2/project/{p['id']}/version"))[0]; f=next((x for x in v['files'] if x['primary']),v['files'][0])
        if f['size']>120e6: r['reject']='file too large'; return r
        d=raw(f['url'],100); assert hashlib.sha512(d).hexdigest()==f['hashes']['sha512']
        r.update(version=v['version_number'],mc=v['game_versions'][-1],url=f['url'],sha512=f['hashes']['sha512'])
        z=zipfile.ZipFile(io.BytesIO(d))
        r['textures']=sum(bool(re.match(r'^assets/(?!minecraft/)[^/]+/textures/(blocks?|items?)/.*\.png$',n)) for n in z.namelist())
        for i in z.infolist():
            b=i.filename.rsplit('/',1)[-1].lower()
            if i.file_size<1e6 and (re.match(r'(licen[sc]e|copying|credits|readme)',b) or b in('mods.toml','neoforge.mods.toml','fabric.mod.json')): texts.append((b,z.read(i).decode('utf8','ignore')))
        for n,t in texts:
            m=BAD.search(t)
            if m: r['reject']='licence wording: '+n+': '+' '.join(m[0].split())[:100]; return r
        if not r['textures']: r['reject']='no block/item textures'; return r
        (pathlib.Path(sys.argv[2])/(s+'.jar')).write_bytes(d)
    except Exception as e: r['reject']='error '+repr(e)[:80]
    return r
if __name__=='__main__':
    c=sorted({h['slug'] for h in json.load(open(sys.argv[1]))}|{'mekanism','tinkers-construct'})
    P=[p for i in range(0,len(c),70) for p in json.loads(raw('https://api.modrinth.com/v2/projects?'+urllib.parse.urlencode({'ids':json.dumps(c[i:i+70])})))]
    with ThreadPoolExecutor(8) as ex: R=list(ex.map(one,P))
    json.dump(R,open('data/mods.json','w'),indent=1)
    for r in R:
        if not r['reject']: print(r['slug'],r['license'],r['mc'],r['textures'])
    print([(r['slug'],r['reject']) for r in R if r['reject'] and 'error' in r['reject']])
