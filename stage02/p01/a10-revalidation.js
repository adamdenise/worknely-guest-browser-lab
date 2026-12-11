/* A10 isolated candidate. Install after profile guard, before app mounting.
 * Clean readmission requires a fresh document; never restore stale controls.
 * No origin storage deletion. Not a production deployment. */
(()=>{'use strict';
let epoch=0,locked=false,terminal=false;
const d=document,w=window;
function lock(){
 locked=true;
 d.body.inert=true;
 for(const n of d.querySelectorAll('input,textarea,select,button')){
  if(n.matches('input,textarea'))n.value='';
  n.disabled=true;
 }
 for(const id of ['preview','results','pdf-preview'])d.getElementById(id)?.replaceChildren();
}
async function inspect(){
 try{
 const sw=navigator.serviceWorker;
 if(!sw||typeof sw.getRegistrations!=='function'||!window.caches||typeof indexedDB.databases!=='function')return false;
 if(sw.controller||localStorage.length||sessionStorage.length||d.cookie)return false;
 const [r,c,b]=await Promise.all([sw.getRegistrations(),caches.keys(),indexedDB.databases()]);
 return !sw.controller&&!r.length&&!c.length&&!b.length&&!localStorage.length&&!sessionStorage.length&&!d.cookie;
 }catch{return false;}
}
function suspend(){++epoch;lock();}
function reject(){terminal=true;++epoch;lock();}
async function resume(){
 if(terminal||!locked||d.visibilityState!=='visible')return;
 const token=++epoch;
 let timer;
 const ok=await Promise.race([inspect(),new Promise(r=>{timer=setTimeout(()=>r(false),5000);})]);
 clearTimeout(timer);
 if(token!==epoch||terminal||d.visibilityState!=='visible')return;
 if(!ok){reject();return;}
 // Fresh admission by original guard, not stale UI restoration.
 w.location.reload();
}
w.addEventListener('pagehide',suspend,true);
w.addEventListener('pageshow',e=>{if(e.persisted){suspend();void resume();}},true);
d.addEventListener('visibilitychange',()=>{if(d.visibilityState==='hidden')suspend();else void resume();},true);
w.addEventListener('storage',reject,true);
navigator.serviceWorker?.addEventListener('controllerchange',reject);
for(const type of ['click','input','change','submit','keydown','beforeinput'])d.addEventListener(type,e=>{if(locked){e.preventDefault();e.stopImmediatePropagation();}},true);
Object.defineProperty(w,'WorknelyA10Locked',{get:()=>locked,configurable:false});
})();
