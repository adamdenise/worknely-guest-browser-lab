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
 for mode in ['pagehide','visibility','denial']:
  ctx=browser.new_context()
  try:
   page=ctx.new_page()
   page.goto(f'http://127.0.0.1:{server.server_port}/index.html')
   wait(page,"!WorknelyGuestProfileBlocked")
   page.fill('#fullName','A09 synthetic sentinel')
   if mode=='visibility':
    page.evaluate("()=>{Object.defineProperty(document,'visibilityState',{configurable:true,value:'hidden'});document.dispatchEvent(new Event('visibilitychange'));}")
   else:page.evaluate("()=>dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}))")
   assert page.evaluate("()=>document.body.inert && getComputedStyle(document.body).visibility==='hidden'")
   assert page.input_value('#fullName')==''
   if mode=='denial':page.evaluate("()=>dispatchEvent(new StorageEvent('storage',{key:'sentinel'}))")
   if mode=='visibility':
    page.evaluate("()=>{delete document.visibilityState;document.dispatchEvent(new Event('visibilitychange'));}")
   else:page.evaluate("()=>dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
   if mode=='denial':
    page.wait_for_timeout(500)
    assert page.evaluate("()=>WorknelyGuestProfileBlocked && getComputedStyle(document.body).visibility==='hidden'")
   else:
    wait(page,"!WorknelyGuestProfileBlocked && getComputedStyle(document.body).visibility==='visible'")
    assert page.input_value('#fullName')==''
   print(engine,mode,'PASS',flush=True)
  finally:ctx.close()
 browser.close()
server.shutdown()
