import pathlib,threading,http.server,functools,sys,base64,re,json
from playwright.sync_api import sync_playwright,expect
root=pathlib.Path(sys.argv[1]);engine=sys.argv[2]
headers=dict(l.strip().split(': ',1) for l in (root/'_headers').read_text().splitlines() if ': ' in l)
s=(root/'native-renderer.js').read_text();fonts=json.loads(re.search(r'INLINE_FONT_BYTES=Object.freeze\((\{.*?\})\);',s).group(1))
assert set(fonts)=={'NotoSans-Regular.ttf','NotoSans-Bold.ttf'}
for n,v in fonts.items():
 assert base64.b64decode(v)==(root/n).read_bytes();print('FONT_BYTES PASS',n,flush=True)
class H(http.server.SimpleHTTPRequestHandler):
 def end_headers(self):
  for k,v in headers.items():self.send_header(k,v)
  super().end_headers()
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(root)));threading.Thread(target=server.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{server.server_port}/index.html'
with sync_playwright() as pw:
 with getattr(pw,engine).launch() as b:
  print('ENGINE',b.version,flush=True)
  for mode in ['normal','bad_digest']:
   p=b.new_page(accept_downloads=True);requests=[];p.on('request',lambda r:requests.append(r.url));p.goto(url);expect(p.locator('#sample')).to_be_enabled();p.click('#sample');p.click('#build')
   p.evaluate("""mode=>{window.probe=[];const a=jspdf.jsPDF.API;for(const k of ['loadFile','html','addImage','addFileToVFS','existsFileInVFS','getFileFromVFS']){const f=a[k];if(typeof f!=='function')throw Error(k);a[k]=function(...args){probe.push([k,null]);const result=f.apply(this,args);if(k==='existsFileInVFS')probe.push(['exists_result',result]);return result}}if(mode==='bad_digest'){crypto.subtle.digest=async(...args)=>{probe.push(['digest_fault']);return new Uint8Array(32).buffer}}}""",mode)
   requests.clear();p.click('#pdf-prepare')
   if mode=='normal':
    expect(p.locator('#pdf-download')).to_be_enabled(timeout=20000)
    with p.expect_download() as e:p.click('#pdf-download')
    assert e.value.path().read_bytes().startswith(b'%PDF-')
   else:
    p.wait_for_function("()=>window.probe.some(x=>x[0]==='digest_fault') && !document.querySelector('#pdf-prepare').disabled")
    expect(p.locator('#pdf-download')).to_be_disabled()
   events=p.evaluate('probe');print(mode,events,requests,p.locator('#pdf-status').inner_text(),flush=True)
   assert not requests;assert not any(x[0] in ['loadFile','html','addImage'] for x in events)
   if mode=='normal':assert sum(x[0]=='addFileToVFS' for x in events)==2 and sum(x[0]=='exists_result' and x[1] is True for x in events)>=2
   else:assert not any(x[0]=='addFileToVFS' for x in events)
   print('PASS',mode,flush=True);p.close()
server.shutdown()
