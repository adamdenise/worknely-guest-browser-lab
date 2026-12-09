"""Synthetic loopback-only BFCache diagnostic; never a candidate or production test."""
import argparse
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import urlopen

POLICIES = {'no-store': 'no-store', 'cacheable': 'private, max-age=60'}
MODES = ('minimal', 'extended')
CSP = "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'none'; font-src 'none'; img-src 'none'; object-src 'none'; frame-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'; worker-src 'none'; manifest-src 'none'"
HTML = b'''<!doctype html><meta charset="utf-8"><title>BFCache diagnostic only</title><h1>Diagnostic only - synthetic fixture</h1><button id="mark">Set synthetic marker</button><p id="marker">EMPTY</p><a id="away" href="/away">Neutral page</a><pre id="evidence"></pre><script src="/probe.js" defer></script>'''
AWAY = b'<!doctype html><meta charset="utf-8"><title>Neutral</title><h1>Neutral diagnostic page</h1>'
JS = b'''(() => {
  'use strict';
  const marker=document.getElementById('marker'), out=document.getElementById('evidence');
  const mode=location.pathname.split('/')[3];
  const id=crypto.randomUUID(), doc=document, events=[], visibility=[];
  let overflow=false, mutations=0, trustedClicks=0;
  const push=(list,item)=>{if(list.length>=32)overflow=true;else list.push(item);};
  const render=()=>{out.textContent=JSON.stringify({id,mode,events,visibility,overflow,mutations,trustedClicks,marker:marker.textContent==='SET',navigationType:performance.getEntriesByType('navigation')[0]?.type??null});};
  const record=(kind,e)=>{push(events,{kind,trusted:e.isTrusted,persisted:e.persisted,sameDocument:document===doc});render();};
  addEventListener('pageshow',e=>record('pageshow',e));
  addEventListener('pagehide',e=>record('pagehide',e));
  document.getElementById('mark').addEventListener('click',()=>{marker.textContent='SET';render();});
  if(mode==='extended'){
    document.addEventListener('visibilitychange',e=>{push(visibility,{trusted:e.isTrusted,visible:document.visibilityState});render();},true);
    document.addEventListener('click',e=>{if(e.isTrusted)trustedClicks++;},true);
    new MutationObserver(()=>{mutations++;render();}).observe(marker,{childList:true,characterData:true,subtree:true});
  }
  render();
})();'''

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        if self.headers.get('Host') != f'127.0.0.1:{self.server.server_port}':
            self.send_error(403)
            return
        parts = self.path.split('/')
        cache, kind, body, status = 'no-store', 'text/html; charset=utf-8', b'Not found', 404
        if len(parts) == 4 and parts[1] == 'case' and parts[2] in POLICIES and parts[3] in MODES:
            cache, body, status = POLICIES[parts[2]], HTML, 200
        elif self.path == '/away':
            body, status = AWAY, 200
        elif self.path == '/probe.js':
            kind, body, status = 'text/javascript; charset=utf-8', JS, 200
        self.send_response(status)
        for k, v in {'Cache-Control':cache, 'Content-Type':kind, 'Content-Length':str(len(body)), 'Content-Security-Policy':CSP, 'X-Content-Type-Options':'nosniff', 'X-Frame-Options':'DENY', 'Referrer-Policy':'no-referrer', 'Permissions-Policy':'camera=(), microphone=(), geolocation=(), payment=()', 'Cross-Origin-Resource-Policy':'same-origin', 'X-Robots-Tag':'noindex, nofollow'}.items():
            self.send_header(k,v)
        self.end_headers()
        self.wfile.write(body)


