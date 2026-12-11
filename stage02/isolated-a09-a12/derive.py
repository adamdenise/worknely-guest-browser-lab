import pathlib, hashlib, base64, json, shutil, sys, re
src=pathlib.Path(sys.argv[1]); dst=pathlib.Path(sys.argv[2]); manifest=json.loads(pathlib.Path(sys.argv[3]).read_text())
assert manifest['siteZipSHA256']=='745ce252867d3ebd771a2cb465274a45869c119883169819434381c30f7dae55'
assert set(p.name for p in src.iterdir())==set(manifest['fileHashes'])
for k,v in manifest['fileHashes'].items(): assert hashlib.sha256((src/k).read_bytes()).hexdigest()==v,k
assert not dst.exists(); shutil.copytree(src,dst)
def replace(path,old,new):
 p=dst/path; s=p.read_text(); assert s.count(old)==1,(path,old);p.write_text(s.replace(old,new))
# A09: privacy-first background clearing; A10: re-admission before controls re-enable.
p=dst/'profile-guard.js';s=p.read_text();a=s.index('// On a clean dedicated origin');p.write_text(s[:a]+'''// Isolated derivative: permanent denial and temporary lifecycle lock are distinct.
let denied=false,suspended=false,epoch=0,initial=true;
Object.defineProperty(globalThis,'WorknelyGuestProfileBlocked',{get:()=>denied||suspended,configurable:false});
function signal(type){window.dispatchEvent(new Event(type));}
function lock(){epoch++;suspended=true;document.documentElement.setAttribute('data-worknely-suspended','');signal('worknely-profile-lock');for(const n of document.querySelectorAll('input,textarea,select,button')){if(n.matches('input,textarea'))n.value='';n.disabled=true;}for(const id of ['preview','results','pdf-preview'])document.getElementById(id).textContent='';}
function permanentlyDeny(){denied=true;lock();deny(window);}
async function bounded(){let timer;try{return await Promise.race([inspect(window),new Promise(resolve=>{timer=window.setTimeout(()=>resolve(false),5000);})]);}finally{window.clearTimeout(timer);}}
async function admit(){const ticket=epoch;const ok=await bounded();if(ticket!==epoch||denied)return false;if(!ok){permanentlyDeny();return false;}if(document.visibilityState!=='visible')return false;suspended=false;document.documentElement.removeAttribute('data-worknely-suspended');if(!initial)signal('worknely-profile-resume');return true;}
const ready=admit().then(ok=>{initial=false;if(!ok&&!denied)permanentlyDeny();return ok;});
Object.defineProperty(globalThis,'WorknelyGuestProfileReady',{value:ready,writable:false,configurable:false});
window.addEventListener('pagehide',lock);
window.addEventListener('pageshow',e=>{if(e.persisted&&!denied){lock();void admit();}});
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')lock();else if(!initial&&suspended&&!denied)void admit();});
window.addEventListener('storage',()=>{if(!denied){lock();if(!initial&&document.visibilityState==='visible')void admit();}});
window.navigator.serviceWorker?.addEventListener('controllerchange',permanentlyDeny);
})();
''')
replace('app.js',"window.addEventListener('pagehide',clear);window.addEventListener('pageshow',()=>clear());\nclear();setLang('en');for(const id of ['build','sample','clear','analyze'])$(id).disabled=false;$('locale').disabled=false;$('documentLanguage').disabled=false;for(const k of [...core.fields,'resume','job'])$(k).disabled=false;","function enable(){if(globalThis.WorknelyGuestProfileBlocked)return;for(const id of ['build','sample','clear','analyze','locale','documentLanguage',...core.fields,'resume','job'])$(id).disabled=false;}\nwindow.addEventListener('pagehide',clear);window.addEventListener('pageshow',()=>clear());window.addEventListener('worknely-profile-lock',clear);window.addEventListener('worknely-profile-resume',enable);\nclear();setLang('en');enable();")
replace('pdf-ui.js','function showPreview(){if(coordinator.state().busy)return;', 'function showPreview(){if(globalThis.WorknelyGuestProfileBlocked||coordinator.state().busy)return;')
replace('pdf-ui.js','async function prepare(){if(coordinator.state().busy)return;', 'async function prepare(){if(globalThis.WorknelyGuestProfileBlocked||coordinator.state().busy)return;')
replace('pdf-ui.js','function download(e){if(!e.isTrusted', 'function download(e){if(globalThis.WorknelyGuestProfileBlocked||!e.isTrusted')
replace('pdf-ui.js',"$('pdf-template').disabled=false;$('pdf-format').disabled=false;draw();return {prepare,download,clear,draw};", "function enable(){if(globalThis.WorknelyGuestProfileBlocked)return;$('pdf-template').disabled=false;$('pdf-format').disabled=false;draw();}w.addEventListener('worknely-profile-lock',()=>clear());w.addEventListener('worknely-profile-resume',enable);enable();return {prepare,download,clear,draw};")
# A12: keep sensitive UI hidden while locked, including between pagehide and re-admission.
p=dst/'style.css';p.write_text(p.read_text()+'\nhtml[data-worknely-suspended] input,html[data-worknely-suspended] textarea,html[data-worknely-suspended] #preview,html[data-worknely-suspended] #results,html[data-worknely-suspended] #pdf-preview{visibility:hidden!important}\n')
p=dst/'index.html';s=p.read_text();s=re.sub(r'((?:src|href)="/([^"\s]+)"[^>]*integrity="sha256-)[^"]+',lambda m:m[1]+base64.b64encode(hashlib.sha256((dst/m[2]).read_bytes()).digest()).decode(),s);p.write_text(s)
print(json.dumps({k:hashlib.sha256((dst/k).read_bytes()).hexdigest() for k in manifest['fileHashes'] if (src/k).read_bytes()!=(dst/k).read_bytes()},indent=2))
