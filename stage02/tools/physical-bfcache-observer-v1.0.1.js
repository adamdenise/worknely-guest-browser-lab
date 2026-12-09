(() => {
  'use strict';
  const origin = 'https://worknely-stage02-safari-lab-7f42.pages.dev';
  const send = x => completion(JSON.stringify(x));
  if (location.origin !== origin || location.pathname !== '/' || location.search || location.hash) return send({status:'DENIED_WRONG_LAB_PAGE'});
  const key = Symbol.for('worknely.physical.bfcache.observer.v1.0.1');
  const d = document, el = id => d.getElementById(id);
  const fields = ['fullName','professionalTitle','contact','summary','experience','education','skills','resume','job'];
  const buttons = ['sample','build','analyze','clear','pdf-prepare','pdf-preview-btn','pdf-download','pdf-cancel'];
  if (![...fields,'preview','results','pdf-preview',...buttons].every(id => el(id))) return send({status:'BLOCKED_MISSING_CONTROLS'});
  const state = () => ({fieldsEmpty:fields.every(id=>el(id).value===''),cvEmpty:el('preview').textContent==='',atsEmpty:el('results').textContent==='',pdfPreviewEmpty:el('pdf-preview').textContent==='',downloadDisabled:el('pdf-download').disabled===true});
  const clock = () => {const t=performance.timeOrigin;return Number.isFinite(t)?t:null;};
  const nav = () => performance.getEntriesByType('navigation')[0]?.type ?? null;
  const timing = start => { const current=clock(); return {initial:start,current,deltaMs:start===null||current===null?null:current-start}; };
  const existing = window[key];
  if (existing) {
    const same = existing.doc === d;
    const e = existing.events;
    const pair = e.length===2 && e[0].kind==='pagehide' && e[1].kind==='pageshow' && e.every(x=>x.trusted&&x.persisted===true&&x.sameDocument);
    const verdict = !same||existing.overflow ? 'INCONCLUSIVE' : e.length===0 ? 'SAME_DOCUMENT_NO_TRANSITION' : pair ? 'RESTORE_OBSERVED' : 'INCONCLUSIVE';
    return send({version:'1.0.1',status:'READ',documentId:existing.id,sameDocument:same,timing:timing(existing.start),navigationType:nav(),lifecycle:e,visibility:existing.visibility,actions:existing.actions,preparedObserved:existing.prepared,previewObserved:existing.preview,overflow:existing.overflow,final:state(),verdict});
  }
  if (window[Symbol.for('worknely.physical.bfcache.observer.v1')]) return send({status:'BLOCKED_OLD_OBSERVER_RELOAD_BEFORE_TRIAL'});
  const o = {id:crypto.randomUUID(),doc:d,start:clock(),events:[],visibility:[],actions:[],prepared:false,preview:false,overflow:false,seq:0};
  const push = (list,item) => {if(list.length>=16){o.overflow=true;return;}list.push(item);};
  const observe = () => {
    const s=state();
    if(o.actions.includes('pdf-prepare')&&!s.downloadDisabled)o.prepared=true;
    if(o.actions.includes('pdf-preview-btn')&&!s.pdfPreviewEmpty)o.preview=true;
  };
  const lifecycle = (kind,e) => {observe();push(o.events,{seq:++o.seq,kind,trusted:e.isTrusted===true,persisted:typeof e.persisted==='boolean'?e.persisted:null,sameDocument:o.doc===document,state:state()});};
  window[key]=o;
  window.addEventListener('pagehide',e=>lifecycle('pagehide',e),true);
  window.addEventListener('pageshow',e=>lifecycle('pageshow',e),true);
  d.addEventListener('visibilitychange',e=>{observe();push(o.visibility,{seq:++o.seq,trusted:e.isTrusted===true,visible:d.visibilityState,state:state()});},true);
  d.addEventListener('click',e=>{if(!e.isTrusted)return;const id=e.target instanceof Element?e.target.closest('button')?.id:null;if(buttons.includes(id))push(o.actions,id);},true);
  const observer=new MutationObserver(observe);
  observer.observe(el('pdf-download'),{attributes:true,attributeFilter:['disabled']});
  observer.observe(el('pdf-preview'),{childList:true,subtree:true,characterData:true});
  send({version:'1.0.1',status:'ARMED_NEW',documentId:o.id,timing:timing(o.start),navigationType:nav(),initial:state(),verdict:'BASELINE_ONLY_NO_RESTORE_PROOF'});
})();
