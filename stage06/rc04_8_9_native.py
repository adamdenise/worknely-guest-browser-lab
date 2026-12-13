import time,pathlib,sys,hashlib,base64,threading,functools,http.server
import subprocess,tempfile,json,os
root=pathlib.Path(sys.argv[1])
pins={n:d for d,n in (l.split() for l in pathlib.Path('baseline/stage02/p01/rc3/SHA256SUMS').read_text().splitlines())}
pins.update({'core.js':'0eb9a1210edd48bdd34c619917cf0d3c2ce5621558379949883c4633aac444ab','app.js':'3d9a5e3b58fc0cb8f3c5737405defb136ffc4d193bfe3d3c0d1fb5e08e057c84','index.html':'d9e0a94ae1221b86d0a827f9a9fe54835596b49ffd5a1f5a0426b7e6411dbd2d','coordinator.js':'1e5117e87e459f17625704a05b41275ec761c3e91bf6d9a1e768aa8ba3b54705'})
html=(root/'index.html').read_bytes()
new=b'src="/coordinator.js" integrity="sha256-'+base64.b64encode(bytes.fromhex(pins['coordinator.js']))+b'"'
old=b'src="/coordinator.js" integrity="sha256-iNqMVYMPRtrOxW7hPn1X41MfTubBixSukb63XozLH6w="'
assert html.count(new)==1 and hashlib.sha256(html.replace(new,old)).hexdigest()==pins['index.html']
pins['index.html']=hashlib.sha256(html).hexdigest()
assert set(p.name for p in root.iterdir())==set(pins)
for n,d in pins.items():assert hashlib.sha256((root/n).read_bytes()).hexdigest()==d,n
print('EXACT PINS PASS',len(pins),flush=True)
headers=dict(l.strip().split(': ',1) for l in (root/'_headers').read_text().splitlines() if ': ' in l)
assert "worker-src 'none'" in headers['Content-Security-Policy']
class H(http.server.SimpleHTTPRequestHandler):
 def end_headers(self):
  for k,v in headers.items():self.send_header(k,v)
  super().end_headers()
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
# Playwright is used only to locate its pinned executable, never to launch or attach.
exe=os.environ['WN_NATIVE_CHROME']
assert pathlib.Path(exe).is_file()
base=f'http://127.0.0.1:{server.server_port}'
def x(*args):return subprocess.check_output(['xdotool',*args],text=True).strip()
def wait_title(marker,timeout=25):
 deadline=time.monotonic()+timeout
 title='no active window'
 while time.monotonic()<deadline:
  assert proc.poll() is None, f'Chromium exited: {proc.returncode}'
  try:title=x('getactivewindow','getwindowname')
  except subprocess.CalledProcessError:
   time.sleep(.2);continue
  if title.split(' - ')[0].startswith('WN-EVIDENCE '+marker):return title
  time.sleep(.2)
 raise AssertionError('Native title evidence missing: '+marker+' last='+title)
try:
 with tempfile.TemporaryDirectory() as tmp:
  ext=pathlib.Path(tmp)/'observer';ext.mkdir()
  (ext/'manifest.json').write_text(json.dumps({'manifest_version':3,'name':'Local visibility evidence','version':'1.0','content_scripts':[{'matches':['http://127.0.0.1/*'],'js':['observer.js'],'run_at':'document_idle'}]}))
  (ext/'observer.js').write_text("""(()=>{
 const candidate=location.pathname==='/index.html';
 const label=candidate?'CANDIDATE':(location.search==='?second'?'NEUTRAL2':'NEUTRAL1');
 const button=()=>document.querySelector('#pdf-download');
 let armed=false,hidden=false,denied=false,returned=false;
 const report=()=>{document.title='WN-EVIDENCE '+label+' '+(armed?'ARMED':'WAIT')+' '+(hidden?'HIDDEN':'NOHIDDEN')+' '+(denied?'DENIED':'NODENIAL')+' '+(returned?'RETURNED':'NORETURN');};
 document.addEventListener('visibilitychange',e=>{
 if(!e.isTrusted)return;
 if(document.visibilityState==='hidden'&&armed){hidden=true;queueMicrotask(()=>{denied=!candidate||!!button()?.disabled;report()});}
 if(document.visibilityState==='visible'&&hidden){returned=true;denied=denied&&(!candidate||!!button()?.disabled);report();}
 });
 if(!candidate){armed=true;report();return;}
 // Prepare synthetic CV via DOM controls; native tab switching is performed externally.
 const timer=setInterval(()=>{
 const sample=document.querySelector('#sample'),build=document.querySelector('#build'),prepare=document.querySelector('#pdf-prepare');
 if(!sample||sample.disabled||!build||!prepare)return;
 clearInterval(timer);sample.click();build.click();prepare.click();
 const ready=setInterval(()=>{if(button()&&!button().disabled){clearInterval(ready);armed=true;report()}},100);
 },100);
 report();
 })();""")
  args=[exe,'--user-data-dir='+tmp+'/profile','--no-first-run','--no-default-browser-check','--disable-extensions-except='+str(ext),'--load-extension='+str(ext),'--window-size=1100,800',base+'/away.html']
  print('NATIVE ARGS',args,flush=True)
  proc=subprocess.Popen(args,stdout=subprocess.DEVNULL,stderr=None)
  try:
   wait_title('NEUTRAL1 ARMED NOHIDDEN NODENIAL NORETURN')
   # Verify Chromium renderer seccomp and namespace isolation from procfs.
   deadline=time.monotonic()+15
   while True:
    renderers=[]
    for p in pathlib.Path('/proc').glob('[0-9]*'):
     try:
      cmd=(p/'cmdline').read_bytes().split(b'\x00')
      if b'--type=renderer' not in cmd or subprocess.run(['sudo','-n','readlink',str(p/'exe')],capture_output=True,text=True).stdout.strip()!=exe:continue
      status=dict(l.split(':',1) for l in (p/'status').read_text().splitlines() if ':' in l)
      renderers.append((p.name,status.get('Seccomp','').strip(),status.get('NoNewPrivs','').strip(),(ns:=subprocess.run(['sudo','-n','readlink',str(p/'ns/user')],capture_output=True,text=True)).returncode==0 and ns.stdout.strip()!=os.readlink('/proc/self/ns/user')))
     except (OSError,ValueError):continue
    if renderers and all(v[1:] == ('2','1',True) for v in renderers):break
    assert time.monotonic()<deadline, f'Sandbox evidence unavailable: {renderers}'
    time.sleep(.2)
   print('RENDERER SANDBOX PASS',renderers,flush=True)
   x('key','ctrl+t');x('type',base+'/away.html?second');x('key','Return')
   wait_title('NEUTRAL2 ARMED NOHIDDEN NODENIAL NORETURN')
   x('key','ctrl+shift+Tab')
   print('NEUTRAL',wait_title('NEUTRAL1 ARMED HIDDEN DENIED RETURNED'),flush=True)
   x('key','ctrl+l');x('type',base+'/index.html');x('key','Return')
   wait_title('CANDIDATE ARMED NOHIDDEN NODENIAL NORETURN')
   x('key','ctrl+Tab');wait_title('NEUTRAL2 ARMED HIDDEN DENIED RETURNED')
   x('key','ctrl+shift+Tab')
   print('CANDIDATE',wait_title('CANDIDATE ARMED HIDDEN DENIED RETURNED'),flush=True)
   print('RC07 NATIVE VISIBILITY PASS',flush=True)
  finally:
   proc.terminate()
   try:proc.wait(timeout=10)
   except subprocess.TimeoutExpired:proc.kill();proc.wait()
finally:server.shutdown()
