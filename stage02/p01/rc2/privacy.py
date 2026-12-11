from pathlib import Path
import sys,re,hashlib,base64
root=Path(sys.argv[1])
p=root/'style.css'
p.write_bytes(p.read_bytes()+b'\n/* A09: conceal document while admission is suspended. */\nbody[inert],body[inert] * { visibility: hidden !important; }\n')
p=root/'index.html'
s=p.read_bytes().decode()
digest=base64.b64encode(hashlib.sha256((root/'style.css').read_bytes()).digest()).decode()
s,n=re.subn(r'(href="/style\.css" integrity="sha256-)[^"]+',lambda m:m[1]+digest,s)
assert n==1,'stylesheet SRI anchor missing'
p.write_bytes(s.encode())
