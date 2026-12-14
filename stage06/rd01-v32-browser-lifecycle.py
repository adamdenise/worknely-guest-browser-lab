#!/usr/bin/env python3
"""Real browser public font cache checks, independent from memory campaign."""
import pathlib
src=pathlib.Path('/tmp/rd01-test/accept.py').read_text()
anchor="status='BLOCKED'; browser=None;"
assert src.count(anchor)==1
exec(compile(src.split(anchor)[0],'/tmp/rd01-test/accept.py','exec'))
status='FAIL';error=None;passed=0
def check(name,condition):
 global passed
 require(condition,name);passed+=1;rec(stage='lifecycle',name=name,status='PASS')
try:
 integrity('before')
 with sync_playwright() as p:
  opts={'headless':True,'timeout':20000}
  if a.engine=='chromium':opts['chromium_sandbox']=True
  browser=getattr(p,a.engine).launch(**opts)
  ctx=browser.new_context(accept_downloads=True);page=ctx.new_page();page.set_default_timeout(20000)
  calls=[];errors=[];crashes=[]
  page.on('request',lambda r:calls.append(r.url) if r.url.endswith('.ttf') else None)
  page.on('pageerror',lambda e:errors.append(str(e)));page.on('crash',lambda:crashes.append('crash'))
  def admit():
   wait_enabled(page,'#pdf-prepare');require(page.evaluate('()=>globalThis.WorknelyGuestProfileBlocked===false'),'admission')
  def generate(name):
   r=page.evaluate('''async ([c,name])=>{const s={templateId:'ats',paperFormat:'a4',documentLanguage:'en'};const q=WorknelyPDFCoordinator.createCoordinator(WorknelyNativePDF);const result=await q.prepare({...c,fullName:name},s);if(!result.ok)return result;const got=q.take({explicit:true});if(!got.ok||q.take({explicit:true}).ok)throw Error('transfer');let str='';for(let i=0;i<got.bytes.length;i+=8192)str+=String.fromCharCode(...got.bytes.subarray(i,i+8192));return {ok:true,b64:btoa(str)}}''',[fixture,name])
   if not r['ok']:return r,None
   raw=base64.b64decode(r['b64']);t=subprocess.run(['pdftotext','-','-'],input=raw,capture_output=True,timeout=10);require(t.returncode==0,'extractor');return r,t.stdout.decode()
  page.goto(origin+'/',wait_until='load');admit()
  r,t=generate('First Synthetic');check('cold pair',r['ok'] and 'First Synthetic' in t and len(calls)==2)
  r,t=generate('Second Synthetic');check('warm reuse no CV carryover',r['ok'] and 'Second Synthetic' in t and 'First Synthetic' not in t and len(calls)==2)
  page.reload();admit();r,t=generate('Third Synthetic');check('document reload refetch',r['ok'] and len(calls)==4)
  page.goto(origin+'/away',wait_until='load');page.go_back(wait_until='load');admit();r,t=generate('Fourth Synthetic');check('pagehide and return refetch',r['ok'] and len(calls)==6)
  page.reload();admit()
  def corrupt(route):
   raw=bytearray((root/'NotoSans-Bold.ttf').read_bytes());raw[0]^=1
   route.fulfill(status=200,headers={**headers,'Content-Type':'font/ttf'},body=bytes(raw))
  page.route('**/NotoSans-Bold.ttf',corrupt);r,t=generate('Corrupt Synthetic');check('tampered font rejected',not r['ok'] and t is None and len(calls)==8)
  page.unroute('**/NotoSans-Bold.ttf',corrupt);r,t=generate('Recovery Synthetic');check('atomic failure recovers both fonts',r['ok'] and 'Recovery Synthetic' in t and len(calls)==10)
  check('persistent storage absent',page.evaluate('''async()=>!localStorage.length&&!sessionStorage.length&&!document.cookie&&!(await caches.keys()).length&&!(await indexedDB.databases()).length&&!(await navigator.serviceWorker.getRegistrations()).length'''))
  check('no runtime exception or crash',not errors and not crashes)
  ctx.close();browser.close();status='PASS'
except Exception as e:
 error=str(e);rec(stage='exception',error=error,traceback=traceback.format_exc(),status='FAIL')
finally:
 try:integrity('after')
 except Exception as e:status='FAIL';error=str(e)
 srv.shutdown();summary={'engine':a.engine,'status':status,'passed':passed,'total':8,'error':error};(a.out/'summary.json').write_text(json.dumps(summary,indent=2));rec(stage='summary',**summary);log.close()
sys.exit(0 if status=='PASS' else 1)
