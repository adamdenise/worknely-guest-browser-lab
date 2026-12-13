import pathlib,hashlib,base64,sys
p=pathlib.Path(sys.argv[1]); f=p/'jspdf-derived.js'; h=p/'index.html'
sha=lambda b:hashlib.sha256(b).hexdigest()
b=f.read_bytes(); i=h.read_bytes()
assert sha(b)=='954a5feee16ce5984513ba35f8b8d13bd3fc62a281bd45593106ca8771607257'
assert sha(i)=='1f4402a956f7cfc2c8d29d3c7e681b36e2c544b131741ec55828afe031d28eb7'
n=b
for anchor in [b'function ja(t){',b'function j(t,e){for(var n=0,r=0,i=new Array',b'this.encode=function(t,a){a&&R(a)']:
 assert n.count(anchor)==1,anchor
 pos=n.index(anchor)+anchor.index(b'{')+1
 n=n[:pos]+b"throw Error('WORKNELY_UNSUPPORTED_PDF_PATH');"+n[pos:]
assert sha(n)=='7cbb398891083355bd0e28b40dbe045351939bd6c6e6fbe1a50cef3685b6faa1'
o=base64.b64encode(hashlib.sha256(b).digest()); q=base64.b64encode(hashlib.sha256(n).digest())
assert i.count(o)==1
j=i.replace(o,q)
assert sha(j)=='22770e3a644fd94daa7ffecda8acf25006a96137685d7cec8114252795fc0bcb'
f.write_bytes(n);h.write_bytes(j)
print('V109 EXACT OVERLAY PASS')
