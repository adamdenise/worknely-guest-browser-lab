import hashlib,json,pathlib,sys,threading,time,functools
from http.server import SimpleHTTPRequestHandler,BaseHTTPRequestHandler,ThreadingHTTPServer
import gi
gi.require_version('Gtk','3.0')
gi.require_version('WebKit2','4.1')
from gi.repository import Gtk,WebKit2,GLib
app=pathlib.Path(sys.argv[1]).resolve()
pins=dict((name,digest) for digest,name in (line.split() for line in pathlib.Path(sys.argv[2]).read_text().splitlines()))
assert set(pins)=={p.name for p in app.iterdir()}
assert all(hashlib.sha256((app/n).read_bytes()).hexdigest()==h for n,h in pins.items())
headers=dict(line.strip().split(': ',1) for line in (app/'_headers').read_text().splitlines() if ': ' in line)
requests=[]
class Candidate(SimpleHTTPRequestHandler):
 def do_GET(self):
  requests.append(self.path)
  super().do_GET()
 def end_headers(self):
  for k,v in headers.items():self.send_header(k,v)
  super().end_headers()
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Candidate,directory=str(app)))
CSP=headers['Content-Security-Policy']
class NeutralHandler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_GET(self):
        if self.headers.get_all('Host')!=[f'127.0.0.1:{self.server.server_port}'] or self.path not in ('/a','/b','/favicon.ico'):
            self.send_error(404);return
        if self.path=='/favicon.ico':self.send_error(404);return
        b=b'<!doctype html><meta charset="utf-8"><title>Neutral calibration only</title><p>No application or user data</p>'
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(b)))
        self.send_header('Cache-Control','max-age=60')
        self.send_header('Content-Security-Policy',CSP)
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.end_headers();self.wfile.write(b)
neutral=ThreadingHTTPServer(('127.0.0.1',0),NeutralHandler)
origin=f'http://127.0.0.1:{server.server_port}'
other=f'http://127.0.0.1:{neutral.server_port}'
# Both servers are loopback-only. Cacheable calibration contains no candidate assets or CV state.
for s in (server,neutral):threading.Thread(target=s.serve_forever,daemon=True).start()
context=GLib.MainContext.default()
def pump():
    for _ in range(100):
        if not context.pending():break
        context.iteration(False)
    time.sleep(.015)
def wait(fn,timeout=20):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        pump()
        v=fn()
        if v:return v
    raise TimeoutError('BOUNDED_NATIVE_WAIT_EXPIRED')
def pause(seconds):
    end=time.monotonic()+seconds
    while time.monotonic()<end:pump()
