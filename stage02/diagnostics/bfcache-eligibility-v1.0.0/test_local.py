import diagnostic as d
import threading, urllib.request, urllib.error, json, hashlib, pathlib
from http.server import ThreadingHTTPServer
checks=[]
def check(name, ok):
    assert ok, name
    checks.append(name)
with ThreadingHTTPServer(('127.0.0.1',0),d.Handler) as s:
    t=threading.Thread(target=s.serve_forever,daemon=True);t.start();base=f'http://127.0.0.1:{s.server_port}'
    try:
        for p,cache in d.POLICIES.items():
            for m in d.MODES:
                with urllib.request.urlopen(f'{base}/case/{p}/{m}') as r:
                    check(p+'/'+m, r.status==200 and r.read()==d.HTML and r.headers['Cache-Control']==cache and r.headers['Content-Security-Policy']==d.CSP and not r.headers.get('Set-Cookie'))
        for route,body in [('/away',d.AWAY),('/probe.js',d.JS)]:
            with urllib.request.urlopen(base+route) as r: check(route,r.read()==body and r.headers['Cache-Control']=='no-store')
        for route in ['/','/case/cacheable/minimal?x=1','/case/invalid/minimal','/unknown']:
            try: urllib.request.urlopen(base+route);raise AssertionError(route)
            except urllib.error.HTTPError as e:check('reject '+route,e.code==404 and e.headers['Cache-Control']=='no-store')
        try:urllib.request.urlopen(urllib.request.Request(base+'/away',headers={'Host':'example.invalid'}));raise AssertionError('Host')
        except urllib.error.HTTPError as e:check('foreign Host rejected',e.code==403)
    finally:s.shutdown()
show={'kind':'pageshow','persisted':False,'trusted':True,'sameDocument':True};hide={'kind':'pagehide','persisted':True,'trusted':True,'sameDocument':True};restore={**show,'persisted':True};before={'id':'A','marker':True,'events':[show],'overflow':False};after={'id':'A','marker':True,'events':[show,hide,restore],'overflow':False}
for name,variant,expected in [('strict restoration',after,'RESTORE_OBSERVED'),('new document',{'id':'B','marker':False,'events':[show],'overflow':False},'NEW_DOCUMENT_OBSERVED'),('overflow',{**after,'overflow':True},'INCONCLUSIVE'),('untrusted',{**after,'events':[show,{**hide,'trusted':False},restore]},'INCONCLUSIVE'),('wrong identity',{**after,'id':'B'},'INCONCLUSIVE'),('no persisted show',{**after,'events':[show,hide,show]},'INCONCLUSIVE'),('marker missing',{**after,'marker':False},'INCONCLUSIVE'),('missing events',{**after,'events':[]},'INCONCLUSIVE'),('order',{**after,'events':[show,restore,hide]},'INCONCLUSIVE')]:check(name,d.classify(before,variant)==expected)
print(json.dumps({'checks':checks,'passed':len(checks),'total':len(checks),'source_sha256':hashlib.sha256(pathlib.Path(d.__file__).read_bytes()).hexdigest(),'scope':'HTTP and simulated classifier tests, not browser execution'},indent=2))
