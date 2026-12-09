const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=fs.readFileSync(__dirname+'/probe.js','utf8');let count=0,id=0;
function make({host='worknely-bfcache-diag-20261210.pages.dev',protocol='https:',path='/d03',search='',hash='',navigation='navigate'}={}){
 const events={},docEvents={},elements={};
 for(const name of ['evidence','mark','away','marker'])elements[name]={textContent:'',disabled:true,href:null,removeAttribute(){},addEventListener(k,f){this[k]=f;}};
 const doc={getElementById:k=>elements[k],visibilityState:'visible',addEventListener:(k,f)=>docEvents[k]=f};
 let mutation;const ctx=vm.createContext({document:doc,location:{host,protocol,pathname:path,search,hash},crypto:{randomUUID:()=>`document-${++id}`},performance:{getEntriesByType:()=>[{type:navigation}]},addEventListener:(k,f)=>events[k]=f,MutationObserver:class{constructor(f){mutation=f;}observe(){}}});
 vm.runInContext(src,ctx);
 return {elements,doc,events,docEvents,read:()=>JSON.parse(elements.evidence.textContent),emit:(k,persisted=false,isTrusted=true)=>events[k]({persisted,isTrusted}),click:(trusted=true)=>{docEvents.click?.({isTrusted:trusted});elements.mark.click({isTrusted:trusted});mutation?.();},visibility:()=>docEvents.visibilitychange({isTrusted:true})};
}
function test(name,fn){fn();count++;console.log('PASS '+name);}
const start=(opts)=>{const a=make(opts);a.emit('pageshow');return a;};
test('01 correct origin baseline',()=>{let a=start();assert.equal(a.read().verdict,'NEW_BASELINE');assert.equal(a.read().marker,false);assert.equal(a.elements.mark.disabled,false);});
test('02 deny candidate host',()=>{let a=make({host:'worknely-stage02-safari-lab-7f42.pages.dev'});assert.equal(a.elements.evidence.textContent,'BLOCKED_WRONG_ORIGIN_OR_ROUTE');assert.equal(a.elements.mark.disabled,true);});
test('03 deny HTTP',()=>assert.equal(make({protocol:'http:'}).elements.evidence.textContent,'BLOCKED_WRONG_ORIGIN_OR_ROUTE'));
test('04 deny unknown path',()=>assert.equal(make({path:'/away'}).elements.evidence.textContent,'BLOCKED_WRONG_ORIGIN_OR_ROUTE'));
test('05 deny query and fragment',()=>{for(const opts of [{search:'?x=1'},{hash:'#x'}])assert.equal(make(opts).elements.evidence.textContent,'BLOCKED_WRONG_ORIGIN_OR_ROUTE');});
test('06 reject untrusted marker click',()=>{let a=start();a.click(false);assert.equal(a.read().marker,false);assert.equal(a.elements.away.href,null);});
test('07 trusted marker arms navigation',()=>{let a=start();a.click();assert.equal(a.read().verdict,'BASELINE_MARKED');assert.equal(a.elements.away.href,'/away');assert.equal(a.elements.mark.disabled,true);});
test('08 strict trusted restore',()=>{let a=start();a.click();const id=a.read().documentId;a.emit('pagehide',true);a.emit('pageshow',true);assert.equal(a.read().verdict,'RESTORE_OBSERVED');assert.equal(a.read().documentId,id);});
test('09 reject nonpersisted show',()=>{let a=start();a.click();a.emit('pagehide',true);a.emit('pageshow',false);assert.equal(a.read().verdict,'INCONCLUSIVE');});
test('10 reject nonpersisted hide',()=>{let a=start();a.click();a.emit('pagehide',false);a.emit('pageshow',true);assert.equal(a.read().verdict,'INCONCLUSIVE');});
test('11 reject untrusted lifecycle',()=>{let a=start();a.click();a.emit('pagehide',true,false);a.emit('pageshow',true);assert.equal(a.read().verdict,'INCONCLUSIVE');});
test('12 reject wrong order',()=>{let a=start();a.click();a.emit('pageshow',true);a.emit('pagehide',true);assert.equal(a.read().verdict,'INCONCLUSIVE');});
test('13 reject missing marker',()=>{let a=start();a.emit('pagehide',true);a.emit('pageshow',true);assert.equal(a.read().verdict,'INCONCLUSIVE');});
test('14 new document on history is baseline only',()=>{let a=start();a.click();let b=start({navigation:'back_forward'});assert.notEqual(a.read().documentId,b.read().documentId);assert.equal(b.read().verdict,'NEW_BASELINE');assert.equal(b.read().marker,false);});
test('15 extended observation',()=>{let a=start({path:'/d04'});a.click();a.visibility();a.emit('pagehide',true);a.emit('pageshow',true);let r=a.read();assert.equal(r.verdict,'RESTORE_OBSERVED');assert.equal(r.trustedClicks,1);assert.equal(r.mutations,1);assert.equal(r.visibility.length,1);});
test('16 minimal has no extended listeners',()=>{let a=start();assert.equal(a.docEvents.visibilitychange,undefined);assert.equal(a.docEvents.click,undefined);});
test('17 overflow fails closed',()=>{let a=start({path:'/d02'});a.click();for(let i=0;i<25;i++)a.visibility();a.emit('pagehide',true);a.emit('pageshow',true);assert.equal(a.read().verdict,'INCONCLUSIVE_OVERFLOW');});
test('18 repeated navigation requires fresh trial',()=>{let a=start();a.click();for(let i=0;i<2;i++){a.emit('pagehide',true);a.emit('pageshow',true);}assert.equal(a.read().verdict,'INCONCLUSIVE');});
console.log(`${count}/18 PASS (simulated VM, no browser)`);
