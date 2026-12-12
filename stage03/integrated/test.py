import sys,pathlib,threading,functools,http.server
from playwright.sync_api import sync_playwright,expect
engine,root=sys.argv[1:];root=pathlib.Path(root)
headers=dict(line.strip().split(': ',1) for line in (root/'_headers').read_text().splitlines() if ': ' in line)
class Handler(http.server.SimpleHTTPRequestHandler):
 def end_headers(self):
  for k,v in headers.items():self.send_header(k,v)
  super().end_headers()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/index.html'
with sync_playwright() as pw:
 with getattr(pw,engine).launch() as b:
  ctx=b.new_context(accept_downloads=True);page=ctx.new_page()
  page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url.rsplit('/',1)[0]+'/') else r.abort())
  page.goto(url);expect(page.locator('#sample')).to_be_enabled(timeout=10000)
  for lang in ['en','ro','it','de','fr','es']:
   page.select_option('#locale',lang);page.select_option('#documentLanguage',lang)
   page.click('#sample');page.click('#build')
   assert page.locator('#preview').inner_text()==page.input_value('#resume')
   page.click('#analyze');report=page.locator('#results').inner_text()
   assert '2/3' in report and all(str(w)+'%' in report for w in [55,30,15]),report
   page.click('#pdf-preview-btn');assert page.locator('#pdf-preview').inner_text()
   page.fill('#job','Excel');assert not page.locator('#results').inner_text() and not page.locator('#pdf-preview').inner_text()
   print(engine,lang,'builder ATS preview invalidation PASS',flush=True)
  page.click('#pdf-prepare');expect(page.locator('#pdf-download')).to_be_enabled(timeout=20000)
  with page.expect_download() as event:page.click('#pdf-download')
  data=event.value.path().read_bytes();assert data.startswith(b'%PDF-') and len(data)>1000
  print(engine,'PDF download PASS',len(data),flush=True)
  page.click('#build');page.click('#analyze');page.click('#pdf-preview-btn')
  page.evaluate("()=>dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}))")
  assert page.evaluate("()=>WorknelyGuestProfileBlocked && document.body.inert")
  for id in ['fullName','resume','job']:assert page.input_value('#'+id)==''
  for id in ['preview','results','pdf-preview']:assert not page.locator('#'+id).inner_text()
  print(engine,'lifecycle cleanup PASS',flush=True)
  ctx.close()
  ctx=b.new_context();page=ctx.new_page();page.add_init_script("localStorage.setItem('synthetic-existing','preserve')")
  page.goto(url);page.wait_for_function("document.querySelector('#status').textContent.includes('unavailable')")
  assert page.evaluate("()=>WorknelyGuestProfileBlocked && localStorage.getItem('synthetic-existing')==='preserve'")
  expect(page.locator('#analyze')).to_be_disabled()
  print(engine,'contaminated profile denial PASS',flush=True)
  ctx.close()
server.shutdown()
