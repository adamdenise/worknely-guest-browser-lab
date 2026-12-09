"""Independent diagnostic harness. No candidate files or production endpoints."""
import argparse
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import urlopen
import diagnostic as fixture

OBS = """(()=>{const q={id:Array.from(crypto.getRandomValues(new Uint8Array(16)),b=>b.toString(16).padStart(2,'0')).join(''),events:[]};Object.defineProperty(window,'__wnCalibration',{value:q});const doc=document;for(const kind of ['pagehide','pageshow'])addEventListener(kind,e=>{if(q.events.length<16)q.events.push({kind,trusted:e.isTrusted,persisted:e.persisted===true,sameDocument:document===doc});});})()"""
NEUTRAL_STATE = """JSON.stringify({id:window.__wnCalibration?.id,events:window.__wnCalibration?.events??[],nav:performance.getEntriesByType('navigation')[0]?.type,ready:document.readyState})"""
FIXTURE_STATE = """document.getElementById('evidence')?.textContent || 'null'"""
class NeutralHandler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_GET(self):
        if self.path not in ('/a','/b','/favicon.ico') or self.headers.get_all('Host') not in ([f'localhost:{self.server.server_port}'],[f'127.0.0.1:{self.server.server_port}']):
            self.send_error(404);return
        body=b'<!doctype html><meta charset="utf-8"><title>Neutral BFCache calibration</title><p>No application or user data</p>'
        self.send_response(200)
        for k,v in {'Content-Type':'text/html; charset=utf-8','Content-Length':str(len(body)),'Cache-Control':'max-age=60','Content-Security-Policy':"default-src 'none'; frame-ancestors 'none'; base-uri 'none'",'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'}.items():self.send_header(k,v)
        self.end_headers();self.wfile.write(body)

def initial(s):
    return bool(s and s.get('id') and s.get('events')==[{'kind':'pageshow','trusted':True,'persisted':False,'sameDocument':True}])
def strict(before,after):
    events=after.get('events',[])
    return bool(initial(before) and before['id']==after.get('id') and len(events)==3 and [(e['kind'],e['persisted']) for e in events]==[('pageshow',False),('pagehide',True),('pageshow',True)] and all(e['trusted'] is True and e['sameDocument'] is True for e in events))
def fresh(before,after,nav='back_forward'):
    return bool(initial(before) and initial(after) and before['id']!=after['id'] and after.get('nav',after.get('navigationType'))==nav)
def terminal(before,after,nav='back_forward'):
    return bool(after and (strict(before,after) or fresh(before,after,nav)))
def wait(fn,pump=lambda:None,seconds=25):
    deadline=time.monotonic()+seconds
    while time.monotonic()<deadline:
        pump()
        v=fn()
        if v:return v
        time.sleep(.025)
    raise TimeoutError('BOUNDED_DIAGNOSTIC_WAIT_EXPIRED')

class Chromium:
    def __init__(self,pw,enabled,observe,allowed):
        opts={'headless':False,'channel':'chromium'}
        if enabled:opts['ignore_default_args']=['--disable-back-forward-cache']
        self.browser=pw.chromium.launch(**opts);self.version=self.browser.version
        self.ctx=self.browser.new_context()
        if observe:self.ctx.add_init_script(OBS)
        self.page=self.ctx.new_page();self.urls=[];self.errors=[];self.allowed=allowed
        self.ctx.on('request',lambda r:self.urls.append(r.url))
        self.ctx.on('requestfailed',lambda r:self.errors.append('REQUEST_FAILED:'+r.url))
        self.page.on('pageerror',lambda e:self.errors.append(str(e)))
    def js(self,s):return self.page.evaluate(s)
    def load(self,url):self.page.goto(url,wait_until='load')
    def back(self,url):self.page.evaluate('history.back()');self.page.wait_for_url(url,wait_until='commit',timeout=15000)
    def reload(self):self.page.reload(wait_until='load')
    def mark(self):self.page.locator('#mark').click()
    def state(self,url,neutral,before=None,nav='back_forward'):
        def ready():
            try:
                if self.page.url!=url:return None
                s=json.loads(self.js(NEUTRAL_STATE if neutral else FIXTURE_STATE))
                if not s:return None
                if before is None:return s if initial(s) else None
                return s if terminal(before,s,nav) else None
            except Exception:return None
        return wait(ready)
    def net(self):return {'requests':len(self.urls),'unexpected':sorted(set(self.urls)-self.allowed),'errors':self.errors}
    def close(self):self.ctx.close();self.browser.close()

