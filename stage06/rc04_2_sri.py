import pathlib,hashlib,base64,sys
root=pathlib.Path(sys.argv[1])
p=root/'index.html'
raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='d9e0a94ae1221b86d0a827f9a9fe54835596b49ffd5a1f5a0426b7e6411dbd2d'
old=b'src="/coordinator.js" integrity="sha256-iNqMVYMPRtrOxW7hPn1X41MfTubBixSukb63XozLH6w="'
digest=hashlib.sha256((root/'coordinator.js').read_bytes()).digest()
assert digest.hex()=='1e5117e87e459f17625704a05b41275ec761c3e91bf6d9a1e768aa8ba3b54705'
assert raw.count(old)==1
new=b'src="/coordinator.js" integrity="sha256-'+base64.b64encode(digest)+b'"'
p.write_bytes(raw.replace(old,new))
print('SRI synchronized',hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
