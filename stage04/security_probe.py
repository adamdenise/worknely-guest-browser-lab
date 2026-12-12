import sys,pathlib,hashlib,base64,re,http.server,threading,functools,urllib.request,urllib.error
from html.parser import HTMLParser
from playwright.sync_api import sync_playwright,expect
root=pathlib.Path(sys.argv[1]);engine=sys.argv[2]
pins=dict((n,d) for d,n in (l.split() for l in pathlib.Path('baseline/stage02/p01/rc3/SHA256SUMS').read_text().splitlines()))
pins.update({'core.js':'0eb9a1210edd48bdd34c619917cf0d3c2ce5621558379949883c4633aac444ab','app.js':'3d9a5e3b58fc0cb8f3c5737405defb136ffc4d193bfe3d3c0d1fb5e08e057c84','index.html':'d9e0a94ae1221b86d0a827f9a9fe54835596b49ffd5a1f5a0426b7e6411dbd2d'})
assert set(p.name for p in root.iterdir())==set(pins)
for n,d in pins.items():
 assert hashlib.sha256((root/n).read_bytes()).hexdigest()==d,n
 print('HASH PASS',n,flush=True)
class Parser(HTMLParser):
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='script' or (tag=='link' and a.get('rel')=='stylesheet'):
   url=a.get('src',a.get('href',''));assert url.startswith('/') and url[1:] in pins,url
   expected='sha256-'+base64.b64encode(bytes.fromhex(pins[url[1:]])).decode()
   assert a.get('integrity')==expected,(url,a.get('integrity'))
   print('SRI PASS',url,flush=True)
Parser().feed((root/'index.html').read_text())
headers=dict(l.strip().split(': ',1) for l in (root/'_headers').read_text().splitlines() if ': ' in l)
assert 'Content-Security-Policy' in headers and headers.get('Cache-Control')=='no-store'
hits=[]
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def end_headers(self):
  for k,v in headers.items():self.send_header(k,v)
  super().end_headers()
 def do_GET(self):
  hits.append(self.path)
  if self.headers.get('Host')!=f'127.0.0.1:{self.server.server_port}':self.send_error(400);return
  if self.path not in ['/','/index.html']+['/'+n for n in pins if n!='_headers']:self.send_error(404);return
  super().do_GET()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{server.server_port}'
for path,host,status in [('/auth',None,404),('/index.html','invalid.example',400)]:
 try:urllib.request.urlopen(urllib.request.Request(origin+path,headers={'Host':host} if host else {}));raise AssertionError('unexpected success')
 except urllib.error.HTTPError as e:
  assert e.code==status and all(e.headers.get(k)==v for k,v in headers.items())
 print('FIXTURE POLICY PASS',path,status,flush=True)
with sync_playwright() as pw:
 with getattr(pw,engine).launch() as b:
  p=b.new_page();requests=[];messages=[]
  p.on('request',lambda r:requests.append((r.url,r.post_data or '')))
  p.on('console',lambda m:messages.append(m.text))
  p.goto(origin+'/index.html');expect(p.locator('#sample')).to_be_enabled()
  p.click('#sample');p.fill('#fullName','SYNTHETIC_CANARY_04');p.click('#build');p.click('#analyze')
  result=p.evaluate("""async()=>{let violations=[];document.addEventListener('securitypolicyviolation',e=>violations.push(e.effectiveDirective));try{await fetch('http://127.0.0.1:1/probe')}catch(e){}await new Promise(r=>setTimeout(r,200));return {violations,local:localStorage.length,session:sessionStorage.length,db:typeof indexedDB.databases==='function'?(await indexedDB.databases()).length:null,cache:typeof caches!=='undefined'?(await caches.keys()).length:null,sw:navigator.serviceWorker?(await navigator.serviceWorker.getRegistrations()).length:null}}""")
  print('OBSERVED',result,flush=True)
  assert 'connect-src' in result['violations'],result
  assert all(result[k]==0 for k in ['local','session','db','cache','sw']),result
  assert all(u.startswith(origin+'/') for u,d in requests),requests
  assert 'SYNTHETIC_CANARY_04' not in str(requests)+str(messages)
  print('NETWORK STORAGE CSP PASS',flush=True)
  p.close()
  for name in ['core.js','app.js']:
   f=root/name;old=f.read_bytes()
   try:
    f.write_bytes(b'window.__tampered=true')
    p=b.new_page();p.goto(origin+'/index.html');expect(p.locator('#build')).to_be_disabled();assert p.evaluate('()=>window.__tampered===undefined');p.close()
    f.unlink();p=b.new_page();p.goto(origin+'/index.html');expect(p.locator('#build')).to_be_disabled();p.close()
    print('TAMPER MISSING PASS',name,flush=True)
   finally:f.write_bytes(old)
server.shutdown()
