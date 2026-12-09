"""Build isolated synthetic BFCache diagnostic; never deploy over the candidate."""
import base64, hashlib, json, pathlib, zipfile

HOST = 'worknely-bfcache-diag-20261210.pages.dev'
CASES = {'d01':('no-store','minimal'), 'd02':('no-store','extended'), 'd03':('private, max-age=60','minimal'), 'd04':('private, max-age=60','extended')}
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'none'; img-src 'none'; font-src 'none'; object-src 'none'; frame-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'; worker-src 'none'; manifest-src 'none'"
JS = r'''(() => {
  'use strict';
  const out=document.getElementById('evidence'), button=document.getElementById('mark'), away=document.getElementById('away');
  const routes={d01:['no-store','minimal'],d02:['no-store','extended'],d03:['private, max-age=60','minimal'],d04:['private, max-age=60','extended']};
  const route=location.pathname.slice(1);
  if(location.protocol!=='https:'||location.host!=='worknely-bfcache-diag-20261210.pages.dev'||location.search||location.hash||!Object.hasOwn(routes,route)){
    out.textContent='BLOCKED_WRONG_ORIGIN_OR_ROUTE';return;
  }
  const [policy,mode]=routes[route], doc=document, id=crypto.randomUUID();
  const events=[],visibility=[];let marker=false,overflow=false,trustedClicks=0,mutations=0,seq=0;
  const append=(a,v)=>{if(a.length>=24)overflow=true;else a.push(v);};
  const nav=()=>performance.getEntriesByType('navigation')[0]?.type??null;
  const verdict=()=>{
    if(overflow)return 'INCONCLUSIVE_OVERFLOW';
    const pair=events.length===3&&events.every((e,i)=>e.kind===['pageshow','pagehide','pageshow'][i]&&e.persisted===[false,true,true][i]&&e.trusted===true&&e.sameDocument===true);
    if(pair&&marker)return 'RESTORE_OBSERVED';
    if(events.length===1&&events[0].kind==='pageshow'&&events[0].trusted&&events[0].persisted===false)return marker?'BASELINE_MARKED':'NEW_BASELINE';
    return 'INCONCLUSIVE';
  };
  const render=()=>{out.textContent=JSON.stringify({version:'1.0.0',case:route,policy,mode,documentId:id,marker,events,visibility,overflow,trustedClicks,mutations,navigationType:nav(),verdict:verdict()},null,2);};
  const record=(kind,e)=>{append(events,{seq:++seq,kind,trusted:e.isTrusted===true,persisted:e.persisted===true,sameDocument:document===doc});render();};
  addEventListener('pageshow',e=>record('pageshow',e));
  addEventListener('pagehide',e=>record('pagehide',e));
  button.addEventListener('click',e=>{if(!e.isTrusted||marker)return;marker=true;button.disabled=true;document.getElementById('marker').textContent='SET';away.removeAttribute('aria-disabled');away.href='/away';render();});
  if(mode==='extended'){
    document.addEventListener('visibilitychange',e=>{append(visibility,{seq:++seq,trusted:e.isTrusted===true,visible:document.visibilityState});render();},true);
    document.addEventListener('click',e=>{if(e.isTrusted){trustedClicks++;render();}},true);
    new MutationObserver(()=>{mutations++;render();}).observe(document.getElementById('marker'),{childList:true,characterData:true,subtree:true});
  }
  button.disabled=false;render();
})();
'''
CSS = '''*{box-sizing:border-box}body{font:16px/1.5 system-ui,sans-serif;max-width:680px;margin:auto;padding:20px;color:#182132;background:#fff}h1{font-size:1.55rem}a,button{display:block;width:100%;margin:12px 0;padding:14px;border:1px solid #67658e;border-radius:10px;font:inherit;color:#342468;background:#f7f5ff;text-decoration:none}a[aria-disabled=true],button:disabled{opacity:.55}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px;border:1px solid #b9b9c9;border-radius:10px;padding:12px}strong{color:#342468}'''

