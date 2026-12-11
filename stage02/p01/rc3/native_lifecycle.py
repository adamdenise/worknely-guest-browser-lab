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
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
 browser=getattr(p,engine).launch(**({'ignore_default_args':['--disable-back-forward-cache']} if engine=='chromium' else {}))
 restored=0
 for trial in range(3):
  ctx=browser.new_context()
  try:
   page=ctx.new_page()
   page.add_init_script("""(()=>{const token=Math.random().toString(36);const events=[];Object.defineProperty(window,'__nativeEvidence',{value:{token,events}});for(const type of ['pagehide','pageshow'])addEventListener(type,e=>{events.push({type,trusted:e.isTrusted,persisted:e.persisted});if(type==='pageshow')requestAnimationFrame(()=>{const f=document.querySelector('#fullName');events.push({type:'frame',value:f?.value||'',visible:f?getComputedStyle(f).visibility:null});});},true);})();""")
   page.goto(url+'/index.html')
   for _ in range(150):
    if page.evaluate("()=>!WorknelyGuestProfileBlocked"):break
    time.sleep(.1)
   else:raise AssertionError('initial admission')
   page.fill('#fullName','NATIVE_SYNTHETIC_SENTINEL')
   token=page.evaluate("()=>__nativeEvidence.token")
   page.goto(url+'/away.html')
   page.go_back(wait_until='commit')
   page.wait_for_timeout(600)
   evidence=page.evaluate("()=>({token:__nativeEvidence.token,events:__nativeEvidence.events,value:document.querySelector('#fullName').value})")
   print(engine,trial,evidence,flush=True)
   if evidence['token']==token:
    events=evidence['events']
    seq=[(e['type'],e['persisted']) for e in events if e.get('trusted')]
    assert seq==[('pageshow',False),('pagehide',True),('pageshow',True)],seq
    assert evidence['value']==''
    frames=[e for e in events if e['type']=='frame']
    assert len(frames)>=2
    assert frames[-1]['value']=='',frames
    restored+=1
   else:print('NO_BFCACHE_RESTORE',flush=True)
  finally:ctx.close()
 print(engine,'AUTHENTIC_RESTORES',restored,'/3',flush=True)
 browser.close()
 assert restored>0,'No authentic BFCache evidence'
server.shutdown()
