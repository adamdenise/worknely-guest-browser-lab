"""Apply only to the exact Stage 06.03 coordinator; no ATS or CSP changes."""
import hashlib, pathlib, sys
p=pathlib.Path(sys.argv[1])/'coordinator.js'
raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='88da8c55830f46dacec56ee13e7d57e3531f4ee6c18b14ae91beb75e8ccb1fac'
s=raw.decode()
s=s.replace("const timer=setTimeout(()=>{if(active===job){revision++;ready=null;controller.abort();resolve(fail('TIMEOUT'))}},timeout);", """const deadline=clock()+timeout;
    function expire(){if(current()){revision++;ready=null;controller.abort();resolve(fail('TIMEOUT'));}}
    function withinDeadline(){if(!current())return false;if(clock()>=deadline){expire();return false;}return true;}
    const timer=setTimeout(expire,timeout);""")
s=s.replace('if(!current())return;','if(!withinDeadline())return;')
s=s.replace('ready={bytes,deadline:clock()+ttl','if(!withinDeadline())return;\n        ready={bytes,deadline:clock()+ttl')
s=s.replace('catch(e){if(current())','catch(e){if(withinDeadline())')
out=s.encode()
assert hashlib.sha256(out).hexdigest()=='1e5117e87e459f17625704a05b41275ec761c3e91bf6d9a1e768aa8ba3b54705'
p.write_bytes(out)
