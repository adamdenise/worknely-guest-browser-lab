import sys,pathlib,threading,functools,http.server,hashlib
from playwright.sync_api import sync_playwright,expect
root=pathlib.Path(sys.argv[1]);engine=sys.argv[2]
pins=dict((n,d) for d,n in (l.split() for l in pathlib.Path('baseline/stage02/p01/rc3/SHA256SUMS').read_text().splitlines()))
pins.update({'core.js':'0eb9a1210edd48bdd34c619917cf0d3c2ce5621558379949883c4633aac444ab','app.js':'3d9a5e3b58fc0cb8f3c5737405defb136ffc4d193bfe3d3c0d1fb5e08e057c84','index.html':'d9e0a94ae1221b86d0a827f9a9fe54835596b49ffd5a1f5a0426b7e6411dbd2d'})
assert set(p.name for p in root.iterdir())==set(pins)
for n,d in pins.items():assert hashlib.sha256((root/n).read_bytes()).hexdigest()==d
headers=dict(l.strip().split(': ',1) for l in (root/'_headers').read_text().splitlines() if ': ' in l)
class H(http.server.SimpleHTTPRequestHandler):
 def end_headers(self):
  for k,v in headers.items():self.send_header(k,v)
  super().end_headers()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/index.html'
notes={'en':'Not an employer ATS score','ro':'Nu este scorul angajatorului','it':'Non è il punteggio del datore','de':'Kein Arbeitgeber-ATS-Wert','fr':'Ni score ATS employeur','es':'No es una puntuación del empleador'}
unscored={'en':'No scorable recognized vacancy requirements; no score.','ro':'Nicio cerință recunoscută eligibilă pentru scor.','it':'Nessun requisito riconosciuto valutabile; nessun punteggio.','de':'Keine bewertbaren erkannten Anforderungen; kein Wert.','fr':'Aucune exigence reconnue évaluable ; pas de score.','es':'Sin requisitos reconocidos evaluables; sin puntuación.'}
with sync_playwright() as pw:
 with getattr(pw,engine).launch() as b:
  print('ENGINE',b.version,flush=True)
  for width in [320,390]:
   ctx=b.new_context(viewport={'width':width,'height':844},has_touch=True)
   p=ctx.new_page();p.goto(url);expect(p.locator('#sample')).to_be_enabled(timeout=15000)
   for lang,note in notes.items():
    p.select_option('#locale',lang);p.select_option('#documentLanguage',lang)
    p.locator('#sample').tap();p.locator('#build').tap();p.locator('#analyze').tap()
    r=p.locator('#results');expect(r).to_contain_text(note);expect(r).to_contain_text('2/3')
    r.scroll_into_view_if_needed()
    assert p.evaluate("()=>document.documentElement.scrollWidth<=innerWidth+1"),'page overflow'
    assert r.evaluate("e=>e.scrollWidth<=e.clientWidth+1"),'report overflow'
    p.locator('#analyze').focus();expect(p.locator('#analyze')).to_be_focused()
    p.keyboard.press('Tab');assert p.evaluate("()=>document.activeElement!==document.querySelector('#analyze') && document.activeElement!==document.body")
    for id in ['locale','documentLanguage','resume','job','analyze']:
     assert p.locator('#'+id).evaluate("e=>!!(e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')||e.labels?.length||e.textContent.trim()&&e.tagName==='BUTTON')"),id
    p.fill('#resume','Excel <img src=x onerror=window.probeXSS=1>');p.fill('#job','Excel');p.locator('#analyze').tap()
    assert r.locator('img,script,iframe').count()==0 and p.evaluate('()=>window.probeXSS===undefined')
    p.fill('#job','zzqvvxxzzq');p.locator('#analyze').tap()
    actual=p.evaluate("()=>WorknelyGuestCore.analyze(document.querySelector('#resume').value,document.querySelector('#job').value)")
    print('NO_SCORE',width,lang,actual,repr(r.inner_text()),repr(p.locator('#status').inner_text()),flush=True)
    assert actual['ok'] is False and actual['reason']=='NO_RECOGNIZED_SKILLS' and 'score' not in actual,actual
    expect(p.locator('#status')).to_have_text(unscored[lang])
    expect(p.locator('#status')).to_have_attribute('role','status')
    expect(p.locator('#status')).to_have_attribute('aria-live','polite')
    expect(r).to_be_empty()
    assert '2/3' not in r.inner_text() and note not in r.inner_text()
    p.fill('#job','Excel');p.locator('#analyze').tap()
    expect(r).to_contain_text(note);expect(r).to_contain_text('1/1')
    print('MOBILE PASS',width,lang,flush=True)
   ctx.close()
server.shutdown()
