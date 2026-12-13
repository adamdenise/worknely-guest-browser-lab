import pathlib,sys,hashlib,threading,functools,http.server
import fitz
from playwright.sync_api import sync_playwright,expect
root=pathlib.Path(sys.argv[1])
import json,zlib,base64,re
overlay=pathlib.Path('closure-source/stage06/closure_overlay.py').read_text()
blob=re.search(r"^BLOB='([^']+)'$",overlay,re.M).group(1)
pins={n:v[1] for n,v in json.loads(zlib.decompress(base64.b64decode(blob)))[0].items()}
assert set(p.name for p in root.iterdir())==set(pins)
for n,d in pins.items():assert hashlib.sha256((root/n).read_bytes()).hexdigest()==d,n
print('EXACT PINS PASS',len(pins),flush=True)
from html.parser import HTMLParser
class SRI(HTMLParser):
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'integrity' in a:
   n=(a.get('src') or a.get('href')).lstrip('/')
   assert a['integrity']=='sha256-'+base64.b64encode(hashlib.sha256((root/n).read_bytes()).digest()).decode(),n
   self.count+=1
parser=SRI();parser.count=0;parser.feed((root/'index.html').read_text());assert parser.count==8
print('SRI 8/8 PASS',flush=True)
headers=dict(l.strip().split(': ',1) for l in (root/'_headers').read_text().splitlines() if ': ' in l)
class H(http.server.SimpleHTTPRequestHandler):
 def end_headers(self):
  for k,v in headers.items():self.send_header(k,v)
  super().end_headers()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
import re,itertools
norm=lambda s:' '.join(s.split())
tokens={'en':'Résumé café','ro':'Știință Țară','it':'Città qualità','de':'Fähigkeit Größe','fr':'Éducation cœur','es':'Español acción'}
engine=sys.argv[2]
assert engine in ('chromium','firefox','webkit')
with sync_playwright() as pw:
 with getattr(pw,engine).launch(**({'chromium_sandbox':True} if engine=='chromium' else {})) as b:
  print('ENGINE',engine,b.version,flush=True)
  for i,(lang,token) in enumerate(tokens.items()):
   ctx=b.new_context(locale=lang,accept_downloads=True)
   try:
    p=ctx.new_page()
    p.goto(f'http://127.0.0.1:{server.server_port}/index.html')
    expect(p.locator('#sample')).to_be_enabled(timeout=15000)
    assert p.evaluate("""() => {const l=new jspdf.AllocationLedger(10);l.reserve(10);let rejected=false,sticky=false;try{l.reserve(1)}catch(e){rejected=e.message==='GLOBAL_BUDGET'}try{l.reserve(0)}catch(e){sticky=e.message==='LEDGER_FAILED'}return rejected&&sticky&&new jspdf.AllocationLedger(10).used===0}""")
    assert p.evaluate("""() => {const pdf=new jspdf.jsPDF();return 'addImage getImageProperties html processJPEG processPNG processGIF89A processGIF87A processBMP processWEBP processRGBA addSvgAsImage'.split(' ').every(n=>{const l=new jspdf.AllocationLedger(100);try{jspdf.withAllocationLedger(l,()=>pdf[n](null));return false}catch(e){return e.message==='WORKNELY_UNSUPPORTED_PDF_PATH'&&l.used===0}})}""")
    print('BOUNDARY 11/11 PASS',lang,flush=True)
    p.locator('#locale').select_option(lang)
    p.click('#sample')
    p.locator('#documentLanguage').select_option(lang)
    template=['ats','classic','executive','modern','creative','ats'][i]
    fmt=['a4','letter'][i%2]
    p.locator('#pdf-template').select_option(template)
    p.locator('#pdf-format').select_option(fmt)
    fields=['fullName','professionalTitle','contact','summary','experience','education','skills']
    values={k:f'FIELD{j} {token} {k} END{j}' for j,k in enumerate(fields)}
    values['experience']='\n'.join(f'ROW{j:03d} {token} professional experience and project delivery' for j in range(65))
    for k,v in values.items():
     p.fill('#'+k,v)
     assert p.input_value('#'+k)==v,k
    p.click('#build')
    p.click('#pdf-preview-btn')
    preview=norm(p.locator('#pdf-preview').inner_text())
    p.click('#pdf-prepare')
    expect(p.locator('#pdf-download')).to_be_enabled(timeout=20000)
    with p.expect_download() as dl:p.click('#pdf-download')
    with fitz.open(dl.value.path()) as doc:
     actual=norm(' '.join(pg.get_text() for pg in doc))
     assert preview==actual,('full parity',lang)
     assert all(actual.count(norm(v))==1 for v in values.values()),('fields',lang)
     assert 2<=len(doc)<=10
     dims=(595.28,841.89) if fmt=='a4' else (612,792)
     assert all(abs(pg.rect.width-dims[0])<0.1 and abs(pg.rect.height-dims[1])<0.1 for pg in doc)
     assert all(not re.search(r'/(OpenAction|AA|JavaScript|JS|Launch|EmbeddedFiles|RichMedia|AcroForm)\b',doc.xref_object(j)) for j in range(1,doc.xref_length()))
     print('BROWSER SEMANTIC PASS',lang,template,fmt,len(doc),flush=True)
   finally:ctx.close()
server.shutdown()
print('BROWSER ACCEPTANCE',engine,'6/6 PASS',flush=True)
