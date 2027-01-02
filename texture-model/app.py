"""Local web page: python app.py [model.pt]  then open http://localhost:7860   (window.py shows the same page in its own window)"""
import base64,io,json,pathlib,sys,threading,time,feedback
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
HERE=pathlib.Path(__file__).parent; LOCK=threading.Lock(); RATE=threading.Lock()
S=dict(app='texture-generator',model='',ready=False,error=''); G=None; OPEN=0; SEEN=0.  # G: {'item': model, 'block': model}, often one model twice. OPEN: pages connected now; SEEN: when that last changed
PAIR={'preview':dict(item='preview/round13.pt',block='preview/round8.pt')}  # one choice in the list, two models: the owner's pick after blind test 11
def models():
    """[(file, label, sizes)], best choice first. Sizes come from the sample sheets training writes."""
    L=[]
    for d in sorted((p for p in pathlib.Path('runs').glob('*') if (p/'best.pt').exists()),key=lambda p:-(p/'best.pt').stat().st_mtime):
        z=[s for s in(16,32,64) if any(d.glob(f'sample_{s}_*.png'))] or [16]
        L+=[dict(file=(d/f).as_posix(),label=f'{d.name}: {t}',sizes=z) for f,t in(('best.pt','more variety'),('last.pt','cleaner, more copies')) if (d/f).exists()]
    L+=[dict(file=k,label='small preview: round 13 for items, round 8 for blocks',sizes=[16]) for k,p in PAIR.items() if all(pathlib.Path(f).exists() for f in p.values())]
    return L+[dict(file=f'preview/{n}.pt',label=f'small preview: {n}',sizes=[16]) for n in('round13','round12','round11','round10','round9','round8','round7','round5','varied','sharp') if pathlib.Path(f'preview/{n}.pt').exists()]
def use(f):
    """load a model, or a pair; the text encoder and the practice pictures are kept when switching"""
    global G
    with LOCK:
        S.update(model=f,ready=False,error='')
        try:
            from generate import Gen
            p=PAIR.get(f,dict(item=f,block=f)); old=G and G['item']; g={}
            for n in dict.fromkeys(p.values()): g[n]=Gen(n,text=old and old.t); g[n].ref=old.ref if old else g[n].ref; old=g[n]
            G={k:g[n] for k,n in p.items()}; S['ready']=True
        except Exception as e: S['error']=f'Could not load {f}: {e}'; print(repr(e),file=sys.stderr)
def url(im): b=io.BytesIO(); im.save(b,'PNG'); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
class H(BaseHTTPRequestHandler):
    def send(s,c,t,b): s.send_response(c); s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.send_header('Cache-Control','no-store'); s.end_headers(); s.wfile.write(b)
    def js(s,o): s.send(200,'application/json',json.dumps(o).encode())
    def do_GET(s):
        if s.path=='/': s.send(200,'text/html; charset=utf-8',(HERE/'page.html').read_bytes())
        elif s.path=='/icon.png': s.send(200,'image/png',(HERE/'icon.png').read_bytes())
        elif s.path=='/status': s.js({**S,'models':models(),'counts':feedback.counts()})
        elif s.path=='/alive': s.alive()
        else: s.send(404,'text/plain',b'not found')
    def alive(s):
        """stays connected while a page is open, so window.py knows when to quit"""
        global OPEN,SEEN
        s.send_response(200); s.send_header('Content-Type','text/event-stream'); s.end_headers()
        with RATE: OPEN+=1; SEEN=time.time()
        try:
            while True: s.wfile.write(b': hi\n\n'); s.wfile.flush(); time.sleep(1)
        except OSError: pass
        finally:
            with RATE: OPEN-=1; SEEN=time.time()
    def do_POST(s):
        try:
            if s.headers.get('Content-Type')!='application/json': raise ValueError('JSON only')
            q=json.loads(s.rfile.read(min(100000,int(s.headers['Content-Length']))))
            if s.path=='/rate':
                with RATE: feedback.save(q); c=feedback.counts()
                return s.js(c)
            if s.path=='/model':
                if q['file'] not in [m['file'] for m in models()]: raise ValueError('unknown model')
                use(q['file']); return s.js(S)
            if s.path!='/gen': return s.send(404,'text/plain',b'not found')
            size=int(q['size']); prompt=str(q['prompt']).strip()[:400]
            if size not in(16,32,64) or not prompt: raise ValueError('Type a prompt first')
            from PIL import Image; from generate import hexes; from copycheck import words,marked
            mine=hexes(q.get('colors',[])); block=q['type']=='block'
            with LOCK:
                if not S['ready']: raise ValueError(S['error'] or 'The model is still loading')
                k='block' if block else 'item'; g=G[k]; name=PAIR.get(S['model'],{}).get(k,S['model']); L=g(prompt,size,k,max(1,min(32,int(q['count']))),int(q['seed']),float(q['cfg']),30,max(2,min(64,int(q['palette']))) if q.get('palette') else 'auto',mine,bool(q.get('only')))
            o=[]; old=feedback.read()
            for im in L:
                r=g.closest(im,block,prompt); t=dict(png=url(im),rated=old.get(feedback.key(im,prompt)),item='bucket' in im.info,model=name)
                if r: w=words(r); p=Image.fromarray(r['picture'].astype('uint8')); t.update(copy=r['verdict'] in('copy','recolour'),title=w[0],words=w[1][0].upper()+w[1][1:],near=f"{r['row']['name']} ({r['row']['mod']})",pics=[url(im),url(p),url(marked(im,r))])
                else: t.update(copy=False,title='Not from training',near=f"Mojang's {im.info['bucket']} + generated fluid, from your game file")
                o.append(t)
            s.js(o)
        except Exception as e: s.send(400,'text/plain; charset=utf-8',(str(e) or repr(e)).encode())
    def log_message(s,*a): pass
class Server(ThreadingHTTPServer):
    daemon_threads=True; allow_reuse_address=False  # on Windows, reuse would let two copies share one port
if __name__=='__main__':
    sv=Server(('127.0.0.1',7860),H); threading.Thread(target=use,args=(sys.argv[1] if len(sys.argv)>1 else models()[0]['file'],),daemon=True).start()
    print('open http://localhost:7860'); sv.serve_forever()
