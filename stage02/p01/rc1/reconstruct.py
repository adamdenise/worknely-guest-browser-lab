from pathlib import Path
import sys,re,hashlib,base64
root=Path(sys.argv[1])
def edit(n,f):
 p=root/n
 p.write_bytes(f(p.read_bytes().decode()).encode())
def replace(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
edit('profile-guard.js',lambda s:s.split('// On a clean dedicated origin,')[0]+"""// A10: same-document admission; terminal denial is irreversible.
let blocked=true,terminal=false,epoch=0,admitted=false;
Object.defineProperty(globalThis,'WorknelyGuestProfileBlocked',{get:()=>blocked,configurable:false});
function lock(){blocked=true;document.body.inert=true;window.dispatchEvent(new Event('worknely-profile-lock'));}
function reject(){terminal=true;++epoch;lock();deny(window);}
async function check(){const token=++epoch;lock();let timer;const ok=await Promise.race([inspect(window),new Promise(r=>{timer=setTimeout(()=>r(false),5000);})]);clearTimeout(timer);if(token!==epoch||terminal)return false;if(!ok){reject();return false;}if(document.visibilityState==='hidden')return false;blocked=false;document.body.inert=false;admitted=true;window.dispatchEvent(new Event('worknely-profile-admitted'));return true;}
const ready=check();Object.defineProperty(globalThis,'WorknelyGuestProfileReady',{value:ready,writable:false,configurable:false});
function suspend(){++epoch;lock();}
window.addEventListener('pagehide',suspend,true);
window.addEventListener('pageshow',e=>{if(e.persisted&&!terminal)void check();},true);
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')suspend();else if(!terminal)void check();},true);
window.addEventListener('storage',reject,true);
window.navigator.serviceWorker?.addEventListener('controllerchange',reject);
for(const type of ['click','input','change','submit','keydown','beforeinput'])document.addEventListener(type,e=>{if(blocked){e.preventDefault();e.stopImmediatePropagation();}},true);
})();
""")
edit('app.js',lambda s:replace(replace(s,"window.addEventListener('pagehide',clear);","window.addEventListener('worknely-profile-lock',clear);window.addEventListener('pagehide',clear);"),"if(globalThis.WorknelyGuestProfileReady)globalThis.WorknelyGuestProfileReady.then(ok=>{if(ok&&!globalThis.WorknelyGuestProfileBlocked)mount();});","let mounted=false;function admit(){if(!mounted&&!globalThis.WorknelyGuestProfileBlocked){mounted=true;mount();}}window.addEventListener('worknely-profile-admitted',admit);globalThis.WorknelyGuestProfileReady?.then(admit);"))
edit('pdf-ui.js',lambda s:replace(replace(replace(s,"return;}ids.forEach","return;}$('pdf-template').disabled=false;$('pdf-format').disabled=false;ids.forEach"),"w.addEventListener('pagehide',()=>clear());","w.addEventListener('worknely-profile-lock',()=>clear());w.addEventListener('worknely-profile-admitted',draw);w.addEventListener('pagehide',()=>clear());"),"if(globalThis.WorknelyGuestProfileReady)globalThis.WorknelyGuestProfileReady.then(ok=>{if(ok&&!globalThis.WorknelyGuestProfileBlocked)mountAfterAdmission();});","let admittedMount=false;function admit(){if(!admittedMount&&!globalThis.WorknelyGuestProfileBlocked){admittedMount=true;mountAfterAdmission();}}window.addEventListener('worknely-profile-admitted',admit);globalThis.WorknelyGuestProfileReady?.then(admit);"))
def sri(s):
 for n in ['profile-guard.js','app.js','pdf-ui.js']:
  digest=base64.b64encode(hashlib.sha256((root/n).read_bytes()).digest()).decode()
  s,count=re.subn(r'(src="/'+re.escape(n)+r'" integrity="sha256-)[^"]+',lambda m:m[1]+digest,s)
  assert count==1
 return s
edit('index.html',sri)