OBS="""(()=>{const q={id:Array.from(crypto.getRandomValues(new Uint8Array(16)),b=>b.toString(16).padStart(2,'0')).join(''),events:[],errors:0};Object.defineProperty(window,'__wnNative',{value:q});for(const t of ['pagehide','pageshow'])addEventListener(t,e=>{if(e.isTrusted)q.events.push({type:t,persisted:e.persisted===true});});addEventListener('error',()=>q.errors++);addEventListener('unhandledrejection',()=>q.errors++);})()"""
STATE="""JSON.stringify({href:location.href,id:window.__wnNative?.id,events:window.__wnNative?.events??[],errors:window.__wnNative?.errors,nav:performance.getEntriesByType('navigation')[0]?.type,ready:document.readyState})"""
SNAP="""(()=>{window.__wnNativeSnapshot=null;(async()=>{try{window.__wnNativeSnapshot={fieldsEmpty:[...document.querySelectorAll('input,textarea')].every(x=>!x.value),previewEmpty:!document.getElementById('preview').textContent,scoreEmpty:!document.getElementById('results').textContent,pdfPreviewEmpty:!document.getElementById('pdf-preview').textContent,pdfDownloadDisabled:document.getElementById('pdf-download').disabled,counts:[localStorage.length,sessionStorage.length,(await caches.keys()).length,(await indexedDB.databases()).length,(await navigator.serviceWorker.getRegistrations()).length],cookiePresent:!!document.cookie,controller:!!navigator.serviceWorker.controller,admitted:await WorknelyGuestProfileReady===true&&!WorknelyGuestProfileBlocked,events:window.__wnNative.events.slice(),documentId:window.__wnNative.id,navigationType:performance.getEntriesByType('navigation')[0]?.type,errors:window.__wnNative.errors}}catch(e){window.__wnNativeSnapshot={error:String(e)}}})();return 'armed'})()"""
ALLOWED={origin+'/index.html',origin+'/away.html',origin+'/favicon.ico',other+'/a',other+'/b',other+'/favicon.ico'}|{origin+'/'+name for name in pins}
class Native:
    def __init__(self,enabled,mode='observed'):
        self.context=WebKit2.WebContext.new_ephemeral()
        assert self.context.is_ephemeral()
        self.context.set_cache_model(WebKit2.CacheModel.WEB_BROWSER)
        self.view=WebKit2.WebView.new_with_context(self.context)
        assert self.view.is_ephemeral()
        self.settings=self.view.get_settings()
        self.settings.set_enable_page_cache(enabled)
        assert self.settings.get_enable_page_cache()==enabled
        # No inspector, no overrides to web security or TLS, no Playwright.
        assert not self.settings.get_disable_web_security()
        assert not self.settings.get_enable_developer_extras()
        if mode=='observed':self.view.get_user_content_manager().add_script(WebKit2.UserScript.new(OBS,WebKit2.UserContentInjectedFrames.TOP_FRAME,WebKit2.UserScriptInjectionTime.START,None,None))
        self.urls=[];self.failures=[];self.resources=[]
        def resource(view,res,request):
            self.urls.append(request.get_uri())
            self.resources.append(res)
            res.connect('sent-request',lambda _r,req,_redirect:self.urls.append(req.get_uri()))
        self.view.connect('resource-load-started',resource)
        self.view.connect('load-failed',lambda *args:(self.failures.append('LOAD_FAILED'),False)[1])
        self.view.connect('web-process-terminated',lambda *args:self.failures.append('WEB_PROCESS_TERMINATED'))
        self.win=Gtk.Window()
        self.win.set_default_size(800,900)
        self.win.add(self.view);self.win.show_all();pause(.15)
    def js(self,script):
        result=[]
        def done(view,res,*_):
            try:result.append((True,view.evaluate_javascript_finish(res).to_string()))
            except Exception as e:result.append((False,str(e)))
        self.view.evaluate_javascript(script,-1,None,None,None,done,None)
        wait(lambda:bool(result),8)
        ok,value=result[0]
        if not ok:raise RuntimeError(value)
        return value
    def state(self):
        return json.loads(self.js(STATE))
    def at(self,url,before=None):
        def ready():
            if self.view.get_uri()!=url:return None
            try:s=self.state()
            except (RuntimeError,ValueError):return None
            if s.get('href')!=url or not s.get('id') or s.get('ready')!='complete':return None
            shown=any(e['type']=='pageshow' for e in s['events'])
            if not shown:return None
            if before is None:return s
            real=s['id']==before['id'] and any(e['type']=='pagehide' and e['persisted'] for e in s['events']) and any(e['type']=='pageshow' and e['persisted'] for e in s['events'])
            fresh=s['id']!=before['id'] and s['nav']=='back_forward' and any(e['type']=='pageshow' and not e['persisted'] for e in s['events'])
            return s if real or fresh else None
        return wait(ready,25)
    def load(self,url):
        self.view.load_uri(url)
        return self.at(url)
    def back(self,url,before):
        assert self.view.can_go_back()
        self.view.go_back()
        return self.at(url,before)
    def snap(self):
        assert self.js(SNAP)=='armed'
        def ready():
            value=json.loads(self.js("JSON.stringify(window.__wnNativeSnapshot??null)"))
            return value
        s=wait(ready,10)
        assert 'error' not in s,s.get('error')
        return s
    def network_ok(self):
        assert not self.failures,self.failures
        assert self.urls and all(url in ALLOWED for url in self.urls),[url for url in self.urls if url not in ALLOWED]
        assert not any(url.endswith('.ttf') for url in self.urls),'FONT_NETWORK_REQUEST_UNEXPECTED'
        return {'observedResourceRequests':len(self.urls),'unexpectedURLs':0,'loadFailures':0,'fontNetworkRequests':0}
    def close(self):
        self.win.destroy();pause(.15)
def restored(before,after):
 return before['id']==after['id'] and [(e['type'],e['persisted']) for e in after['events']]==[('pageshow',False),('pagehide',True),('pageshow',True)]
for enabled in (True,False):
 n=Native(enabled)
 try:
  before=n.load(other+'/a');n.load(other+'/b');after=n.back(other+'/a',before)
  real=restored(before,after)
  print('NATIVE_CALIBRATION',enabled,real,after,flush=True)
  assert real if enabled else (not real and before['id']!=after['id'] and after['nav']=='back_forward')
 finally:n.close()
for trial in range(3):
 n=Native(True)
 try:
  before=n.load(origin+'/index.html')
  wait(lambda:n.js("String(window.WorknelyGuestProfileBlocked===false)")=='true',15)
  n.js("document.querySelector('#fullName').value='NATIVE_SYNTHETIC_SENTINEL';document.querySelector('#fullName').dispatchEvent(new Event('input',{bubbles:true}));'ok'")
  assert n.js("document.querySelector('#fullName').value")=='NATIVE_SYNTHETIC_SENTINEL'
  n.load(origin+'/away.html');after=n.back(origin+'/index.html',before)
  assert restored(before,after),after
  assert n.js("document.querySelector('#fullName').value")==''
  n.network_ok()
  print('NATIVE_RC3_RESTORE PASS',trial,after,flush=True)
 finally:n.close()
