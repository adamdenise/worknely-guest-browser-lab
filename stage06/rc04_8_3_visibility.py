import time,pathlib,sys,hashlib,base64,threading,functools,http.server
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
  with pw.chromium.launch(channel='chromium',headless=False) as b:
   ctx=b.new_context()
   p=ctx.new_page()
   base=f'http://127.0.0.1:{server.server_port}'
   def observe(page):
    page.evaluate("""()=>{window.__visibility=[];document.addEventListener('visibilitychange',e=>window.__visibility.push({trusted:e.isTrusted,state:document.visibilityState}))}""")
   def poll(page, expression, timeout=10):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
     if page.evaluate(expression):return
     time.sleep(0.1)
    raise AssertionError('Visibility predicate failed: '+str(page.evaluate("()=>({state:document.visibilityState,events:window.__visibility||[]})")))
   def hidden(page):
    poll(page,"()=>document.visibilityState==='hidden' && window.__visibility.some(e=>e.trusted && e.state==='hidden')")
    print('AUTHENTIC VISIBILITY',page.evaluate('window.__visibility'),flush=True)
   p.goto(base+'/away.html');p.bring_to_front()
   poll(p,"()=>document.visibilityState==='visible'")
   observe(p)
   other=ctx.new_page();other.goto(base+'/away.html');other.bring_to_front()
   hidden(p)
   print('NEUTRAL CALIBRATION PASS',flush=True)
   p.bring_to_front();p.goto(base+'/index.html')
   poll(p,"()=>document.visibilityState==='visible'")
   expect(p.locator('#sample')).to_be_enabled(timeout=15000)
   p.click('#sample');p.click('#build');p.click('#pdf-prepare')
   expect(p.locator('#pdf-download')).to_be_enabled(timeout=20000)
   observe(p)
   other.bring_to_front()
   hidden(p)
   expect(p.locator('#pdf-download')).to_be_disabled(timeout=10000)
   p.bring_to_front()
   poll(p,"()=>document.visibilityState==='visible'")
   expect(p.locator('#pdf-download')).to_be_disabled()
   print('RC07 AUTHENTIC VISIBILITY INVALIDATION PASS',flush=True)
   ctx.close()
finally:server.shutdown()
