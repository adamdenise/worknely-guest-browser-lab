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
# Static admission-path audit, not a proof of peak allocation.
native=(root/'native-renderer.js').read_text()
coord=(root/'coordinator.js').read_text()
assert native.count('pdf.addPage()')==1
assert 'if (pdf.internal.getNumberOfPages() >= 10) throw Error("PAGE_LIMIT");' in native
assert "pages<1||pages>10" in native and "bytes.length>2000000" in native
assert "b.byteLength>limits.bytes" in coord and "report.pages>limits.pages" in coord
print('RC03 RC04 source guard inventory PASS; allocation proof OPEN',flush=True)
try:
 with sync_playwright() as pw:
  with pw.chromium.launch(ignore_default_args=['--disable-back-forward-cache']) as b:
   ctx=b.new_context(accept_downloads=True)
   p=ctx.new_page()
   base=f'http://127.0.0.1:{server.server_port}'
   p.goto(base+'/index.html')
   expect(p.locator('#sample')).to_be_enabled(timeout=15000)
   # Real native bytes, padded only for inspector boundary; not native serialization.
   result=p.evaluate("""async()=>{const c=WorknelyPDFCoordinator,a=WorknelyNativePDF;
   const content={fullName:'Synthetic',professionalTitle:'',contact:'',summary:'',experience:'',education:'',skills:''},settings={templateId:'ats',documentLanguage:'en',paperFormat:'letter'};
   const req=c.normalizeRequest(content,settings),signal=new AbortController().signal,b=await a.render(req,signal);
   const padded=n=>{const out=new Uint8Array(n);out.set(b);out.fill(32,b.length);return out};
   const at=await a.inspect(padded(2000000),req,signal),over=await a.inspect(padded(2000001),req,signal);
   let now=0;const co=c.createCoordinator({render:a.render,inspect:a.inspect,clock:()=>now});
   const ready=await co.prepare(content,settings);now=119999;const before=co.state().ready;now=120000;const after=co.state().ready;return {at:at.ok,over:over.ok,ready:ready.ok,before,after,take:co.take({explicit:true}).ok}}""")
   print('RC04 inspector boundary and RC07 logical expiry',result,flush=True)
   assert result=={'at':True,'over':False,'ready':True,'before':True,'after':False,'take':False}
   p.locator('#locale').select_option('en');p.click('#sample');p.click('#build');p.click('#pdf-prepare')
   expect(p.locator('#pdf-download')).to_be_enabled(timeout=20000)
   p.evaluate("""()=>{Object.defineProperty(document,'visibilityState',{configurable:true,get:()=> 'hidden'});document.dispatchEvent(new Event('visibilitychange'));delete document.visibilityState}""")
   expect(p.locator('#pdf-download')).to_be_disabled()
   print('RC07 synthetic visibilitychange PASS; authentic visibility OPEN',flush=True)
   # Independent neutral same-origin calibration, no app instrumentation.
   p.goto(base+'/away.html');p.evaluate("window.__calibration=crypto.randomUUID()")
   token=p.evaluate('window.__calibration')
   p.goto(base+'/style.css');p.go_back()
   calibrated=p.evaluate('window.__calibration')==token
   print('BFCache neutral realm calibration',calibrated,flush=True)
   p.goto(base+'/index.html');expect(p.locator('#sample')).to_be_enabled(timeout=15000)
   p.click('#sample');p.click('#build');p.click('#pdf-prepare')
   expect(p.locator('#pdf-download')).to_be_enabled(timeout=20000)
   p.evaluate("""()=>{window.__restore={token:crypto.randomUUID(),persisted:false};window.addEventListener('pageshow',e=>{window.__restore.persisted=e.persisted})}""")
   token=p.evaluate('window.__restore.token')
   p.goto(base+'/away.html');p.go_back()
   restored=p.evaluate("window.__restore || null")
   expect(p.locator('#pdf-download')).to_be_disabled(timeout=15000)
   print('BFCache candidate',restored,flush=True)
   assert calibrated and restored and restored['token']==token and restored['persisted'], 'BFCache authentic acceptance not demonstrated'
   ctx.close()
finally:server.shutdown()
print('RC05 hard interruption OPEN; RC03/04 allocation proof OPEN; PDF-F08 parity cross-engine OPEN',flush=True)