def integrity(s):return 'sha256-'+base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
def page(title,body,script=False):
    extra=f'<script src="/probe.js" integrity="{integrity(JS)}" defer></script>' if script else ''
    return f'<!doctype html>\n<html lang="ro"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><link rel="stylesheet" href="/style.css" integrity="{integrity(CSS)}">{extra}<main>{body}</main></html>\n'

def files():
    case=page('Worknely | Diagnostic BFCache','<h1>Diagnostic BFCache V1.0.0</h1><p><strong>NUMAI TEST SINTETIC — NU ESTE WORKNELY.</strong> Nu introduce date personale.</p><p>1. Apasă markerul. 2. Capturează rezultatul. 3. Apasă pagina neutră. 4. Revino cu săgeata Înapoi din Safari, fără refresh.</p><button id="mark" disabled>Activează markerul sintetic</button><p>Marker: <strong id="marker">EMPTY</strong></p><a id="away" aria-disabled="true">Deschide pagina neutră</a><pre id="evidence" aria-label="Rezultat tehnic">Se inițializează…</pre><a href="/">Meniu — începe alt test</a>',True)
    menu=page('Worknely | Diagnostic izolat','<h1>Diagnostic BFCache V1.0.0</h1><p><strong>Laborator separat. Date sintetice. Fără Scurtături.</strong></p><p>După admiterea HTTPS, începe cu D03, apoi D01. Fiecare probă începe cu document nou; fă capturi înainte și după revenire.</p>'+''.join(f'<a href="/{r}">{r.upper()} — {p} / {m}</a>' for r,(p,m) in CASES.items()))
    away=page('Pagina neutră','<h1>Pagina neutră</h1><p>Apasă săgeata Înapoi din Safari. Nu reîncărca pagina și nu deschide altă filă.</p>')
    missing=page('404','<h1>Rută neacceptată</h1><a href="/">Meniu diagnostic</a>')
    headers='/*\n  ! Cache-Control\n  Cache-Control: no-store\n  Content-Security-Policy: '+CSP+'\n  X-Content-Type-Options: nosniff\n  X-Frame-Options: DENY\n  Referrer-Policy: no-referrer\n  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()\n  Cross-Origin-Resource-Policy: same-origin\n  X-Robots-Tag: noindex, nofollow\n'
    for r,(policy,mode) in CASES.items():
        if policy!='no-store':headers+=f'/{r}\n  ! Cache-Control\n  Cache-Control: {policy}\n'
    return {'index.html':menu,'away.html':away,'404.html':missing,'probe.js':JS,'style.css':CSS,'_headers':headers,**{r+'.html':case for r in CASES}}

def build(root):
    f=files();root.mkdir(parents=True,exist_ok=True)
    manifest={'version':'1.0.0','origin':'https://'+HOST,'scope':'synthetic diagnostic only; not candidate','assets':{n:{'sha256':hashlib.sha256(s.encode()).hexdigest(),'bytes':len(s.encode())} for n,s in sorted(f.items())},'routes':{'/':'index.html','/away':'away.html','/probe.js':'probe.js','/style.css':'style.css',**{'/'+r:r+'.html' for r in CASES}},'cachePolicies':{'/':'no-store','/away':'no-store','/probe.js':'no-store','/style.css':'no-store',**{'/'+r:p for r,(p,m) in CASES.items()}}}
    target=root/'Worknely_Physical_HTTPS_BFCache_Diagnostic_V1.0.0.zip'
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for n,s in sorted(f.items()):
            info=zipfile.ZipInfo(n,(2026,12,10,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o644<<16;z.writestr(info,s.encode())
    manifest['zipSHA256']=hashlib.sha256(target.read_bytes()).hexdigest()
    (root/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest
if __name__=='__main__':print(json.dumps(build(pathlib.Path(__file__).parent),indent=2))
