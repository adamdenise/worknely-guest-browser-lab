import pathlib,sys,hashlib,threading,functools,http.server
from playwright.sync_api import sync_playwright,expect
root=pathlib.Path(sys.argv[1])
pins={n:d for d,n in (l.split() for l in pathlib.Path('baseline/stage02/p01/rc3/SHA256SUMS').read_text().splitlines())}
pins.update({'core.js':'0eb9a1210edd48bdd34c619917cf0d3c2ce5621558379949883c4633aac444ab','app.js':'3d9a5e3b58fc0cb8f3c5737405defb136ffc4d193bfe3d3c0d1fb5e08e057c84','index.html':'d9e0a94ae1221b86d0a827f9a9fe54835596b49ffd5a1f5a0426b7e6411dbd2d','coordinator.js':'1e5117e87e459f17625704a05b41275ec761c3e91bf6d9a1e768aa8ba3b54705'})
# Verify the exact HTML change reversibly, not a self-generated pin.
import base64
html=(root/'index.html').read_bytes()
new=b'src="/coordinator.js" integrity="sha256-'+base64.b64encode(bytes.fromhex(pins['coordinator.js']))+b'"'
old=b'src="/coordinator.js" integrity="sha256-iNqMVYMPRtrOxW7hPn1X41MfTubBixSukb63XozLH6w="'
assert html.count(new)==1
assert hashlib.sha256(html.replace(new,old)).hexdigest()==pins['index.html']
pins['index.html']=hashlib.sha256(html).hexdigest()
assert set(p.name for p in root.iterdir())==set(pins)
for n,d in pins.items():assert hashlib.sha256((root/n).read_bytes()).hexdigest()==d,n
print('PATCHED EXACT PINS PASS',len(pins),flush=True)
headers=dict(l.strip().split(': ',1) for l in (root/'_headers').read_text().splitlines() if ': ' in l)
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
   p.goto(f'http://127.0.0.1:{server.server_port}/index.html')
   expect(p.locator('#sample')).to_be_enabled(timeout=15000)
   assert p.evaluate("typeof globalThis.WorknelyPDFCoordinator?.createCoordinator")=='function'
   assert p.evaluate("typeof globalThis.WorknelyNativePDF?.render")=='function'
   result=p.evaluate("""async()=>{const {createCoordinator}=WorknelyPDFCoordinator;
   const content={fullName:'Synthetic',professionalTitle:'',contact:'',summary:'',experience:'',education:'',skills:''},settings={templateId:'ats',documentLanguage:'en',paperFormat:'a4'};
   const bytes=new Uint8Array(100);bytes.set(new TextEncoder().encode('%PDF-'));
   let slow=true;const c=createCoordinator({timeout:10,render:()=>{if(slow){const start=performance.now();while(performance.now()-start<50){}}return bytes},inspect:()=>({ok:true,pages:1})});
   const start=performance.now(),first=await c.prepare(content,settings),elapsed=performance.now()-start,blocked=c.take({explicit:true});slow=false;
   const second=await c.prepare(content,settings),take=c.take({explicit:true});
   return {first:first.reason,elapsed,blocked:blocked.ok,second:second.ok,take:take.ok}}""")
   print('RC05 browser adapter probe',result,flush=True)
   assert result['first']=='TIMEOUT' and result['blocked']==False and result['second'] and result['take'] and result['elapsed']>=50
   print('RC05 logical deadline PASS; hard interruption OPEN',flush=True)
   p.locator('#locale').select_option('en');p.click('#sample');p.click('#build');p.click('#pdf-preview-btn');p.click('#pdf-prepare')
   expect(p.locator('#pdf-download')).to_be_enabled(timeout=20000)
   with p.expect_download() as dl:p.click('#pdf-download')
   assert dl.value.failure() is None
   print('RC08 positive UI calibration PASS; negative recovery OPEN',flush=True)
   # Negative UI path: valid field schema, excessive line length.
   p.fill('#experience','X'*501)
   expect(p.locator('#pdf-download')).to_be_disabled()
   downloads=[]
   p.on('download',lambda d:downloads.append(d))
   p.click('#pdf-prepare')
   expect(p.locator('#pdf-status')).to_have_text('PDF unavailable or rejected.')
   expect(p.locator('#pdf-download')).to_be_disabled()
   assert not downloads
   print('RC06 oversized line rejection PASS; RC07 no download event PASS',flush=True)
   p.fill('#experience','Synthetic recovery experience')
   p.click('#pdf-prepare')
   expect(p.locator('#pdf-download')).to_be_enabled(timeout=20000)
   with p.expect_download() as recovered:p.click('#pdf-download')
   assert recovered.value.failure() is None
   print('RC08 UI recovery PASS',flush=True)
   # Coordinator boundary injection, not native renderer ceiling proof.
   probes=p.evaluate("""async()=>{const {createCoordinator}=globalThis.WorknelyPDFCoordinator;
   const content={fullName:'Synthetic',professionalTitle:'',contact:'',summary:'',experience:'',education:'',skills:''},settings={templateId:'ats',documentLanguage:'en',paperFormat:'a4'};
   const out=[];
   for(const [size,pages,reason] of [[100,11,'INSPECTION_DENIED'],[2000001,1,'OUTPUT_DENIED']]){
     const bytes=new Uint8Array(size);bytes.set(new TextEncoder().encode('%PDF-'));
     const c=createCoordinator({render:()=>bytes,inspect:()=>({ok:true,pages})});
     const result=await c.prepare(content,settings);out.push({reason:result.reason,expected:reason,ready:c.state().ready,take:c.take({explicit:true}).ok});
   }return out}""")
   assert all(x['reason']==x['expected'] and not x['ready'] and not x['take'] for x in probes),probes
   print('RC03 RC04 injected adapter rejection PASS',probes,flush=True)
   ctx.close()
finally:server.shutdown()
print('RC03 RC04 native ceilings OPEN; RC07 full partial-file proof OPEN; PDF-F08 parity cross-engine OPEN',flush=True)
