"""Local web page: python app.py  then open http://localhost:7860"""
import base64,io,json,sys,threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from generate import Gen; from copycheck import words,marked; from PIL import Image
G=Gen(sys.argv[1] if len(sys.argv)>1 else 'runs/v1/best.pt'); LOCK=threading.Lock()
PAGE='''<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Texture generator</title>
<style>*{box-sizing:border-box}body{font:16px system-ui;margin:0;padding:16px;background:#23262b;color:#eee;max-width:960px;margin:auto}form{display:flex;flex-wrap:wrap;gap:10px;align-items:end}label{display:grid;gap:4px;font-size:13px;color:#b9bec6}input,select,button{font:inherit;padding:9px;border-radius:6px;border:1px solid #4a505a;background:#2f333a;color:#eee}#p{width:100%}label.w{flex:1 0 100%}label.n input{width:84px}button{background:#4f8a3c;border:0;cursor:pointer}button:disabled{opacity:.5}#o{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px;margin-top:18px}.c{background:#2f333a;border-radius:8px;padding:8px;font-size:12px}.t{width:100%;aspect-ratio:1;image-rendering:pixelated;background-color:#5a5a6e;background-repeat:no-repeat;background-size:100%}.t.b{background-repeat:repeat;background-size:33.334%}.c a{color:#9fd08a}.warn{color:#ffb86b}.k{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:8px 0 4px}.k figure{margin:0}.k img{display:block;width:100%;image-rendering:pixelated;background:#5a5a6e}.k figcaption{color:#b9bec6;margin-top:3px;line-height:1.25}</style>
<h1>Texture generator</h1><form id=f><label class=w>Prompt<input id=p name=prompt required placeholder="mossy obsidian bricks with purple cracks"></label>
<label>Type<select name=type><option value=block>Block (tiles)<option value=item>Item</select></label><label>Size<select name=size><option>16<option>32<option>64</select></label>
<label class=n>Count<input name=count type=number value=8 min=1 max=32></label><label class=n>Seed<input name=seed type=number value=0></label><label class=n>Colors<input name=palette type=number placeholder=auto title="Empty = like Minecraft: few colours, few stray pixels" min=2 max=64></label><label class=n>Prompt strength<input name=cfg type=number value=3 step=.5 min=1 max=12></label><button>Generate</button></form><p id=s role=status></p><div id=o></div>
<script>f.onsubmit=async e=>{e.preventDefault();const b=f.querySelector('button');b.disabled=true;s.textContent='Generating…';try{const q=Object.fromEntries(new FormData(f));const r=await fetch('/gen',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(q)});if(!r.ok)throw Error(await r.text());const L=await r.json();o.replaceChildren(...L.map((x,i)=>{const d=document.createElement('div');d.className='c';const t=document.createElement('div');t.className='t'+(q.type=='block'&&!x.item?' b':'');t.style.backgroundImage=`url(${x.png})`;const a=document.createElement('a');a.href=x.png;a.download=`${q.prompt.replace(/\\W+/g,'_')}_${+q.seed+i}.png`;a.textContent='Download';const add=(p,e,v,c)=>{const n=document.createElement(e);if(v)n.textContent=v;if(c)n.className=c;p.append(n);return n};d.append(t,a);add(d,'div',x.title+': '+x.near,x.copy?'warn':'');if(x.pics){const k=add(d,'div','','k');x.pics.forEach((u,j)=>{const g=add(k,'figure'),z=add(g,'img'),w=['This result','Practice picture','Different pixels'][j];z.src=u;z.alt=w;add(g,'figcaption',w)});add(d,'div',x.words)}return d}));s.textContent=L.length+' textures'}catch(x){s.textContent='Failed: '+x.message}b.disabled=false}</script>'''
def url(im): b=io.BytesIO(); im.save(b,'PNG'); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
class H(BaseHTTPRequestHandler):
    def send(s,c,t,b): s.send_response(c); s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s.send(200,'text/html; charset=utf-8',PAGE.encode()) if s.path=='/' else s.send(404,'text/plain',b'not found')
    def do_POST(s):
        try:
            if s.headers.get('Content-Type')!='application/json': raise ValueError('JSON only')
            q=json.loads(s.rfile.read(min(20000,int(s.headers['Content-Length'])))); size=int(q['size']); assert size in(16,32,64)
            with LOCK: L=G(str(q['prompt'])[:400],size,'block' if q['type']=='block' else 'item',max(1,min(32,int(q['count']))),int(q['seed']),float(q['cfg']),30,max(2,min(64,int(q['palette']))) if q.get('palette') else 'auto')
            o=[]
            for im in L:
                r=G.closest(im,q['type']=='block',q['prompt']); t=dict(png=url(im),item='bucket' in im.info)
                if r: w=words(r); p=Image.fromarray(r['picture'].astype('uint8')); t.update(copy=r['verdict'] in('copy','recolour'),title=w[0],words=w[1][0].upper()+w[1][1:],near=f"{r['row']['name']} ({r['row']['mod']})",pics=[url(im),url(p),url(marked(im,r))])
                else: t.update(copy=False,title='Not from training',near="Mojang's bucket + generated fluid, from your game file")
                o.append(t)
            s.send(200,'application/json',json.dumps(o).encode())
        except Exception as e: s.send(400,'text/plain',repr(e).encode())
    def log_message(s,*a): pass
if __name__=='__main__': print('open http://localhost:7860'); ThreadingHTTPServer(('127.0.0.1',7860),H).serve_forever()
