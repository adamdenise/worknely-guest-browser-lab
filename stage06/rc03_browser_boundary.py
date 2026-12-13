import pathlib,sys,hashlib,threading,functools,http.server
import fitz
from playwright.sync_api import sync_playwright,expect
root=pathlib.Path(sys.argv[1])
pins={n:d for d,n in (l.split() for l in pathlib.Path('baseline/stage02/p01/rc3/SHA256SUMS').read_text().splitlines())}
pins.update({'core.js':'0eb9a1210edd48bdd34c619917cf0d3c2ce5621558379949883c4633aac444ab','app.js':'3d9a5e3b58fc0cb8f3c5737405defb136ffc4d193bfe3d3c0d1fb5e08e057c84','index.html':'21fee1dc5499f9f522fc12312b845bdea436ecbb960e0430c29d9b3ab6283784','coordinator.js':'1e5117e87e459f17625704a05b41275ec761c3e91bf6d9a1e768aa8ba3b54705'})
assert set(p.name for p in root.iterdir())==set(pins)
for n,d in pins.items():assert hashlib.sha256((root/n).read_bytes()).hexdigest()==d,n
print('EXACT PINS PASS',len(pins),flush=True)
headers=dict(l.strip().split(': ',1) for l in (root/'_headers').read_text().splitlines() if ': ' in l)
class H(http.server.SimpleHTTPRequestHandler):
 def end_headers(self):
  for k,v in headers.items():self.send_header(k,v)
  super().end_headers()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
engine=sys.argv[2]
assert engine in ('chromium','firefox','webkit')
with sync_playwright() as pw:
 with getattr(pw,engine).launch() as b:
  p=b.new_page()
  p.goto(f'http://127.0.0.1:{server.server_port}/index.html')
  expect(p.locator('#sample')).to_be_enabled(timeout=15000)
  result=p.evaluate("""async () => {
    const original=globalThis.jspdf.jsPDF;
    let calls=0,actual=0,outputs=0,force=true;
    function Wrapped(...args){
      const doc=new original(...args),add=doc.addPage,out=doc.output;
      if(doc.internal.getNumberOfPages()!==1)throw Error('initial pages');
      doc.addPage=function(...a){calls++;const r=add.apply(this,a);actual=doc.internal.getNumberOfPages();if(actual>10)throw Error('allocation exceeded');return r};
      doc.output=function(...a){outputs++;return out.apply(this,a)};
      if(force)doc.splitTextToSize=()=>Array(700).fill('Boundary fixture');
      return doc;
    }
    Wrapped.version=original.version;
    globalThis.jspdf.jsPDF=Wrapped;
    try{
      if(globalThis.jspdf.jsPDF!==Wrapped)throw Error('observer not installed');
      const req=WorknelyPDFCoordinator.normalizeRequest({fullName:'Synthetic Candidate',professionalTitle:'Engineer',contact:'Contact',summary:'Profile',experience:'Experience',education:'Education',skills:'Skills'},{templateId:'ats',paperFormat:'a4',documentLanguage:'en'});
      const signal=new AbortController().signal;
      let error=null;
      try{await WorknelyNativePDF.render(req,signal)}catch(e){error=e.message}
      const boundary={error,calls,actual,outputs};
      force=false;
      const bytes=await WorknelyNativePDF.render(req,signal);
      const report=await WorknelyNativePDF.inspect(bytes,req,signal);
      return {boundary,recovery:report.ok,bytes:bytes.length};
    }finally{globalThis.jspdf.jsPDF=original}
  }""")
  print('RC03',engine,result,flush=True)
  assert result['boundary']=={'error':'PAGE_LIMIT','calls':9,'actual':10,'outputs':0}
  assert result['recovery'] and result['bytes']>0
server.shutdown()
print('RC03 INJECTED WRAP BOUNDARY PASS',engine,flush=True)