class Native:
    def __init__(self,enabled,observe,allowed):
        import gi
        gi.require_version('Gtk','3.0');gi.require_version('WebKit2','4.1')
        from gi.repository import Gtk,WebKit2,GLib
        self.Gtk,self.W,self.GLib=Gtk,WebKit2,GLib
        self.context=WebKit2.WebContext.new_ephemeral()
        assert self.context.is_ephemeral()
        self.context.set_cache_model(WebKit2.CacheModel.WEB_BROWSER)
        self.view=WebKit2.WebView.new_with_context(self.context)
        assert self.view.is_ephemeral()
        settings=self.view.get_settings();settings.set_enable_page_cache(enabled)
        assert settings.get_enable_page_cache()==enabled and not settings.get_disable_web_security() and not settings.get_enable_developer_extras()
        if observe:self.view.get_user_content_manager().add_script(WebKit2.UserScript.new(OBS,WebKit2.UserContentInjectedFrames.TOP_FRAME,WebKit2.UserScriptInjectionTime.START,None,None))
        self.urls=[];self.errors=[];self.resources=[];self.allowed=allowed
        def resource(view,res,request):
            self.urls.append(request.get_uri());self.resources.append(res)
            res.connect('sent-request',lambda _r,req,_redirect:self.urls.append(req.get_uri()))
        self.view.connect('resource-load-started',resource)
        self.view.connect('load-failed',lambda *args:(self.errors.append('LOAD_FAILED'),False)[1])
        self.view.connect('web-process-terminated',lambda *args:self.errors.append('WEB_PROCESS_TERMINATED'))
        self.win=Gtk.Window();self.win.set_default_size(800,900);self.win.add(self.view);self.win.show_all();self.pump()
        self.version='.'.join(str(f()) for f in (WebKit2.get_major_version,WebKit2.get_minor_version,WebKit2.get_micro_version))
    def pump(self):
        while self.GLib.MainContext.default().pending():self.GLib.MainContext.default().iteration(False)
    def js(self,script):
        result=[]
        def done(view,res,*_):
            try:result.append((True,view.evaluate_javascript_finish(res).to_string()))
            except Exception as e:result.append((False,str(e)))
        self.view.evaluate_javascript(script,-1,None,None,None,done,None)
        wait(lambda:bool(result),self.pump,8)
        ok,v=result[0]
        if not ok:raise RuntimeError(v)
        return v
    def load(self,url):self.view.load_uri(url);wait(lambda:self.view.get_uri()==url and not self.view.is_loading(),self.pump)
    def back(self,url):assert self.view.can_go_back();self.view.go_back()
    def reload(self):self.view.reload()
    def mark(self):self.js("document.getElementById('mark').click();'marked'")
    def state(self,url,neutral,before=None,nav='back_forward'):
        def ready():
            if self.view.get_uri()!=url:return None
            try:s=json.loads(self.js(NEUTRAL_STATE if neutral else FIXTURE_STATE))
            except (RuntimeError,ValueError):return None
            if not s:return None
            if before is None:return s if initial(s) else None
            return s if terminal(before,s,nav) else None
        return wait(ready,self.pump)
    def net(self):return {'requests':len(self.urls),'unexpected':sorted(set(self.urls)-self.allowed),'errors':self.errors}
    def close(self):self.win.destroy();self.pump()

def calibration(make,enabled,a,b,allowed):
    n=make(enabled,True,allowed)
    try:
        n.load(a);before=n.state(a,True)
        n.load(b);n.state(b,True);n.back(a);after=n.state(a,True,before)
        result=strict(before,after) if enabled else fresh(before,after)
        network=n.net()
        return {'enabled':enabled,'before':before,'after':after,'network':network,'pass':result and network['requests']>0 and not network['unexpected'] and not network['errors']}
    finally:n.close()

def matrix_trial(make,url,away,allowed,reload=False):
    n=make(True,False,allowed)
    try:
        n.load(url);n.state(url,False);n.mark()
        before=wait(lambda:(s if (s:=json.loads(n.js(FIXTURE_STATE))) and s['marker'] and initial(s) else None),getattr(n,'pump',lambda:None))
        if reload:n.reload()
        else:n.load(away);n.back(url)
        after=n.state(url,False,before,'reload' if reload else 'back_forward')
        verdict=fixture.classify(before,after)
        network=n.net()
        if not network['requests'] or network['unexpected'] or network['errors'] or before['overflow']:verdict='INCONCLUSIVE'
        return {'before':before,'after':after,'network':network,'verdict':verdict}
    finally:n.close()

