#!/usr/bin/env python3
"""Prospective native memory ablation. Diagnostic only; no product edits."""
import sys, pathlib, os
arm=os.environ['RD01_ARM']
assert arm in ('stream-only','digest-only','stream-no-cancel','byob')
# Reuse the pinned V2 server, exact identity checks, settings and independent PDF extractor.
src=pathlib.Path('/tmp/rd01-test/accept.py').read_text()
anchor="status='BLOCKED'; browser=None;"
assert src.count(anchor)==1
exec(compile(src.split(anchor)[0],'/tmp/rd01-test/accept.py','exec'))
def native_metrics():
 m=proc_metrics(); extra={}
 for proc in psutil.Process().children(recursive=True):
  try:
   cmd=proc.cmdline();role='driver' if ('node' in proc.name().lower() and any('playwright' in x for x in cmd)) else next((x.split('=',1)[1] for x in cmd if x.startswith('--type=')),proc.name())
   values={}
   for ln in pathlib.Path('/proc',str(proc.pid),'smaps_rollup').read_text().splitlines():
    k,sep,v=ln.partition(':')
    if sep and k in ('Pss_Anon','Pss_File','Pss_Shmem','Private_Dirty','Anonymous','SwapPss'):values[k]=int(v.split()[0])*1024
   for k,v in values.items():extra.setdefault(role,{}).setdefault(k,0);extra[role][k]+=v
  except (OSError,psutil.NoSuchProcess,psutil.AccessDenied):pass
 m['smaps_roles']=extra;return m
def summarize(rows,offset=0):
 window=[rows[i:i+20] for i in range(offset+20,offset+120,20)]
 result={}
 for k,lim in [('tree_rss',32),('tree_pss',32),('usedSize',8),('backingStorageSize',8)]:
  if all(r.get(k) is not None for w in window for r in w):
   v=[statistics.median(r[k] for r in w)/1048576 for w in window];result[k]={'windows_MiB':v,'delta_MiB':v[-1]-v[0],'limit_MiB':lim,'pass':v[-1]-v[0]<=lim}
 roles={}
 for role in sorted({k for w in window for r in w for k in r['roles']}):
  roles[role]={}
  for k in ('rss','pss','Pss_Anon','Pss_File','Pss_Shmem','Private_Dirty','Anonymous'):
   group='roles' if k in ('rss','pss') else 'smaps_roles'
   if not any(k in r.get(group,{}).get(role,{}) for w in window for r in w):continue
   v=[statistics.median(r.get(group,{}).get(role,{}).get(k,0) for r in w)/1048576 for w in window];roles[role][k]={'windows_MiB':v,'delta_MiB':v[-1]-v[0]}
 return {'aggregate':result,'roles':roles}
