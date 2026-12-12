import sys,pathlib,threading,functools,http.server,hashlib
from playwright.sync_api import sync_playwright,expect
root=pathlib.Path(sys.argv[1]);engine=sys.argv[2]
pins=dict((n,d) for d,n in (l.split() for l in pathlib.Path('baseline/stage02/p01/rc3/SHA256SUMS').read_text().splitlines()))
pins.update({'core.js':'0eb9a1210edd48bdd34c619917cf0d3c2ce5621558379949883c4633aac444ab','app.js':'3d9a5e3b58fc0cb8f3c5737405defb136ffc4d193bfe3d3c0d1fb5e08e057c84','index.html':'d9e0a94ae1221b86d0a827f9a9fe54835596b49ffd5a1f5a0426b7e6411dbd2d'})
assert set(p.name for p in root.iterdir())==set(pins)
for n,d in pins.items():assert hashlib.sha256((root/n).read_bytes()).hexdigest()==d
headers=dict(l.strip().split(': ',1) for l in (root/'_headers').read_text().splitlines() if ': ' in l)
class H(http.server.SimpleHTTPRequestHandler):
 def end_headers(self):
  for k,v in headers.items():self.send_header(k,v)
  super().end_headers()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
observer="""()=>{window.docProbe=Math.random().toString(36);window.showProbe=[];addEventListener('pageshow',e=>showProbe.push(e.persisted));}"""
def populate(p):
 expect(p.locator('#sample')).to_be_enabled(timeout=15000)
 p.click('#sample');p.fill('#fullName','SYNTHETIC_HISTORY_04');p.click('#build');p.click('#analyze');p.click('#pdf-preview-btn')
 assert '2/3' in p.locator('#results').inner_text()
 assert p.locator('#pdf-preview').inner_text()
def clean(p):
 for n in ['fullName','professionalTitle','contact','summary','experience','education','skills','resume','job']:assert p.input_value('#'+n)=='',n
 for n in ['preview','results','pdf-preview']:assert not p.locator('#'+n).inner_text(),n
 expect(p.locator('#pdf-download')).to_be_disabled()
with sync_playwright() as pw:
 with getattr(pw,engine).launch() as b:
  print('ENGINE',b.version,flush=True)
  for mode in ['clean','cookie']:
   ctx=b.new_context();ctx.add_init_script('('+observer+')()')
   p=ctx.new_page();p.goto(url+'/index.html');populate(p)
   old=p.evaluate('docProbe');p.goto(url+'/away.html')
   if mode=='cookie':
    other=ctx.new_page();other.goto(url+'/away.html');other.evaluate("document.cookie='sentinel=keep; path=/'");assert other.evaluate("document.cookie.includes('sentinel=keep')")
   p.bring_to_front();p.go_back(wait_until='commit');p.wait_for_function("()=>location.pathname==='/index.html' && window.showProbe?.length")
   state=p.evaluate("()=>({id:docProbe,events:showProbe,nav:performance.getEntriesByType('navigation')[0]?.type})")
   if state['id']==old:assert state['events'][-1] is True;kind='AUTHENTIC_RESTORE'
   else:assert state['nav']=='back_forward' and state['events'][-1] is False;kind='FRESH_HISTORY_DOCUMENT'
   if mode=='cookie':
    p.wait_for_function("()=>WorknelyGuestProfileBlocked && document.body.inert && document.querySelector('#fullName').disabled")
    assert other.evaluate("document.cookie.includes('sentinel=keep')")
   else:expect(p.locator('#sample')).to_be_enabled(timeout=15000)
   clean(p);print('HISTORY PASS',mode,kind,state,flush=True);ctx.close()
  ctx=b.new_context(accept_downloads=True);p=ctx.new_page();p.goto(url+'/index.html');populate(p)
  assert p.evaluate("()=>[...document.querySelectorAll('input,textarea,form')].every(e=>e.autocomplete==='off')")
  p.click('#pdf-prepare');expect(p.locator('#pdf-download')).to_be_enabled(timeout=20000)
  p.fill('#job','Excel');expect(p.locator('#pdf-download')).to_be_disabled()
  assert not p.locator('#results').inner_text() and not p.locator('#pdf-preview').inner_text()
  print('PREPARED PDF INVALIDATION PASS',flush=True);ctx.close()
server.shutdown()