def classify(before, after):
    ev = after['events']
    if after['overflow'] or not ev:
        return 'INCONCLUSIVE'
    pair = len(ev)==3 and [(e['kind'],e['persisted']) for e in ev]==[('pageshow',False),('pagehide',True),('pageshow',True)] and all(e['trusted'] and e['sameDocument'] for e in ev)
    if before['id']==after['id'] and pair and after['marker']:
        return 'RESTORE_OBSERVED'
    if before['id']!=after['id'] and len(ev)==1 and ev[0]['kind']=='pageshow' and ev[0]['trusted'] and ev[0]['persisted'] is False and not after['marker']:
        return 'NEW_DOCUMENT_OBSERVED'
    return 'INCONCLUSIVE'


def run(server, engine, executable, repeats):
    from playwright.sync_api import sync_playwright
    base = f'http://127.0.0.1:{server.server_port}'
    headers = []
    for policy in POLICIES:
        for mode in MODES:
            route = f'/case/{policy}/{mode}'
            with urlopen(base+route) as r:
                assert r.status==200 and r.read()==HTML
                assert r.headers['Cache-Control']==POLICIES[policy] and r.headers['Content-Security-Policy']==CSP
                assert not r.headers.get('Set-Cookie')
                headers.append({'route':route,'cache':r.headers['Cache-Control'],'pass':True})
    with sync_playwright() as pw:
        opts = {'headless':True}
        if executable: opts['executable_path']=executable
        if engine=='chromium': opts['ignore_default_args']=['--disable-back-forward-cache']
        browser = getattr(pw, engine).launch(**opts)
        def read(p):
            p.wait_for_function("JSON.parse(document.getElementById('evidence')?.textContent || '{}').events?.at(-1)?.kind === 'pageshow'")
            return json.loads(p.locator('#evidence').inner_text())
        rows=[]
        try:
            for policy in POLICIES:
                for mode in MODES:
                    for trial in range(1,repeats+1):
                        ctx=browser.new_context()
                        try:
                            p=ctx.new_page()
                            p.goto(f'{base}/case/{policy}/{mode}')
                            read(p);p.locator('#mark').click();before=read(p)
                            assert before['marker'] and len(before['events'])==1 and before['events'][0]['trusted'] and before['events'][0]['persisted'] is False
                            p.locator('#away').click();p.wait_for_url(base+'/away')
                            p.go_back(wait_until='commit');p.wait_for_url(f'{base}/case/{policy}/{mode}');after=read(p)
                            rows.append({'policy':policy,'mode':mode,'trial':trial,'before':before,'after':after,'verdict':classify(before,after)})
                        finally: ctx.close()
            ctx=browser.new_context()
            try:
                p=ctx.new_page();p.goto(base+'/case/cacheable/minimal');read(p);p.locator('#mark').click();before=read(p);p.reload();after=read(p)
                negative={'before':before,'after':after,'verdict':classify(before,after)}
                assert negative['verdict']=='NEW_DOCUMENT_OBSERVED'
            finally: ctx.close()
            return {'schema':'worknely.isolated-bfcache-diagnostic.v1.0.0','engine':engine,'browserVersion':browser.version,'transport':'loopback HTTP, not candidate HTTPS','physicalDevices':0,'headerChecks':headers,'rows':rows,'negativeReload':negative,'positiveCalibration':any(r['policy']=='cacheable' and r['mode']=='minimal' and r['verdict']=='RESTORE_OBSERVED' for r in rows),'scope':'diagnostic fixture only; no candidate acceptance'}
        finally: browser.close()


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--engine',choices=['chromium','webkit'],default='chromium');p.add_argument('--executable');p.add_argument('--repeats',type=int,choices=[1,2,3],default=2);p.add_argument('--serve',action='store_true');p.add_argument('--port',type=int,default=0);args=p.parse_args()
    with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server:
        if args.serve:
            print(f'http://127.0.0.1:{server.server_port}/case/cacheable/minimal',flush=True);server.serve_forever()
        else:
            threading.Thread(target=server.serve_forever,daemon=True).start()
            try: print(json.dumps(run(server,args.engine,args.executable,args.repeats),indent=2))
            finally: server.shutdown()
