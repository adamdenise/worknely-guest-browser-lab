import pathlib,hashlib,base64,re,sys
root=pathlib.Path(sys.argv[1]); pins=pathlib.Path(sys.argv[2]); output=pathlib.Path(sys.argv[3]); H=lambda b:hashlib.sha256(b).hexdigest()
expected={n:h for h,n in (l.split() for l in pins.read_text().splitlines())}
assert {p.name:H(p.read_bytes()) for p in root.iterdir()}==expected
p=root/'native-renderer.js'; s=p.read_text(); start=s.index('// Build-derived public font payloads only;'); end=s.index('async function render(req,signal',start)
old=s[start:end]; new=old.replace('async function loadFont(name,signal,ledger){','async function fetchVerifiedFont(name,signal){').replace(' ledger.reserve(3*pin.bytes+8192);\n','')
assert new!=old
new += '''// RD01-V3.2 experimental: two private, verified public assets, scoped to this page admission epoch.
// No PDF, CV, request, signal or promise is retained in the cache. No persistent storage.
const PUBLIC_FONT_BYTES=1144948;
let publicFonts=null, fontEpoch=0, fontActive=false, fontAbort=null;
function releasePublicFonts(){
 fontEpoch++;if(publicFonts){for(const b of publicFonts)b.fill(0);publicFonts=null;}
 if(fontAbort)fontAbort.abort();
}
if(typeof window!=='undefined'&&typeof document!=='undefined'){
 window.addEventListener('worknely-profile-lock',releasePublicFonts,true);
 window.addEventListener('pagehide',releasePublicFonts,true);
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')releasePublicFonts();},true);
}
function checkFontAdmission(signal,epoch,ledger){
 if(signal.aborted||epoch!==fontEpoch||globalThis.WorknelyGuestProfileBlocked===true)throw Error('CANCELLED');
 ledger.reserve(0);
}
async function acquirePublicFonts(signal,ledger){
 const epoch=fontEpoch;checkFontAdmission(signal,epoch,ledger);
 // Conservatively precharge the prior cold allocation plus one extra byte per cached byte for defensive copies.
 for(const pin of Object.values(FONT_PINS))ledger.reserve(4*pin.bytes+8192);
 if(!publicFonts){
  const ctl=new AbortController(),cancel=()=>ctl.abort();fontAbort=ctl;
  signal.addEventListener('abort',cancel,{once:true});const pending=[];
  try{
   checkFontAdmission(signal,epoch,ledger);
   for(const name of Object.keys(FONT_PINS)){const b=await fetchVerifiedFont(name,ctl.signal);pending.push(b);checkFontAdmission(signal,epoch,ledger);}
   if(pending.length!==2||pending.reduce((n,b)=>n+b.byteLength,0)!==PUBLIC_FONT_BYTES)throw Error('FONT_BUDGET');
   publicFonts=pending.slice();
  }finally{
   signal.removeEventListener('abort',cancel);fontAbort=null;
   if(!publicFonts)for(const b of pending)b.fill(0);
  }
 }
 checkFontAdmission(signal,epoch,ledger);
 return publicFonts.map(b=>new Uint8Array(b));
}
async function render(req,signal,ledger=new globalThis.jspdf.AllocationLedger(32000000)){
 // A single render lease in this realm prevents concurrent cold loads and bounds transient copies.
 if(fontActive)throw Error('FONT_BUSY');fontActive=true;
 try{return await renderWithPublicFonts(req,signal,ledger)}finally{fontActive=false;}
}
'''
s=s[:start]+new+s[end:]; s=s.replace('async function render(req,signal,ledger=new globalThis.jspdf.AllocationLedger(32000000)){\n const JsPDF=', 'async function renderWithPublicFonts(req,signal,ledger){\n const JsPDF=',1)
a="const fonts=[];for(const n of Object.keys(FONT_PINS))fonts.push(await loadFont(n,signal,ledger));if(signal.aborted)throw Error('CANCELLED');";b="const epoch=fontEpoch;const fonts=await acquirePublicFonts(signal,ledger);checkFontAdmission(signal,epoch,ledger);"
assert s.count(a)==1;s=s.replace(a,b);p.write_text(s)
html=root/'index.html'; h=html.read_text(); h,n=re.subn(r'(/native-renderer\.js" integrity="sha256-)[^"]+',lambda m:m[1]+base64.b64encode(bytes.fromhex(H(p.read_bytes()))).decode(),h);assert n==1;html.write_text(h)
actual={p.name:H(p.read_bytes()) for p in root.iterdir()}
assert {k for k in expected if expected[k]!=actual[k]}=={'index.html','native-renderer.js'}
assert actual['native-renderer.js']=='45d465c2bb7365eca38d248dfed03ed74d174f0142b8fbdbc75c0906c43d924e'
assert actual['index.html']=='76e0f704b4ffb4f0268887d04190c785151c146ac617a4df8a0abc298be9d0b7'
output.write_text(''.join(f'{v}  {k}\n' for k,v in sorted(actual.items())))
print('EXACT V3.2 EXPERIMENTAL PINS',len(actual),'UNCHANGED',12)
