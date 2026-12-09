const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=fs.readFileSync(__dirname+'/physical-bfcache-observer-v1.0.1.js','utf8');
let id=0,passed=0;
function make({origin='https://worknely-stage02-safari-lab-7f42.pages.dev',path='/',search='',hash='',missing='',nav='navigate'}={}) {
 const listeners={},docListeners={},ids='fullName professionalTitle contact summary experience education skills resume job preview results pdf-preview sample build analyze clear pdf-prepare pdf-preview-btn pdf-download pdf-cancel'.split(' ');
 class Element {constructor(id){this.id=id;this.value='';this.textContent='';this.disabled=true;} closest(){return this;}}
 const els=Object.fromEntries(ids.filter(i=>i!==missing).map(i=>[i,new Element(i)]));
 let out,obs; const doc={getElementById:i=>els[i],visibilityState:'visible',addEventListener:(k,f)=>docListeners[k]=f};
 const win={addEventListener:(k,f)=>listeners[k]=f};
 const performance={timeOrigin:1000,getEntriesByType:()=>[{type:nav}]};
 const ctx=vm.createContext({window:win,document:doc,location:{origin,pathname:path,search,hash},performance,crypto:{randomUUID:()=>`doc-${++id}`},Element,MutationObserver:class{constructor(f){obs=f;}observe(){}},completion:x=>out=JSON.parse(x)});
 return {run(){vm.runInContext(src,ctx);return out;},performance,win,doc,els,emit:(kind,persisted=true,isTrusted=true)=>listeners[kind]({persisted,isTrusted}),click:(id,isTrusted=true)=>docListeners.click({target:els[id],isTrusted}),mutate:()=>obs(),visibility:v=>{doc.visibilityState=v;docListeners.visibilitychange({isTrusted:true});}};
}
function test(name,fn){fn();passed++;console.log('PASS '+name);}
test('01 initial clean state and baseline only',()=>{let m=make(),a=m.run();assert.equal(a.status,'ARMED_NEW');assert.equal(a.verdict,'BASELINE_ONLY_NO_RESTORE_PROOF');assert.ok(Object.values(a.initial).every(Boolean));});
test('02 same document, one millisecond drift',()=>{let m=make(),a=m.run();m.performance.timeOrigin--;let b=m.run();assert.equal(b.documentId,a.documentId);assert.equal(b.sameDocument,true);assert.equal(b.timing.deltaMs,-1);assert.equal(b.verdict,'SAME_DOCUMENT_NO_TRANSITION');});
test('03 trusted persisted pair, timing drift advisory',()=>{let m=make();m.run();m.emit('pagehide');m.performance.timeOrigin+=2;m.emit('pageshow');assert.equal(m.run().verdict,'RESTORE_OBSERVED');});
test('04 recreated context never counts as restore even back_forward',()=>{let a=make().run(),b=make({nav:'back_forward'}).run();assert.notEqual(a.documentId,b.documentId);assert.equal(b.verdict,'BASELINE_ONLY_NO_RESTORE_PROOF');});
test('05 untrusted events rejected',()=>{let m=make();m.run();m.emit('pagehide',true,false);m.emit('pageshow');assert.equal(m.run().verdict,'INCONCLUSIVE');});
test('06 nonpersisted show rejected',()=>{let m=make();m.run();m.emit('pagehide');m.emit('pageshow',false);assert.equal(m.run().verdict,'INCONCLUSIVE');});
test('07 nonpersisted hide rejected',()=>{let m=make();m.run();m.emit('pagehide',false);m.emit('pageshow');assert.equal(m.run().verdict,'INCONCLUSIVE');});
test('08 out of order rejected',()=>{let m=make();m.run();m.emit('pageshow');m.emit('pagehide');assert.equal(m.run().verdict,'INCONCLUSIVE');});
test('09 missing show rejected',()=>{let m=make();m.run();m.emit('pagehide');assert.equal(m.run().verdict,'INCONCLUSIVE');});
test('10 multiple transitions require fresh trial',()=>{let m=make();m.run();for(let i=0;i<2;i++){m.emit('pagehide');m.emit('pageshow');}assert.equal(m.run().verdict,'INCONCLUSIVE');});
test('11 overflow fail closed',()=>{let m=make();m.run();for(let i=0;i<17;i++)m.visibility('hidden');m.emit('pagehide');m.emit('pageshow');let b=m.run();assert.equal(b.overflow,true);assert.equal(b.verdict,'INCONCLUSIVE');});
test('12 prepared PDF observation, visibility and lifecycle order',()=>{let m=make();m.run();m.click('pdf-prepare');m.els['pdf-download'].disabled=false;m.mutate();m.visibility('hidden');m.els['pdf-download'].disabled=true;m.emit('pagehide');m.emit('pageshow');let b=m.run();assert.equal(b.preparedObserved,true);assert.ok(b.visibility[0].seq<b.lifecycle[0].seq);assert.equal(b.final.downloadDisabled,true);});
test('13 preview observation without prepare',()=>{let m=make();m.run();m.click('pdf-preview-btn');m.els['pdf-preview'].textContent='synthetic';m.mutate();m.emit('pagehide');m.els['pdf-preview'].textContent='';m.emit('pageshow');let b=m.run();assert.equal(b.previewObserved,true);assert.equal(b.preparedObserved,false);assert.equal(b.final.pdfPreviewEmpty,true);assert.ok(!JSON.stringify(b).includes('synthetic'));});
test('14 untrusted click excluded',()=>{let m=make();m.run();m.click('pdf-prepare',false);m.els['pdf-download'].disabled=false;m.mutate();assert.equal(m.run().preparedObserved,false);});
test('15 rejects foreign origin',()=>assert.equal(make({origin:'https://example.com'}).run().status,'DENIED_WRONG_LAB_PAGE'));
test('16 rejects neutral path',()=>assert.equal(make({path:'/away'}).run().status,'DENIED_WRONG_LAB_PAGE'));
test('17 rejects query and fragment',()=>{assert.equal(make({search:'?x=1'}).run().status,'DENIED_WRONG_LAB_PAGE');assert.equal(make({hash:'#x'}).run().status,'DENIED_WRONG_LAB_PAGE');});
test('18 missing control rejected',()=>assert.equal(make({missing:'pdf-preview'}).run().status,'BLOCKED_MISSING_CONTROLS'));
test('19 refuses coexistence with old observer',()=>{let m=make();m.win[Symbol.for('worknely.physical.bfcache.observer.v1')]={};assert.equal(m.run().status,'BLOCKED_OLD_OBSERVER_RELOAD_BEFORE_TRIAL');});
test('20 visibility changes not BFCache',()=>{let m=make();m.run();m.visibility('hidden');m.visibility('visible');assert.equal(m.run().verdict,'SAME_DOCUMENT_NO_TRANSITION');});
test('21 wrong document reference rejected',()=>{let m=make();m.run();m.win[Symbol.for('worknely.physical.bfcache.observer.v1.0.1')].doc={};m.emit('pagehide');m.emit('pageshow');assert.equal(m.run().verdict,'INCONCLUSIVE');});
test('22 restore observation does not imply security acceptance',()=>{let m=make();m.run();m.els['fullName'].value='synthetic';m.emit('pagehide');m.emit('pageshow');let b=m.run();assert.equal(b.verdict,'RESTORE_OBSERVED');assert.equal(b.final.fieldsEmpty,false);assert.ok(!JSON.stringify(b).includes('synthetic'));});
console.log(`${passed}/22 PASS (simulated VM only)`);
