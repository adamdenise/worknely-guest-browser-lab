import sys,pathlib,threading,functools,http.server,time,os
from playwright.sync_api import sync_playwright
engine,root=sys.argv[1:3]
mode=sys.argv[3] if len(sys.argv)>3 else 'observed'
assert mode in ('observed','minimal')
root=pathlib.Path(root)
headers=dict(line.strip().split(': ',1) for line in (root/'_headers').read_text().splitlines() if ': ' in line)
requests=[]
class Handler(http.server.SimpleHTTPRequestHandler):
 def do_GET(self):
  requests.append((self.server.server_port,self.path))
  if self.path.split('?')[0] in ('/calibration-a','/calibration-b'):
   body=b'<!doctype html><title>Calibration only</title><p>Non-sensitive fixture</p>'
   self.send_response(200)
   self.send_header('Content-Type','text/html')
   self.send_header('Content-Length',str(len(body)))
   self.send_header('Cache-Control','max-age=60')
   self.end_headers()
   self.wfile.write(body)
   return
  super().do_GET()
 def end_headers(self):
  for k,v in headers.items():
   if self.path.startswith('/calibration-') and k.lower()=='cache-control':continue
   self.send_header(k,v)
  super().end_headers()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
neutral=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=neutral.serve_forever,daemon=True).start()
calibration_url=f'http://127.0.0.1:{neutral.server_port}'
with sync_playwright() as p:
 options={'headless':False}
 if engine=='chromium':
  options.update(ignore_default_args=['--disable-back-forward-cache'],args=['--enable-features=BackForwardCache'])
 if engine=='firefox':
  options['firefox_user_prefs']={'browser.sessionhistory.max_total_viewers':8}
 browser=getattr(p,engine).launch(**options)
 calibration=0
 for trial in range(3):
  ctx=browser.new_context()
  try:
   page=ctx.new_page()
   cdp=None
   if engine=='chromium' and mode=='observed':
    cdp=ctx.new_cdp_session(page)
    cdp.on('Page.backForwardCacheNotUsed',lambda e:print('CDP_BFCACHE_NOT_USED',e,flush=True))
    cdp.send('Page.enable')
   # Negative control: network-backed navigation must create a new document.
   page.goto(calibration_url+'/calibration-a')
   before=page.evaluate("()=>{window.__negativeToken='reload';return performance.timeOrigin}")
   count=requests.count((neutral.server_port,'/calibration-a'))
   # Unique neutral URL forces a network-backed new document even with cacheable fixtures.
   page.goto(calibration_url+'/calibration-a?negative='+str(trial),wait_until='load')
   negative=page.evaluate("()=>({token:window.__negativeToken??null,origin:performance.timeOrigin,type:performance.getEntriesByType('navigation')[0]?.type})")
   assert negative['token'] is None and negative['origin']!=before and requests.count((neutral.server_port,'/calibration-a?negative='+str(trial)))==1,negative
   print(engine,'NEGATIVE_CALIBRATION',trial,negative,flush=True)
   page.goto(calibration_url+'/calibration-a')
   page.evaluate("()=>{window.__calibrationToken='positive';window.__calibrationEvents=[];addEventListener('pageshow',e=>__calibrationEvents.push([e.isTrusted,e.persisted]));addEventListener('pagehide',e=>__calibrationEvents.push([e.isTrusted,e.persisted]));}")
   page.wait_for_timeout(300)
   page.goto(calibration_url+'/calibration-b')
   page.wait_for_timeout(300)
   # Browser history traversal via the page rather than the automation navigation command.
   page.evaluate("()=>{setTimeout(()=>history.back(),0)}")
   page.wait_for_url(calibration_url+'/calibration-a',wait_until='commit',timeout=15000)
   page.wait_for_timeout(600)
   result=page.evaluate("()=>({same:window.__calibrationToken==='positive',events:window.__calibrationEvents||[],reasons:performance.getEntriesByType('navigation')[0]?.notRestoredReasons?.toJSON?.()||null})")
   print(engine,'CALIBRATION',trial,result,flush=True)
   if result['same'] and result['events']==[[True,True],[True,True]]:calibration+=1
  finally:ctx.close()
 print(engine,'POSITIVE_CALIBRATION',calibration,'/3',flush=True)
 restored=0
 for trial in range(3):
  ctx=browser.new_context()
  try:
   page=ctx.new_page()
   cdp=None
   if engine=='chromium' and mode=='observed':
    cdp=ctx.new_cdp_session(page)
    cdp.on('Page.backForwardCacheNotUsed',lambda e:print('CDP_BFCACHE_NOT_USED',e,flush=True))
    cdp.send('Page.enable')
   if mode=='observed':page.add_init_script("""(()=>{const token=Math.random().toString(36);const events=[];Object.defineProperty(window,'__nativeEvidence',{value:{token,events}});for(const type of ['pagehide','pageshow'])addEventListener(type,e=>{events.push({type,trusted:e.isTrusted,persisted:e.persisted});if(type==='pageshow'){const sample=phase=>{const f=document.querySelector('#fullName');events.push({type:phase,value:f?.value||'',visible:f?getComputedStyle(f).visibility:null,inert:document.body?.inert??null});};sample('pageshow-sync');requestAnimationFrame(()=>{sample('frame');requestAnimationFrame(()=>sample('second-frame'));});}},true);})();""")
   page.goto(url+'/index.html')
   for _ in range(150):
    if page.evaluate("()=>!WorknelyGuestProfileBlocked"):break
    time.sleep(.1)
   else:raise AssertionError('initial admission')
   page.fill('#fullName','NATIVE_SYNTHETIC_SENTINEL')
   if mode=='minimal':page.evaluate("()=>{window.__nativeEvidence={token:Math.random().toString(36),events:[]};addEventListener('pageshow',e=>__nativeEvidence.events.push({type:'pageshow',trusted:e.isTrusted,persisted:e.persisted}));}")
   token=page.evaluate("()=>__nativeEvidence.token")
   origin_before=page.evaluate('performance.timeOrigin')
   http_before=requests.count((server.server_port,'/index.html'))
   page.wait_for_timeout(300)
   page.goto(url+'/away.html')
   page.wait_for_timeout(300)
   page.go_back(wait_until='commit')
   page.wait_for_timeout(600)
   evidence=page.evaluate("()=>({token:window.__nativeEvidence?.token??null,events:window.__nativeEvidence?.events??[],value:document.querySelector('#fullName').value,reasons:performance.getEntriesByType('navigation')[0]?.notRestoredReasons?.toJSON?.()||null})")
   print(engine,trial,evidence,flush=True)
   if evidence['token']==token:
    events=evidence['events']
    seq=[(e['type'],e['persisted']) for e in events if e.get('trusted')]
    assert seq==([('pageshow',False),('pagehide',True),('pageshow',True)] if mode=='observed' else [('pageshow',True)]),seq
    assert evidence['value']==''
    frames=[e for e in events if e['type']=='frame']
    if mode=='observed':
     assert len(frames)>=2
     assert frames[-1]['value']=='',frames
     samples=[e for e in events if e['type'] in ('pageshow-sync','frame','second-frame')]
     assert all(not e['value'] or e['visible']=='hidden' for e in samples),samples
     print('PREPAINT_DOM_DIAGNOSTIC',samples,flush=True)
    restored+=1
   else:
    assert evidence['value']=='', 'fresh navigation retained sentinel'
    assert page.evaluate('performance.timeOrigin')!=origin_before,'fresh document identity missing'
    assert requests.count((server.server_port,'/index.html'))>http_before,'fresh HTTP request missing'
    print('NO_BFCACHE_RESTORE',flush=True)
  finally:ctx.close()
 print(engine,'AUTHENTIC_RESTORES',restored,'/3',flush=True)
 browser.close()
 if engine=='chromium':
  assert calibration>0,'Positive calibration unavailable; candidate eligibility unresolved'
  assert restored>0,'No authentic BFCache evidence'
 else:
  print('PLAYWRIGHT_FUNCTIONAL_ONLY: mandatory independent native lifecycle gate required',flush=True)
server.shutdown();neutral.shutdown()
