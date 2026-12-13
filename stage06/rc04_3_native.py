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
  with pw.chromium.launch() as b:
   ctx=b.new_context(accept_downloads=True)
   p=ctx.new_page()
   p.add_init_script("""(()=>{const create=URL.createObjectURL,revoke=URL.revokeObjectURL;const events=[];Object.defineProperty(window,'__urlEvidence',{value:events});URL.createObjectURL=function(blob){const url=create.call(this,blob);events.push({kind:'create',url,size:blob.size,type:blob.type});return url};URL.revokeObjectURL=function(url){revoke.call(this,url);events.push({kind:'revoke',url})}})()""")
   p.goto(f'http://127.0.0.1:{server.server_port}/index.html')
   expect(p.locator('#sample')).to_be_enabled(timeout=15000)
   results=p.evaluate("""async()=>{const a=WorknelyNativePDF,c=WorknelyPDFCoordinator;
   const base={fullName:'Synthetic',professionalTitle:'',contact:'',summary:'',experience:'',education:'',skills:''},s={templateId:'ats',documentLanguage:'en',paperFormat:'letter'};
   const results=[];
   for(const [label,experience] of [['control',Array(100).fill('a').join('\\n')],['page-pressure',Array(290).fill('W '.repeat(19)).join('\\n')],['wrap-pressure',Array(24).fill('W '.repeat(249)).join('\\n')]]){
     const req=c.normalizeRequest({...base,experience},s);
     try{const bytes=await a.render(req,new AbortController().signal);const report=await a.inspect(bytes,req,new AbortController().signal);results.push({label,bytes:bytes.length,pages:report.pages,ok:report.ok});}
     catch(e){results.push({label,error:e.message});}
   }return results}""")
   print('NATIVE RESOURCE EVIDENCE',results,flush=True)
   assert results[0].get('ok') and results[0]['bytes']<=2000000
   assert all(x.get('error')=='PAGE_LIMIT' or (x.get('ok') and 1<=x['pages']<=10 and x['bytes']<=2000000) for x in results)
   print('RC03 native rejection',any(x.get('error')=='PAGE_LIMIT' for x in results),flush=True)
   print('RC04 measured envelope only; native oversized output not demonstrated',flush=True)
   p.locator('#locale').select_option('en');p.click('#sample');p.click('#build')
   p.fill('#experience','X'*501);p.click('#pdf-prepare')
   expect(p.locator('#pdf-download')).to_be_disabled()
   expect(p.locator('#pdf-status')).to_have_text('PDF unavailable or rejected.')
   assert p.evaluate('__urlEvidence.length')==0
   p.fill('#experience','Synthetic recovery experience');p.click('#pdf-prepare')
   expect(p.locator('#pdf-download')).to_be_enabled(timeout=20000)
   with p.expect_download() as dl:p.click('#pdf-download')
   data=pathlib.Path(dl.value.path()).read_bytes()
   assert data.startswith(b'%PDF-') and data.rstrip().endswith(b'%%EOF') and len(data)<=2000000
   events=p.evaluate('__urlEvidence')
   assert len(events)==1 and events[0]['kind']=='create' and events[0]['size']==len(data) and events[0]['type']=='application/pdf',events
   p.fill('#experience','Changed synthetic experience')
   events=p.evaluate('__urlEvidence')
   assert len(events)==2 and events[1]['kind']=='revoke' and events[1]['url']==events[0]['url'],events
   print('RC07 observed no URL on rejection; complete PDF handoff and input-change revocation PASS',flush=True)
   ctx.close()
finally:server.shutdown()
print('RC05 hard interruption OPEN; RC04 native oversize OPEN; RC07 remaining lifecycle paths OPEN; PDF-F08 parity cross-engine OPEN',flush=True)
