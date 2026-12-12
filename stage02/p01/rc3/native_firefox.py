import pathlib,sys,threading,functools,time,hashlib
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.ui import WebDriverWait
root=pathlib.Path(sys.argv[1])
pins=dict((n,h) for h,n in (x.split() for x in pathlib.Path(sys.argv[2]).read_text().splitlines()))
assert set(pins)=={p.name for p in root.iterdir()}
assert all(hashlib.sha256((root/n).read_bytes()).hexdigest()==h for n,h in pins.items())
headers=dict(x.strip().split(': ',1) for x in (root/'_headers').read_text().splitlines() if ': ' in x)
requests=[]
class Candidate(SimpleHTTPRequestHandler):
 def do_GET(self):
  requests.append(self.path)
  super().do_GET()
 def end_headers(self):
  for k,v in headers.items():self.send_header(k,v)
  super().end_headers()
class Neutral(SimpleHTTPRequestHandler):
 def do_GET(self):
  if self.path not in ('/a','/b','/no-store','/no-cache','/matched-cache','/matched-no-store'):self.send_error(404);return
  b=b'<!doctype html><title>Neutral calibration</title><p>No user data</p>'
  self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Cache-Control',{'/no-store':'no-store','/no-cache':'no-cache','/matched-no-store':'no-store'}.get(self.path,'max-age=60'));self.send_header('Content-Length',str(len(b)))
  if self.path.startswith('/matched-'):
   for k,v in headers.items():
    if k.lower() not in ('cache-control','content-type','content-length'):self.send_header(k,v)
  self.end_headers();self.wfile.write(b)
servers=[ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Candidate,directory=str(root))),ThreadingHTTPServer(('127.0.0.1',0),Neutral)]
for s in servers:threading.Thread(target=s.serve_forever,daemon=True).start()
origin,neutral=['http://127.0.0.1:'+str(s.server_port) for s in servers]
def arm(d):
 return d.execute_script("window.__wnFF={id:crypto.randomUUID(),events:[]};for(const t of ['pagehide','pageshow'])addEventListener(t,e=>{if(e.isTrusted)__wnFF.events.push([t,e.persisted])});return __wnFF.id")
def check(d,token):
 q=d.execute_script("return {id:window.__wnFF?.id??null,events:window.__wnFF?.events??[],nav:performance.getEntriesByType('navigation')[0]?.type}")
 return q['id']==token and q['events']==[['pagehide',True],['pageshow',True]],q
results=[]
for enabled in (True,False):
 o=Options()
 o.set_preference('browser.sessionhistory.max_total_viewers',8 if enabled else 0)
 d=webdriver.Firefox(options=o)
 try:
  print('FIREFOX_VERSION',d.capabilities.get('browserVersion'),flush=True)
  d.get(neutral+'/a');token=arm(d);d.get(neutral+'/b');d.back();time.sleep(.7)
  real,q=check(d,token);print('FIREFOX_CALIBRATION',enabled,real,q,flush=True)
  results.append(real if enabled else not real and q['id'] is None and q['nav']=='back_forward')
 finally:d.quit()
# Neutral fixtures only: isolate HTTP policy without modifying RC3.
for policy in ('/a','/no-store','/no-cache','/matched-cache','/matched-no-store'):
 for trial in range(3):
  o=Options();o.set_preference('browser.sessionhistory.max_total_viewers',8)
  d=webdriver.Firefox(options=o)
  try:
   d.get(neutral+policy);token=arm(d);d.get(neutral+'/b');d.back();time.sleep(.7)
   real,q=check(d,token)
   print('FIREFOX_POLICY_DIAGNOSTIC',policy,trial,real,q,flush=True)
  finally:d.quit()
for trial in range(3):
 o=Options();o.set_preference('browser.sessionhistory.max_total_viewers',8)
 d=webdriver.Firefox(options=o)
 try:
  d.get(origin+'/index.html')
  WebDriverWait(d,15).until(lambda x:x.execute_script('return window.WorknelyGuestProfileBlocked===false'))
  d.find_element('id','fullName').send_keys('NATIVE_SYNTHETIC_SENTINEL')
  assert d.find_element('id','fullName').get_attribute('value')=='NATIVE_SYNTHETIC_SENTINEL'
  before=d.execute_script('return performance.timeOrigin');count=requests.count('/index.html')
  token=arm(d);d.get(origin+'/away.html');d.back();time.sleep(.7)
  real,q=check(d,token)
  empty=d.find_element('id','fullName').get_attribute('value')==''
  print('FIREFOX_RC3',trial,real,empty,q,flush=True)
  after=d.execute_script('return performance.timeOrigin')
  delta=requests.count('/index.html')-count
  print('FIREFOX_PATH_EVIDENCE',trial,{'sameTimeOrigin':before==after,'httpDelta':delta,'empty':empty},flush=True)
  assert empty,'sensitive field revived'
  if not real:assert before!=after and delta>=1 and q['id'] is None,'fresh path identity unresolved'
  WebDriverWait(d,15).until(lambda x:x.execute_script('return window.WorknelyGuestProfileBlocked===false'))
  for _ in range(10):
   assert d.find_element('id','fullName').get_attribute('value')=='','delayed field revival'
   time.sleep(.2)
  # P01.02.6: classify native paths separately; never label a reload as BFCache.
  fresh=(not real and before!=after and delta>=1 and q['id'] is None and q['nav']=='back_forward')
  assert real or fresh,'unclassified history traversal'
  if real:assert before==after and delta==0,'restoration identity mismatch'
  print('FIREFOX_SECURITY_PATH',trial,'AUTHENTIC_BFCACHE' if real else 'FRESH_HISTORY_DOCUMENT',flush=True)
  results.append((real or fresh) and empty)
 finally:d.quit()
assert all(results),results
