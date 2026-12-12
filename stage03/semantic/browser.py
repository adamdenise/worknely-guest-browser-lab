import pathlib,json,subprocess,threading,http.server,functools,hashlib,sys
from playwright.sync_api import sync_playwright
p=pathlib.Path(__file__).parent
# Reuse frozen semantic assertions in browser, not rerun Node suite.
source=(p/'validate.cjs').read_text()
source=source.replace("require('./core.js');","").replace("const assert=require('node:assert/strict');","const assert={equal(a,b){if(a!==b)throw Error(JSON.stringify([a,b]))},ok(a){if(!a)throw Error('assertion failed')}};")
source=source[:source.index('console.log(JSON.stringify')]+ 'return {total,passed,failures};'
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(p)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/index.html'
out={}
with sync_playwright() as pw:
 for name in ['chromium','firefox','webkit']:
  with getattr(pw,name).launch() as b:
   page=b.new_page()
   page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(url.rsplit('/',1)[0]+'/') else route.abort())
   page.goto(url)
   result=page.evaluate('()=>{'+source+'}')
   ui=[]
   for lang in ['en','ro','it','de','fr','es']:
    page.select_option('#lang',lang)
    page.fill('#cv','Excel');page.fill('#job','Excel; SQL');page.click('#analyze')
    assert page.locator('#report').get_attribute('lang')==lang
    assert '1/2' in page.locator('#report').inner_text()
    assert '32/100' in page.locator('#report').inner_text()
    page.fill('#cv','<img src=x onerror=alert(1)>')
    assert page.locator('#report').inner_text()==''
    page.fill('#job','unrecognizedxyz');page.click('#analyze')
    assert '/100' not in page.locator('#report').inner_text()
    assert page.locator('#report img').count()==0
    page.evaluate("window.dispatchEvent(new Event('pagehide'))")
    assert page.input_value('#cv')=='' and page.input_value('#job')=='' and page.locator('#report').inner_text()==''
    ui.append(lang)
   out[name]={'version':b.version,'semantic':result,'ui_languages':ui}
server.shutdown()
print(json.dumps(out,ensure_ascii=False))
(p/'browser-results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
sys.exit(0 if all(v['semantic']['passed']==244 and len(v['ui_languages'])==6 for v in out.values()) else 1)
