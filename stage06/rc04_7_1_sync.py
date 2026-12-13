import pathlib,sys,hashlib,base64,threading,functools,http.server
from playwright.sync_api import sync_playwright,expect
root=pathlib.Path(sys.argv[1])
pins={n:d for d,n in (l.split() for l in pathlib.Path('baseline/stage02/p01/rc3/SHA256SUMS').read_text().splitlines())}
pins.update({'core.js':'0eb9a1210edd48bdd34c619917cf0d3c2ce5621558379949883c4633aac444ab','app.js':'3d9a5e3b58fc0cb8f3c5737405defb136ffc4d193bfe3d3c0d1fb5e08e057c84','index.html':'d9e0a94ae1221b86d0a827f9a9fe54835596b49ffd5a1f5a0426b7e6411dbd2d','coordinator.js':'1e5117e87e459f17625704a05b41275ec761c3e91bf6d9a1e768aa8ba3b54705'})
html=(root/'index.html').read_bytes()
new=b'src="/coordinator.js" integrity="sha256-'+base64.b64encode(bytes.fromhex(pins['coordinator.js']))+b'"'
old=b'src="/coordinator.js" integrity="sha256-iNqMVYMPRtrOxW7hPn1X41MfTubBixSukb63XozLH6w="'
assert html.count(new)==1 and hashlib.sha256(html.replace(new,old)).hexdigest()==pins['index.html']
pins['index.html']=hashlib.sha256(html).hexdigest()
assert set(p.name for p in root.iterdir())==set(pins)
for n,d in pins.items():assert hashlib.sha256((root/n).read_bytes()).hexdigest()==d,n
print('EXACT PINS PASS',len(pins),flush=True)
headers=dict(l.strip().split(': ',1) for l in (root/'_headers').read_text().splitlines() if ': ' in l)
assert "worker-src 'none'" in headers['Content-Security-Policy']
class H(http.server.SimpleHTTPRequestHandler):
 def end_headers(self):
  for k,v in headers.items():self.send_header(k,v)
  super().end_headers()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
 with sync_playwright() as pw:
  # Full Chromium rather than headless shell; preserve candidate response headers.
  with pw.chromium.launch(channel='chromium',ignore_default_args=['--disable-back-forward-cache']) as b:
   ctx=b.new_context()
   p=ctx.new_page()
   base=f'http://127.0.0.1:{server.server_port}'
   def diagnostic():
    return p.evaluate("""()=>{const n=performance.getEntriesByType('navigation')[0];return {type:n.type,supported:'notRestoredReasons' in n,reasons:n.notRestoredReasons?.toJSON?.()??n.notRestoredReasons??null}}""")
   p.goto(base+'/away.html')
   p.evaluate("""()=>{window.__calibration=crypto.randomUUID();window.__persisted=false;addEventListener('pageshow',e=>{window.__persisted=e.persisted})}""")
   token=p.evaluate('window.__calibration')
   p.goto(base+'/index.html');p.go_back(wait_until='commit')
   p.wait_for_url(base+'/away.html',wait_until='commit')
   calibrated=p.evaluate('window.__calibration')==token and p.evaluate('window.__persisted') is True
   print('NEUTRAL',calibrated,diagnostic(),flush=True)
   p.reload(wait_until='load')
   assert p.evaluate('window.__calibration === undefined'), 'negative reload retained realm'
   print('NEGATIVE RELOAD PASS',diagnostic(),flush=True)
   p.goto(base+'/index.html');expect(p.locator('#sample')).to_be_enabled(timeout=15000)
   p.click('#sample');p.click('#build');p.click('#pdf-prepare')
   expect(p.locator('#pdf-download')).to_be_enabled(timeout=20000)
   p.evaluate("""()=>{window.__restore={token:crypto.randomUUID(),persisted:false};window.addEventListener('pageshow',e=>{window.__restore.persisted=e.persisted})}""")
   token=p.evaluate('window.__restore.token')
   p.goto(base+'/away.html');p.go_back(wait_until='commit')
   p.wait_for_url(base+'/index.html',wait_until='commit')
   restored=p.evaluate("window.__restore || null")
   print('CANDIDATE',restored,diagnostic(),flush=True)
   expect(p.locator('#pdf-download')).to_be_disabled(timeout=15000)
   assert calibrated and restored and restored['token']==token and restored['persisted'], 'Authentic BFCache not demonstrated'
   ctx.close()
finally:server.shutdown()
