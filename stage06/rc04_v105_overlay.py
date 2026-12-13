import pathlib,sys,hashlib,base64
p=pathlib.Path(sys.argv[1]); f=p/'jspdf-derived.js'; h=p/'index.html'
def sha(b): return hashlib.sha256(b).hexdigest()
b=f.read_bytes(); i=h.read_bytes()
assert sha(b)=='2117002e6046c735d8dffeba5a102b58ab271a3e0bcabe4799520638a29333ea'
assert sha(i)=='387be5d01ea03bbef3111fa0a2b462e849393d8460c9c6e01b592b01bd72a0f5'
s=b.decode()
for a,z,v in reversed([[110386,110386,"throw Error('WORKNELY_UNSUPPORTED_PDF_PATH');"],[112266,112266,"throw Error('WORKNELY_UNSUPPORTED_PDF_PATH');"],[169315,169315,"(charge(t.length),"],[169338,169338,")"],[183522,183522,"throw Error('WORKNELY_UNSUPPORTED_PDF_PATH');"],[189409,189409,"throw Error('WORKNELY_UNSUPPORTED_PDF_PATH');"],[192669,192670,";charge(n);const "],[192749,192749,"charge(n);"],[221726,221726,"(charge(16*n),"],[221739,221739,")"],[339861,339861,"throw Error('WORKNELY_UNSUPPORTED_PDF_PATH');"],[342580,342580,"throw Error('WORKNELY_UNSUPPORTED_PDF_PATH');"],[347439,347439,"throw Error('WORKNELY_UNSUPPORTED_PDF_PATH');"],[347839,347839,"throw Error('WORKNELY_UNSUPPORTED_PDF_PATH');"],[349318,349318,"throw Error('WORKNELY_UNSUPPORTED_PDF_PATH');"],[374444,374444,"throw Error('WORKNELY_UNSUPPORTED_PDF_PATH');"],[420215,420215,"(charge(32*n.length),"],[420235,420235,")"]]): s=s[:a]+v+s[z:]
n=s.encode(); assert sha(n)=='954a5feee16ce5984513ba35f8b8d13bd3fc62a281bd45593106ca8771607257'
o=base64.b64encode(hashlib.sha256(b).digest()); q=base64.b64encode(hashlib.sha256(n).digest()); assert i.count(o)==1
j=i.replace(o,q); assert sha(j)=='1f4402a956f7cfc2c8d29d3c7e681b36e2c544b131741ec55828afe031d28eb7'
f.write_bytes(n); h.write_bytes(j); print('V105 EXACT OVERLAY PASS')
