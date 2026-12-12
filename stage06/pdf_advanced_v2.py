import pathlib,sys,hashlib,threading,functools,http.server
import fitz
from playwright.sync_api import sync_playwright,expect
root=pathlib.Path(sys.argv[1])
pins={n:d for d,n in (l.split() for l in pathlib.Path('baseline/stage02/p01/rc3/SHA256SUMS').read_text().splitlines())}
pins.update({'core.js':'0eb9a1210edd48bdd34c619917cf0d3c2ce5621558379949883c4633aac444ab','app.js':'3d9a5e3b58fc0cb8f3c5737405defb136ffc4d193bfe3d3c0d1fb5e08e057c84','index.html':'d9e0a94ae1221b86d0a827f9a9fe54835596b49ffd5a1f5a0426b7e6411dbd2d'})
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
out=pathlib.Path('pdf-evidence');out.mkdir(exist_ok=True)
fail=[]
with sync_playwright() as pw:
 with pw.chromium.launch() as b:
  for lang,token in [('ro','Știință'),('de','Fähigkeit')]:
   ctx=b.new_context(locale=lang,accept_downloads=True)
   try:
    p=ctx.new_page();p.goto(f'http://127.0.0.1:{server.server_port}/index.html')
    expect(p.locator('#sample')).to_be_enabled(timeout=15000)
    p.locator('#locale').select_option(lang)
    p.click('#sample')
    p.locator('#documentLanguage').select_option(lang)
    expect(p.locator('#locale')).to_have_value(lang)
    expect(p.locator('#documentLanguage')).to_have_value(lang)
    expect(p.locator('html')).to_have_attribute('lang',lang)
    p.locator('#pdf-template').select_option('ats')
    p.locator('#pdf-format').select_option('a4')
    print('LOCALE PASS',lang,flush=True)
    p.fill('#fullName','Synthetic Candidate '+token)
    p.fill('#summary',token+' SUMMARYMARK')
    lines=[f'ROW{i:03d} {token} '+('professional experience and project delivery '*3).strip() for i in range(45)]
    payload='\n'.join(lines)
    p.fill('#experience',payload)
    assert p.input_value('#experience')==payload
    p.fill('#education','EDUCATIONMARK')
    p.fill('#skills','SKILLSMARK')
    p.click('#build');p.click('#pdf-preview-btn')
    preview=p.locator('#pdf-preview').inner_text()
    p.click('#pdf-prepare');expect(p.locator('#pdf-download')).to_be_enabled(timeout=20000)
    with p.expect_download() as dl:p.click('#pdf-download')
    path=out/(lang+'.pdf');dl.value.save_as(path)
    with fitz.open(path) as doc:
     text='\n'.join(pg.get_text() for pg in doc)
     print('PDF',lang,'pages',len(doc),'bytes',path.stat().st_size,'metadata',doc.metadata,flush=True)
     (out/(lang+'.txt')).write_text(text)
     (out/(lang+'-preview.txt')).write_text(preview)
     markers=[token,'SUMMARYMARK','ROW000','EDUCATIONMARK','SKILLSMARK']
     assert all(m in text and m in preview for m in markers),('semantic parity',[(m,m in text,m in preview) for m in markers])
     assert [text.index(m) for m in markers]==sorted(text.index(m) for m in markers),'section order'
     assert 2<=len(doc)<=10,'multipage count'
     norm=lambda s:' '.join(s.split())
     assert norm(payload) in norm(text),'complete experience extraction'
     assert norm(payload) in norm(preview),'complete experience preview'
     assert all(text.count(f'ROW{i:03d}')==1 for i in range(45)),'row loss or duplication'
     assert not doc.is_encrypted
     for i in range(1,doc.xref_length()):
      obj=doc.xref_object(i)
      import re
      assert not re.search(r'/(OpenAction|AA|JavaScript|JS|Launch|EmbeddedFiles|RichMedia|AcroForm)\b',obj),('active object',i)
     fonts={f[0] for pg in doc for f in pg.get_fonts() if f[0]}
     assert fonts,'no fonts'
     for f in fonts:
      name,ext,typ,data=doc.extract_font(f)
      assert data,('font not embedded',name)
     print('STRUCTURE PASS',lang,'fonts',len(fonts),flush=True)
     for pg in doc:
      assert abs(pg.rect.width-595.28)<1 and abs(pg.rect.height-841.89)<1,'A4'
      for w in pg.get_text('words'):assert fitz.Rect(w[:4]) in pg.rect,'word bounds'
     assert 'Synthetic Candidate' not in str(doc.metadata),'metadata leak'
     print('PDF PASS',lang,flush=True)
   except Exception as e:
    fail.append(lang);print('PDF FAIL',lang,repr(e),flush=True)
   finally:ctx.close()
server.shutdown()
assert not fail,fail
