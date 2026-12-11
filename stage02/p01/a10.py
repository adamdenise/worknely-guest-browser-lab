import sys,pathlib,threading,functools,http.server,time
from playwright.sync_api import sync_playwright
engine,root=sys.argv[1:]
root=pathlib.Path(root)
headers=dict(line.strip().split(': ',1) for line in (root/'_headers').read_text().splitlines() if ': ' in line)
class Handler(http.server.SimpleHTTPRequestHandler):
 def end_headers(self):
  for k,v in headers.items(): self.send_header(k,v)
  super().end_headers()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
def wait_state(page,expr):
 deadline=time.monotonic()+15
 while time.monotonic()<deadline:
  if page.evaluate("()=>("+expr+")"):return
  time.sleep(0.1)
 raise AssertionError("State not reached: "+expr)
with sync_playwright() as p:
 browser=getattr(p,engine).launch()
 for mode in ['clean','local','cache','idb','cookie','preexisting']+(['cookie']*9 if engine=='webkit' else []):
  ctx=browser.new_context()
  try:
   other=ctx.new_page();other.goto(url+'/away.html')
   if mode=='preexisting':other.evaluate("localStorage.setItem('sentinel','keep')")
   page=ctx.new_page();page.goto(url+'/index.html')
   if mode!='preexisting':
    wait_state(page,"WorknelyGuestProfileBlocked===false")
    page.fill('#fullName','Synthetic sentinel')
    page.evaluate("dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}))")
    assert page.evaluate("WorknelyGuestProfileBlocked && document.body.inert")
    assert page.input_value('#fullName')==''
    mutations={'local':"localStorage.setItem('sentinel','keep')",'cache':"caches.open('sentinel')",'idb':"new Promise((resolve,reject)=>{let r=indexedDB.open('sentinel');r.onsuccess=()=>{r.result.close();resolve()};r.onerror=reject})",'cookie':"document.cookie='sentinel=keep; path=/'"}
    if mode in mutations:other.evaluate(mutations[mode])
    if mode=='cookie':
     wait_state(other,"document.cookie.includes('sentinel=keep')")
     wait_state(page,"document.cookie.includes('sentinel=keep')")
     print(engine,'cookie visible in both contexts',flush=True)
    page.bring_to_front()
    page.evaluate("dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
   if mode=='clean':
    wait_state(page,"!WorknelyGuestProfileBlocked && !document.body.inert")
    page.fill('#fullName','New synthetic value')
   else:
    wait_state(page,"WorknelyGuestProfileBlocked && document.body.inert && document.querySelector('#fullName').disabled")
    assert page.input_value('#fullName')==''
    checks={'local':"localStorage.getItem('sentinel')==='keep'",'preexisting':"localStorage.getItem('sentinel')==='keep'",'cache':"caches.keys().then(x=>x.includes('sentinel'))",'idb':"indexedDB.databases().then(x=>x.some(d=>d.name==='sentinel'))",'cookie':"document.cookie.includes('sentinel=keep')"}
    assert other.evaluate(checks[mode])
    if mode=='cookie':
     page.evaluate("()=>{dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}));document.dispatchEvent(new Event('visibilitychange'));dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}));}")
     page.wait_for_timeout(5500)
     assert page.evaluate("()=>WorknelyGuestProfileBlocked && document.body.inert && document.querySelector('#fullName').disabled")
     assert other.evaluate(checks[mode])
   print(engine,mode,'PASS',flush=True)
  finally:ctx.close()
 browser.close()
server.shutdown()
