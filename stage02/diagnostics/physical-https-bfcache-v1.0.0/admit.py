"""Read-only admission of the dedicated HTTPS diagnostic. Never use on the candidate."""
import hashlib, json, pathlib, ssl
from urllib.request import build_opener, HTTPSHandler, HTTPRedirectHandler, Request
from build import HOST, CSP

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def exact_tokens(value):
    return sorted(x.strip().lower() for x in value.split(',') if x.strip())

def check_response(route,expected,payload,headers,status):
    expected_type='text/javascript' if route=='/probe.js' else 'text/css' if route=='/style.css' else 'text/html'
    ctype=headers.get('Content-Type','').split(';',1)[0].strip().lower()
    if route=='/probe.js':type_ok=ctype in ('text/javascript','application/javascript')
    else:type_ok=ctype==expected_type
    gates={'status':status==200,'bytes':len(payload)==expected['bytes'],'sha256':hashlib.sha256(payload).hexdigest()==expected['sha256'],'cache':exact_tokens(headers.get('Cache-Control',''))==exact_tokens(expected['cache']),'csp':headers.get('Content-Security-Policy','')==CSP,'nosniff':headers.get('X-Content-Type-Options','').lower()=='nosniff','frame':headers.get('X-Frame-Options','').upper()=='DENY','referrer':headers.get('Referrer-Policy','')=='no-referrer','permissions':exact_tokens(headers.get('Permissions-Policy',''))==exact_tokens('camera=(), microphone=(), geolocation=(), payment=()'),'corp':headers.get('Cross-Origin-Resource-Policy','')=='same-origin','noindex':'noindex' in exact_tokens(headers.get('X-Robots-Tag','')),'noCookie':not headers.get('Set-Cookie'),'identityEncoding':headers.get('Content-Encoding','identity').lower()=='identity','contentType':type_ok}
    return {'route':route,'status':status,'actualSha256':hashlib.sha256(payload).hexdigest(),'actualCacheControl':headers.get('Cache-Control'),'gates':gates,'pass':all(gates.values())}

def admit():
    manifest=json.loads(pathlib.Path(__file__).with_name('manifest.json').read_text())
    origin='https://'+HOST
    assert manifest['origin']==origin and set(manifest['routes'])=={'/','/away','/probe.js','/style.css','/d01','/d02','/d03','/d04'}
    opener=build_opener(NoRedirect(),HTTPSHandler(context=ssl.create_default_context()))
    rows=[]
    for route,asset in manifest['routes'].items():
        expected={**manifest['assets'][asset],'cache':manifest['cachePolicies'][route]}
        try:
            request=Request(origin+route,headers={'Accept-Encoding':'identity','User-Agent':'Mozilla/5.0 (compatible; WorknelyDiagnosticAdmission/1.0)'})
            with opener.open(request,timeout=20) as r:
                body=r.read(expected['bytes']+1)
                row=check_response(route,expected,body,r.headers,r.status)
                row['canonicalURL']=r.geturl()==origin+route
                row['pass']=row['pass'] and row['canonicalURL']
                rows.append(row)
        except Exception as e:
            rows.append({'route':route,'pass':False,'error':type(e).__name__+': '+str(e)})
    report={'schema':'worknely.physical-https-diagnostic-admission.v1.0.0','origin':origin,'routes':rows,'passed':sum(x['pass'] for x in rows),'total':8,'physicalDevices':0,'scope':'diagnostic deployment only; not candidate acceptance'}
    print(json.dumps(report,indent=2))
    return 0 if report['passed']==report['total'] else 2
if __name__=='__main__':raise SystemExit(admit())
