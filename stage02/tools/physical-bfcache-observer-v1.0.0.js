(() => {
  'use strict';
  const ORIGIN = 'https://worknely-stage02-safari-lab-7f42.pages.dev';
  if (location.origin !== ORIGIN || location.pathname !== '/' || location.search || location.hash) {
    completion(JSON.stringify({status:'DENIED_WRONG_LAB_PAGE'})); return;
  }
  const key = Symbol.for('worknely.physical.bfcache.observer.v1');
  const d = document;
  const fieldIds = ['fullName','professionalTitle','contact','summary','experience','education','skills','resume','job'];
  const outputIds = ['preview','results','pdf-preview'];
  const el = id => d.getElementById(id);
  const read = () => ({
    fieldsEmpty: fieldIds.every(id => el(id) && el(id).value === ''),
    cvEmpty: !!el('preview') && el('preview').textContent === '',
    atsEmpty: !!el('results') && el('results').textContent === '',
    pdfPreviewEmpty: !!el('pdf-preview') && el('pdf-preview').textContent === '',
    downloadDisabled: !!el('pdf-download') && el('pdf-download').disabled === true
  });
  if (![...fieldIds,...outputIds,'pdf-download','pdf-prepare','pdf-preview-btn'].every(id => el(id))) {
    completion(JSON.stringify({status:'BLOCKED_MISSING_CONTROLS'})); return;
  }
  if (window[key]) {
    const o = window[key];
    completion(JSON.stringify({status:'READ',documentId:o.documentId,timeOrigin:o.timeOrigin,
      sameDocumentObject:o.doc === d,sameTimeOrigin:o.timeOrigin === performance.timeOrigin,
      events:o.events.slice(),overflow:o.overflow,actions:o.actions.slice(),
      preparedObserved:o.preparedObserved,previewObserved:o.previewObserved,final:read()}));
    return;
  }
  const o = {documentId:crypto.randomUUID(),timeOrigin:performance.timeOrigin,doc:d,
    events:[],actions:[],overflow:false,preparedObserved:false,previewObserved:false};
  const record = (kind,e) => {
    if (o.events.length >= 32) { o.overflow=true; return; }
    o.events.push({kind,trusted:e.isTrusted===true,
      persisted:typeof e.persisted==='boolean'?e.persisted:null,
      documentId:o.documentId,sameDocumentObject:o.doc===document,
      timeOrigin:performance.timeOrigin,visible:document.visibilityState,state:read()});
  };
  const observeState = () => {
    const s=read();
    if (o.actions.includes('pdf-prepare') && !s.downloadDisabled) o.preparedObserved=true;
    if (o.actions.includes('pdf-preview-btn') && !s.pdfPreviewEmpty) o.previewObserved=true;
  };
  const onClick = e => {
    if (!e.isTrusted) return;
    const id=e.target instanceof Element?e.target.closest('button')?.id:null;
    if (!['sample','build','analyze','clear','pdf-prepare','pdf-preview-btn','pdf-download','pdf-cancel'].includes(id)) return;
    if (o.actions.length>=32) {o.overflow=true;return;}
    o.actions.push(id);
  };
  window[key]=o;
  window.addEventListener('pagehide',e=>record('pagehide',e),true);
  window.addEventListener('pageshow',e=>record('pageshow',e),true);
  d.addEventListener('visibilitychange',e=>{observeState();record('visibilitychange',e);},true);
  d.addEventListener('click',onClick,true);
  const observer=new MutationObserver(observeState);
  observer.observe(el('pdf-download'),{attributes:true,attributeFilter:['disabled']});
  observer.observe(el('pdf-preview'),{childList:true,subtree:true,characterData:true});
  completion(JSON.stringify({status:'ARMED',documentId:o.documentId,timeOrigin:o.timeOrigin,initial:read()}));
})();