def execute(engine,make,base,cal):
    a=cal+'/a';b=cal.replace('127.0.0.1','localhost')+'/b'
    neutralAllowed={a,b,cal+'/favicon.ico',cal.replace('127.0.0.1','localhost')+'/favicon.ico'}
    report={'schema':'worknely.isolated-bfcache-recalibration.v1.0.1','engine':engine,'physicalDevices':0,'scope':'synthetic loopback HTTP only; not candidate acceptance','calibrations':[],'rows':[],'headers':[],'negativeReload':None,'matrixGate':'NOT_RUN','errors':[]}
    try:
        for enabled in (True,False):report['calibrations'].append(calibration(make,enabled,a,b,neutralAllowed))
        if not all(c['pass'] for c in report['calibrations']):return report
        for policy in fixture.POLICIES:
            for mode in fixture.MODES:
                url=f'{base}/case/{policy}/{mode}'
                with urlopen(url) as r:
                    assert r.status==200 and r.read()==fixture.HTML and r.headers['Cache-Control']==fixture.POLICIES[policy] and r.headers['Content-Security-Policy']==fixture.CSP and not r.headers.get('Set-Cookie')
                    report['headers'].append({'policy':policy,'mode':mode,'cache':r.headers['Cache-Control'],'pass':True})
        # Same fixture bytes, policies, and two repeats as V1.0.0; navigation driver changes explicitly recorded.
        for policy in fixture.POLICIES:
            for mode in fixture.MODES:
                url=f'{base}/case/{policy}/{mode}'
                allowed={url,base+'/away',base+'/probe.js',base+'/favicon.ico'}
                for trial in (1,2):
                    row=matrix_trial(make,url,base+'/away',allowed)
                    report['rows'].append({'policy':policy,'mode':mode,'trial':trial,**row})
        url=base+'/case/cacheable/minimal'
        report['negativeReload']=matrix_trial(make,url,base+'/away',{url,base+'/away',base+'/probe.js',base+'/favicon.ico'},reload=True)
        positive=any(r['policy']=='cacheable' and r['mode']=='minimal' and r['verdict']=='RESTORE_OBSERVED' for r in report['rows'])
        report['matrixGate']='PASS' if positive and len(report['rows'])==8 and all(r['verdict'] in ('RESTORE_OBSERVED','NEW_DOCUMENT_OBSERVED') for r in report['rows']) and report['negativeReload']['verdict']=='NEW_DOCUMENT_OBSERVED' else 'INCONCLUSIVE'
    except Exception as e:report['errors'].append(type(e).__name__+': '+str(e))
    return report

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--engine',required=True,choices=('chromium','native-webkitgtk'));args=parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1',0),fixture.Handler) as s,ThreadingHTTPServer(('127.0.0.1',0),NeutralHandler) as n:
        for srv in (s,n):threading.Thread(target=srv.serve_forever,daemon=True).start()
        base=f'http://127.0.0.1:{s.server_port}';cal=f'http://127.0.0.1:{n.server_port}'
        try:
            if args.engine=='chromium':
                from playwright.sync_api import sync_playwright
                with sync_playwright() as pw:
                    versions=[]
                    def make(enabled,observe,allowed):
                        x=Chromium(pw,enabled,observe,allowed);versions.append(x.version);return x
                    report=execute(args.engine,make,base,cal)
            else:
                versions=[]
                def make(enabled,observe,allowed):
                    x=Native(enabled,observe,allowed);versions.append(x.version);return x
                report=execute(args.engine,make,base,cal)
            report['engineVersions']=sorted(set(versions))
            report['driver']='headful Chromium channel; history.back()' if args.engine=='chromium' else 'native GTK3 ephemeral WEB_BROWSER; WebView.go_back(); synthetic JS marker click'
            print('RECALIBRATION_REPORT_BEGIN');print(json.dumps(report,indent=2));print('RECALIBRATION_REPORT_END',flush=True)
            return 0 if report['matrixGate']=='PASS' else 2
        finally:s.shutdown();n.shutdown()
if __name__=='__main__':raise SystemExit(main())
