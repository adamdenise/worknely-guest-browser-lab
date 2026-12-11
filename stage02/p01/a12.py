import sys,pathlib,threading,functools,http.server,time
from playwright.sync_api import sync_playwright
engine,root=sys.argv[1:]
root=pathlib.Path(root)
headers=dict(line.strip().split(': ',1) for line in (root/'_headers').read_text().splitlines() if ': ' in line)
class Handler(http.server.SimpleHTTPRequestHandler):
 def end_headers(self):
  for k,v in headers.items():self.send_header(k,v)
  super().end_headers()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
def wait(page,expr):
 end=time.monotonic()+15
 while time.monotonic()<end:
  if page.evaluate("()=>("+expr+")"):return
  time.sleep(.1)
 raise AssertionError(expr)
with sync_playwright() as p:
 browser=getattr(p,engine).launch()
 for mode in ['hints','suspended-injection','focus']:
  ctx=browser.new_context()
  try:
   page=ctx.new_page()
   page.goto(f'http://127.0.0.1:{server.server_port}/index.html')
   wait(page,"!WorknelyGuestProfileBlocked")
   if mode=='hints':
    assert page.evaluate("()=>[...document.querySelectorAll('input,textarea,form')].every(e=>e.autocomplete==='off')")
   else:
    page.fill('#fullName','synthetic sentinel')
    page.evaluate("()=>dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}))")
    page.evaluate("()=>{const f=document.querySelector('#fullName');f.value='synthetic restored value';f.focus();}")
    assert page.evaluate("()=>document.body.inert && getComputedStyle(document.querySelector('#fullName')).visibility==='hidden'")
    if mode=='focus':assert page.evaluate("()=>document.activeElement!==document.querySelector('#fullName')")
    page.evaluate("()=>dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
    wait(page,"!WorknelyGuestProfileBlocked")
    assert page.input_value('#fullName')==''
    page.fill('#fullName','new intentional value')
    assert page.input_value('#fullName')=='new intentional value'
   print(engine,mode,'PASS',flush=True)
  finally:ctx.close()
 browser.close()
server.shutdown()
