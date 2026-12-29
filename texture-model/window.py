"""The texture generator in its own window. Closing the window quits the program. Double-click the desktop shortcut, or: pythonw window.py"""
import os,pathlib,shutil,subprocess,sys,threading,time,traceback,urllib.request,json,webbrowser
HERE=pathlib.Path(__file__).resolve().parent; os.chdir(HERE); sys.path.insert(0,str(HERE)); PROFILE=HERE/'.window'; PROFILE.mkdir(exist_ok=True)
if sys.stdout is None or '--log' in sys.argv: sys.stdout=sys.stderr=open(PROFILE/'log.txt','w',encoding='utf-8',buffering=1)  # pythonw has no console
def show(port):
    url=f'http://127.0.0.1:{port}/'
    for b in [shutil.which('msedge')]+[os.path.join(os.environ.get(v,''),p) for p in(r'Microsoft\Edge\Application\msedge.exe',r'Google\Chrome\Application\chrome.exe') for v in('ProgramFiles(x86)','ProgramFiles','LOCALAPPDATA')]:
        if b and os.path.isfile(b): subprocess.Popen([b,f'--app={url}',f'--user-data-dir={PROFILE/"browser"}','--window-size=1180,900','--no-first-run','--no-default-browser-check','--disable-background-mode']); return
    webbrowser.open(url)
def running():
    """port of a copy that is already open, so a second double-click just opens another window"""
    try:
        p=int((PROFILE/'port').read_text()); r=json.load(urllib.request.urlopen(f'http://127.0.0.1:{p}/status',timeout=2)); return p if r.get('app')=='texture-generator' else None
    except Exception: return None
def main():
    p=running()
    if p: return show(p)
    import app
    sv=app.Server(('127.0.0.1',0),app.H); port=sv.server_address[1]; (PROFILE/'port').write_text(str(port)); threading.Thread(target=sv.serve_forever,daemon=True).start()
    m=app.models()
    if not m: raise SystemExit('No model found in runs/ or preview/.')
    show(port); t0=time.time(); threading.Thread(target=app.use,args=(m[0]['file'],),daemon=True).start()
    while True:  # quit a few seconds after the last window closes (a reload reconnects sooner than that)
        time.sleep(1)
        if app.OPEN==0 and time.time()-(app.SEEN or t0+120)>6:
            with app.RATE: (PROFILE/'port').unlink(missing_ok=True); print('window closed'); sys.stdout.flush(); os._exit(0)
if __name__=='__main__':
    try: main()
    except BaseException as e:
        traceback.print_exc()
        if e.__class__ is not SystemExit or e.code:
            import ctypes; ctypes.windll.user32.MessageBoxW(0,f'{e}\n\nDetails: {PROFILE/"log.txt"}','Texture generator could not start',0x10)
