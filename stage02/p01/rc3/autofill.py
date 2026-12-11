from pathlib import Path
import sys,re,hashlib,base64
root=Path(sys.argv[1])
p=root/'profile-guard.js'
s=p.read_bytes().decode()
anchor='blocked=false;document.body.inert=false;'
assert s.count(anchor)==1
s=s.replace(anchor,"for(const field of document.querySelectorAll('input:not([type=button]):not([type=submit]):not([type=checkbox]):not([type=radio]),textarea')){field.value='';}"+anchor)
lock_anchor="function lock(){blocked=true;document.body.inert=true;"
assert s.count(lock_anchor)==1
s=s.replace(lock_anchor,"function lock(){blocked=true;document.body.inert=true;document.activeElement?.blur?.();")
p.write_bytes(s.encode())
p=root/'index.html'
s=p.read_bytes().decode()
s=re.sub(r'<(input|textarea|form)\b([^>]*)>',lambda m:'<'+m[1]+re.sub(r'\sautocomplete=(?:"[^"]*"|\x27[^\x27]*\x27|[^\s>]+)','',m[2])+' autocomplete="off">',s)
digest=base64.b64encode(hashlib.sha256((root/'profile-guard.js').read_bytes()).digest()).decode()
s,n=re.subn(r'(src="/profile-guard\.js" integrity="sha256-)[^"]+',lambda m:m[1]+digest,s)
assert n==1
p.write_bytes(s.encode())