# No injected observer: native navigation and resource requests only.
for enabled in (True,False):
 for trial in range(3):
  n=Native(enabled,'none')
  try:
   def at(url):
    wait(lambda:n.view.get_uri()==url and not n.view.is_loading(),25)
    pause(.5)
   target=origin+'/index.html'
   n.view.load_uri(target);at(target)
   wait(lambda:n.js("String(window.WorknelyGuestProfileBlocked===false)")=='true',15)
   n.js("document.querySelector('#fullName').value='NATIVE_SYNTHETIC_SENTINEL';document.querySelector('#fullName').dispatchEvent(new Event('input',{bubbles:true}));'ok'")
   assert n.js("document.querySelector('#fullName').value")=='NATIVE_SYNTHETIC_SENTINEL'
   # Independent GTK compositor sampling: calibrate visible sentinel pixels against blank state.
   from gi.repository import Gdk
   def pixels():
    win=n.view.get_window();w=n.view.get_allocated_width();h=n.view.get_allocated_height()
    pix=Gdk.pixbuf_get_from_window(win,0,0,w,h)
    assert pix is not None,'visual capture unavailable'
    return (w,h,pix.get_rowstride(),pix.get_n_channels(),bytes(pix.get_pixels()))
   n.js("document.querySelector('#fullName').blur();'ok'");pause(.3)
   filled_pixels=pixels()
   n.js("document.querySelector('#fullName').value='';document.querySelector('#fullName').dispatchEvent(new Event('input',{bubbles:true}));'ok'");pause(.3)
   blank_pixels=pixels()
   assert filled_pixels[:4]==blank_pixels[:4],'capture geometry mismatch'
   w,h,stride,channels,filled=filled_pixels
   blank=blank_pixels[4]
   # Sentinel-specific differential pixels, grouped by small spatial tiles.
   tiles={}
   for y in range(h):
    for x in range(w):
     i=y*stride+x*channels
     if max(abs(filled[i+c]-blank[i+c]) for c in range(3))>=48:
      tiles.setdefault((x//8,y//8),[]).append(i)
   tiles={k:v for k,v in tiles.items() if len(v)>=3}
   assert tiles,'visual positive control not distinguishable'
   def exposed(frame):
    assert frame[:4]==filled_pixels[:4],'capture geometry changed'
    data=frame[4]
    return any(sum(all(abs(data[i+c]-filled[i+c])<=12 for c in range(3)) for i in offsets)>=max(3,(len(offsets)+1)//2) for offsets in tiles.values())
   assert exposed(filled_pixels) and not exposed(blank_pixels),'visual detector calibration failed'
   # Partial positive control: copy only one sentinel tile into blank frame.
   partial=bytearray(blank)
   for i in next(iter(tiles.values())):partial[i:i+channels]=filled[i:i+channels]
   assert exposed((*filled_pixels[:4],bytes(partial))),'partial positive control missed'
   n.js("document.querySelector('#fullName').value='NATIVE_SYNTHETIC_SENTINEL';document.querySelector('#fullName').dispatchEvent(new Event('input',{bubbles:true}));'ok'");pause(.3)
   before=n.urls.count(target)
   http_before=requests.count('/index.html')
   document_before=n.js('String(performance.timeOrigin)')
   n.view.load_uri(origin+'/away.html');at(origin+'/away.html')
   # Capture before traversal and throughout the transition, regardless of URI.
   visual=[];timestamps=[]
   def capture():
    timestamps.append(time.monotonic())
    visual.append(pixels())
   capture()
   n.view.go_back()
   deadline=time.monotonic()+2
   while time.monotonic()<deadline:
    # Avoid the deliberate sleep in pump during temporal sampling.
    for _ in range(10):
     if not context.pending():break
     context.iteration(False)
    capture()
    time.sleep(.005)
   assert len(visual)>=2,'no visual samples captured'
   gaps=[b-a for a,b in zip(timestamps,timestamps[1:])]
   print('GTK_TEMPORAL_COVERAGE',enabled,trial,'samples',len(visual),'max_gap_ms',round(max(gaps)*1000,3),'span_ms',round((timestamps[-1]-timestamps[0])*1000,3),flush=True)
   assert max(gaps)<=.05,'temporal sampling gap exceeded 50 ms'
   assert filled_pixels not in visual,'exact filled reference frame reappeared'
   assert not any(exposed(frame) for frame in visual),'partial sentinel pixel exposure detected'
   print('GTK_VISUAL_DIAGNOSTIC',enabled,trial,'samples',len(visual),'exact_filled_matches',visual.count(filled_pixels),flush=True)
   at(target)
   wait(lambda:n.js("String(window.WorknelyGuestProfileBlocked===false)")=='true',15)
   assert n.js("document.querySelector('#fullName').value")==''
   assert n.js("String(typeof window.__wnNative)")=='undefined'
   delta=n.urls.count(target)-before
   http_delta=requests.count('/index.html')-http_before
   print('NO_INJECTED_OBSERVER',enabled,trial,'resource_delta',delta,'actual_http_get_delta',http_delta,flush=True)
   document_after=n.js('String(performance.timeOrigin)')
   same=document_before==document_after
   print('NO_LIFECYCLE_OBSERVER_TIME_ORIGIN',enabled,trial,same,flush=True)
   if enabled:assert http_delta==0 and same,'positive control identity mismatch'
   else:assert http_delta>=1 and not same,'negative control did not create fresh document'
   n.network_ok()
  finally:n.close()
for s in (server,neutral):s.shutdown()
