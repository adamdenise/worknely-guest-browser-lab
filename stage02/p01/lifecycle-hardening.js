/* P01 isolated lifecycle hardening overlay. Install before app.js and pdf-ui.js, after profile-guard.js. */
(()=>{'use strict';
const w=window,d=document;
const ids=['fullName','professionalTitle','contact','summary','experience','education','skills','resume','job'];
let generation=0,locked=false,admitted=false;
const controls=()=>Array.from(d.querySelectorAll('input,textarea,select,button'));
const disabled=new Map();
function conceal(){d.documentElement.style.visibility='hidden';}
function wipe(){
 for(const id of ids){const n=d.getElementById(id);if(n){n.value='';n.defaultValue='';n.setAttribute('autocomplete','off');}}
 for(const id of ['preview','results','pdf-preview']){const n=d.getElementById(id);if(n)n.replaceChildren();}
 w.dispatchEvent(new Event('pagehide'));
}
function suspend(){generation++;admitted=false;conceal();for(const n of controls()){if(!disabled.has(n))disabled.set(n,n.disabled);n.disabled=true;}wipe();}
async function inspect(){
 try{const sw=navigator.serviceWorker;if(!sw||!indexedDB.databases||!w.caches)return false;
 const clean=()=>!sw.controller&&!localStorage.length&&!sessionStorage.length&&!d.cookie;
 if(!clean())return false;
 const a=await Promise.all([sw.getRegistrations(),caches.keys(),indexedDB.databases()]);
 return clean()&&a.every(x=>x.length===0);
 }catch{return false;}
}
async function resume(){
 if(locked||d.visibilityState==='hidden')return;
 suspend();const token=generation;let timer;
 const ok=await Promise.race([inspect(),new Promise(r=>{timer=setTimeout(()=>r(false),5000);})]);clearTimeout(timer);
 if(token!==generation||d.visibilityState==='hidden')return;
 if(!ok||w.WorknelyGuestProfileBlocked){locked=true;wipe();return;}
 wipe();for(const [n,v] of disabled)n.disabled=v;disabled.clear();admitted=true;d.documentElement.style.visibility='';
}
d.addEventListener('visibilitychange',()=>{if(d.visibilityState==='hidden')suspend();else void resume();});
w.addEventListener('pageshow',e=>{if(e.persisted)void resume();});
w.addEventListener('storage',()=>{if(admitted)void resume();});
navigator.serviceWorker?.addEventListener('controllerchange',()=>{locked=true;suspend();});
d.addEventListener('click',e=>{if(!admitted){e.preventDefault();e.stopImmediatePropagation();}},true);
d.addEventListener('beforeinput',e=>{if(!admitted){e.preventDefault();e.stopImmediatePropagation();}},true);
w.WorknelyGuestProfileReady.then(ok=>{if(ok){queueMicrotask(()=>{if(!locked&&d.visibilityState!=='hidden')admitted=true;});}else{locked=true;suspend();}});
})();