setup=r'''([c,arm])=>{const s={templateId:'ats',paperFormat:'a4',documentLanguage:'en'};
const req=WorknelyPDFCoordinator.normalizeRequest(c,s);let sample=null, report=null, phase,armed=false,ticks=0,settled=0,q;
const pins=[['NotoSans-Regular.ttf',569208,'b85c38ecea8a7cfb39c24e395a4007474fa5a4fc864f6ee33309eb4948d232d5'],['NotoSans-Bold.ttf',575740,'c976e4b1b99edc88775377fcc21692ca4bfa46b6d6ca6522bfda505b28ff9d6a']];
const prepareSample=async()=>{const signal=new AbortController().signal;sample=await WorknelyNativePDF.render(req,signal);report=await WorknelyNativePDF.inspect(sample,req,signal);if(!report.ok)throw Error('sample');return sample.length};
let fontSamples=[];
async function digestCheck(b,hash){const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');if(digest!==hash)throw Error('font pin')}
async function readFont(name,size,signal,byob,skipCancelAtEOF){
 const r=await fetch('./'+name,{signal,cache:'no-store',credentials:'omit',redirect:'error',mode:'same-origin',referrerPolicy:'no-referrer'});if(!r.ok||!r.body)throw Error('font response');
 const reader=byob?r.body.getReader({mode:'byob'}):r.body.getReader();const b=new Uint8Array(size);let offset=0,ended=false,chunk=byob?new Uint8Array(65536):null;
 try{while(true){if(signal.aborted)throw Error('cancel');const result=byob?await reader.read(chunk):await reader.read();const {done,value}=result;if(value&&value.byteLength){if(!(value instanceof Uint8Array)||offset+value.length>b.length)throw Error('font size');b.set(value,offset);offset+=value.length}if(done){ended=true;break}if(byob){if(!value||!value.buffer||value.buffer.byteLength!==65536)throw Error('BYOB buffer shape');chunk=new Uint8Array(value.buffer)}}
 }finally{if(!skipCancelAtEOF||!ended)await reader.cancel();reader.releaseLock()}
 if(offset!==size)throw Error('font size');return b}
async function primeFonts(){if(arm==='digest-only'){for(const [name,size,hash] of pins){const b=await readFont(name,size,new AbortController().signal,false,false);await digestCheck(b,hash);fontSamples.push(b)}}}
async function fetchOnly(){const signal=new AbortController().signal;
 for(let i=0;i<pins.length;i++){const [name,size,hash]=pins[i];const b=arm==='digest-only'?new Uint8Array(fontSamples[i]):await readFont(name,size,signal,arm==='byob',arm==='stream-no-cancel');if(arm!=='stream-only')await digestCheck(b,hash)}
 return {phase:arm};}
globalThis.__rd01Sample=prepareSample;
globalThis.__rd01Setup=async()=>{await primeFonts();if(!sample||!report)throw Error('missing sample');const control=arm==='coordinator-control';
 q=WorknelyPDFCoordinator.createCoordinator({clock:()=>armed&&++ticks>=12?16000:0,onSettled:()=>settled++,render:async(r,s,l)=>{if(phase==='error-render')throw Error('test');if(phase==='cancel')q.clear();if(phase==='timeout-render')armed=true;if(!control)return WorknelyNativePDF.render(r,s,l);if(s.aborted)throw Error('cancel');if(phase==='timeout-render'){for(let i=0;i<16;i++)l.reserve(0)}return new Uint8Array(sample)},inspect:async(b,r,s,l)=>{if(phase==='error-inspect')throw Error('test');if(phase==='timeout-inspect'){armed=true;ticks=11}if(!control)return WorknelyNativePDF.inspect(b,r,s,l);l.reserve(0);return {ok:true,pages:report.pages}}});
 globalThis.__rd01Trial=async(i)=>{if(arm==='neutral'){await Promise.resolve();return {phase:'neutral'}}if(['stream-only','digest-only','stream-no-cancel','byob'].includes(arm))return fetchOnly();
 const signal=new AbortController().signal;if(arm==='render'){const b=await WorknelyNativePDF.render(req,signal);if(b.length<100||b.length>2000000||String.fromCharCode(...b.subarray(0,5))!=='%PDF-')throw Error('render');return {phase:'render',bytes:b.length}}
 if(arm==='inspect'){const v=await WorknelyNativePDF.inspect(sample,req,signal);if(!v.ok||v.pages!==report.pages)throw Error('inspect');return {phase:'inspect'}}
 phase=['success','error-render','error-inspect','cancel','timeout-render','timeout-inspect'][i%6];armed=false;ticks=0;const r=await q.prepare(c,s);for(let n=0;q.state().busy&&n<500;n++)await new Promise(r=>setTimeout(r,10));if(q.state().busy||settled!==i+1)throw Error('settlement '+i);if(phase==='success'){if(!r.ok||!q.take({explicit:true}).ok)throw Error('valid '+JSON.stringify(r))}else{const expected=phase==='cancel'?'CANCELLED':phase.startsWith('timeout')?'TIMEOUT':'GENERATION_FAILED';if(r.ok||r.reason!==expected||q.state().ready)throw Error('rejection '+JSON.stringify(r))}if(q.take({explicit:true}).ok)throw Error('stale transfer');return {phase,reason:r.reason}}
};}'''
status='FAIL';error=None;rows=[];crashes=[];exceptions=[];warnings=[];screen={};post={};start=time.monotonic()
try:
 integrity('before')
 with sync_playwright() as p:
  opts={'headless':True,'timeout':20000}
  if a.engine=='chromium':opts['chromium_sandbox']=True
  browser=getattr(p,a.engine).launch(**opts)
  ctx=browser.new_context(accept_downloads=True);page=ctx.new_page();page.set_default_timeout(20000)
  page.on('crash',lambda:crashes.append('page crash'));page.on('pageerror',lambda e:exceptions.append(str(e)));page.on('console',lambda m:warnings.append({'type':m.type,'text':m.text}) if m.type in ('warning','error') else None)
  response=page.goto(origin+'/',wait_until='load');require(response and response.ok,'page load');require(all(response.headers.get(k.lower())==v for k,v in headers.items()),'headers');wait_enabled(page,'#pdf-prepare');require(page.evaluate('()=>globalThis.WorknelyGuestProfileBlocked===false'),'admission')
  # identical V2 60 warmup exports, independently extracted, for every fresh arm.
  for template,fmt,lang in itertools.product(['ats','classic','executive','modern','creative'],['a4','letter'],['en','ro','it','de','fr','es']):
   r=page.evaluate('''async ([c,s])=>{const q=WorknelyPDFCoordinator.createCoordinator(WorknelyNativePDF);const r=await q.prepare(c,s);if(!r.ok||q.state().busy||!q.state().ready)throw Error(JSON.stringify(r));const got=q.take({explicit:true});if(!got.ok||q.take({explicit:true}).ok||q.state().ready)throw Error('transfer');let str='';for(let i=0;i<got.bytes.length;i+=8192)str+=String.fromCharCode(...got.bytes.subarray(i,i+8192));return {b64:btoa(str),pages:r.pages}}''',[fixture,{'templateId':template,'paperFormat':fmt,'documentLanguage':lang}]);textcheck(base64.b64decode(r['b64']));require(1<=r['pages']<=10,'page cap')
  rec(stage='warmup',arm=arm,exports=60,status='PASS')
  page.evaluate(setup,[fixture,arm]);sample_bytes=page.evaluate('()=>globalThis.__rd01Sample()');page.evaluate('()=>globalThis.__rd01Setup()')
  cdp=ctx.new_cdp_session(page) if a.engine=='chromium' else None
  def measure():
   m=native_metrics()
   if cdp:
    h=cdp.send('Runtime.getHeapUsage');m.update({k:h.get(k) for k in ['usedSize','backingStorageSize']})
   return m
  rec(stage='baseline',arm=arm,sample_bytes=sample_bytes,**measure())
  for i in range(240 if arm=='mixed' else 120):
   r=page.evaluate('i=>globalThis.__rd01Trial(i)',i);m=measure();rows.append(m)
   rec(stage='trial',arm=arm,i=i,**r,**m,status='PASS')
  screen={'initial':summarize(rows)}
  if len(rows)==240:screen['extension']=summarize(rows,120);screen['whole_delta_MiB']={k:(statistics.median(r[k] for r in rows[-20:])-statistics.median(r[k] for r in rows[20:40]))/1048576 for k in ('tree_rss','tree_pss')}
  rec(stage='screen',arm=arm,**screen)
  # No forced GC. Idle samples and context close are diagnostic only.
  for seconds in (0,5,10):
   if seconds:time.sleep(seconds)
   post['idle_'+str(sum((0,5,10)[:(0,5,10).index(seconds)+1]))]=measure()
  ctx.close();time.sleep(2);post['context_closed']=native_metrics();browser.close()
  rec(stage='post',arm=arm,measurements=post)
  unexpected=[x for x in warnings if not (x['type']=='error' and 'Content-Security-Policy' in x['text'] and 'FaviconLoader.sys.mjs' in x['text'] and origin+'/favicon.ico' in x['text'] and 'img-src' in x['text'] and 'blocked' in x['text'])]
  require(not crashes and not exceptions and not unexpected,'browser error')
  status='DIAGNOSTIC_COMPLETE'
except Exception as e:
 error=str(e);rec(stage='exception',arm=arm,error=error,traceback=traceback.format_exc(),status='FAIL')
finally:
 try:integrity('after')
 except Exception as e:status='FAIL';error=str(e)
 srv.shutdown();summary={'engine':a.engine,'arm':arm,'status':status,'completed':len(rows),'screen':screen,'post':post,'error':error,'warnings':warnings,'exceptions':exceptions,'crashes':crashes,'elapsed_s':time.monotonic()-start};(a.out/'summary.json').write_text(json.dumps(summary,indent=2));rec(stage='summary',**summary);log.close()
sys.exit(0 if status=='DIAGNOSTIC_COMPLETE' else 1)
