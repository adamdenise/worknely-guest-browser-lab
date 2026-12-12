import hashlib,json,pathlib,subprocess,tempfile,random,collections,math
from closure import inspect_fixture,require,strict_json,keys,TAXONOMY,LANGS,counts,metrics
ROOT=pathlib.Path(__file__).resolve().parents[2]
CANDIDATE='0eb9a1210edd48bdd34c619917cf0d3c2ce5621558379949883c4633aac444ab'
def digest(b):return hashlib.sha256(b).hexdigest()
def encode(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
def fixture_only(mode):
    if mode!='fixture':raise PermissionError('B08/R08 OPEN')
def predict(raw,candidate,*,mode='fixture'):
    fixture_only(mode);require(digest(candidate)==CANDIDATE,'candidate pin')
    rows=strict_json(raw);require(type(rows) is list,'input list')
    seen=set();inputs=[]
    for a in rows:
        keys(a,'id resume job')
        require(type(a['id']) is str and a['id'].startswith('fixture-') and a['id'] not in seen,'fixture id')
        seen.add(a['id'])
        require(all(type(a[k]) is str and len(a[k].encode('utf-16-le'))//2<=30000 for k in ('resume','job')),'input bounds')
        inputs.append(a)
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d);(p/'core.js').write_bytes(candidate)
        js="require('./core.js');const fs=require('fs');const a=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(a.map(x=>({id:x.id,prediction:globalThis.WorknelyGuestCore.analyze(x.resume,x.job)}))));"
        q=subprocess.run(['node','-e',js],cwd=d,input=encode(inputs),capture_output=True,check=True,timeout=30)
        require(digest((p/'core.js').read_bytes())==CANDIDATE,'candidate changed')
    return encode(strict_json(q.stdout))
def freeze(path,raw):
    with pathlib.Path(path).open('xb') as f:f.write(raw)
    return digest(raw)
def manifest(inputs,predictions,gold,policy):
    return encode({'scope':'fixture-only','candidate':CANDIDATE,'inputs':digest(inputs),'predictions':digest(predictions),'gold':digest(gold),'policy':digest(policy),'infrastructure':{n:digest((ROOT/n).read_bytes()) for n in ('stage05/corpus/schema-v2.json','stage05/corpus/slots.json','stage05/corpus/validate_v2.py','stage05/benchmark/metrics.py','stage05/benchmark/hardening.py','stage05/benchmark/closure.py','stage05/benchmark/pipeline.py')}})
def verify_signature(raw,sig,key,anchor):
    require(digest(key)==anchor,'key anchor')
    # Exact DER SPKI prefix for Ed25519, 32-byte public key.
    require(len(key)==44 and key[:12]==bytes.fromhex('302a300506032b6570032100') and len(sig)==64,'Ed25519 only')
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d)
        for n,b in [('key',key),('sig',sig),('data',b'WORKNELY-MANIFEST-V1\x00'+raw)]:(p/n).write_bytes(b)
        q=subprocess.run(['openssl','pkeyutl','-verify','-pubin','-keyform','DER','-inkey',str(p/'key'),'-rawin','-in',str(p/'data'),'-sigfile',str(p/'sig')],capture_output=True,timeout=10)
        require(q.returncode==0,'signature invalid')
def evaluate_frozen(inputs,predictions,gold,policy,signed,sig,key,anchor,*,mode='fixture'):
    fixture_only(mode)
    require(signed==manifest(inputs,predictions,gold,policy),'manifest mismatch')
    verify_signature(signed,sig,key,anchor)
    a=strict_json(inputs);p=strict_json(predictions);g=strict_json(gold)
    require(strict_json(policy)=={'fixture_only':True},'fixture policy')
    ids=[x['id'] for x in a];require(len(ids)==len(set(ids)) and ids==[x['id'] for x in p] and ids==[x['input']['id'] for x in g],'ID binding')
    records=[]
    for i,x in enumerate(g):
        keys(x,'input gold');require(all(x['input'][k]==a[i][k] for k in ('id','resume','job')),'input binding')
        records.append({**x,'prediction':p[i]['prediction']})
    report=inspect_fixture({'fixture_only':True,'records':records})
    report['component_gate']=report['score_gate'] and all(d['components'] is not None and all(d['components'].values()) for d,x in zip(report['component_details'],records) if x['gold']['final']['scoring'] is not None)
    report['unknown_by_role']={k:sum(u['role']==k for x in records for u in x['gold']['final']['unknown']) for k in ('cv','job')}
    report['correlated_bootstrap']={s:correlated([x for x in records if x['input']['split']==s]) for s in ('evaluation','challenge')}
    report['consolidated_fixture_gate']=bool(report['distribution_gate'] and report['evaluation_concept_gate'] and report['component_gate'] and all(report['proposed_fixture_gates'].values()))
    require(signed==manifest(inputs,predictions,gold,policy),'post evaluation manifest mismatch')
    return report
def correlated(rows,reps=1000):
    families=collections.defaultdict(list)
    for x in rows:families[x['input']['family_group']].append(x)
    strata=collections.defaultdict(list)
    for group in families.values():strata[tuple(sorted({x['input']['lang'] for x in group}))].append(group)
    if not strata or any(len(v)<2 for v in strata.values()):return None
    rng=random.Random(1729);vals=[]
    for _ in range(reps):
        sample=[x for groups in strata.values() for _ in groups for x in rng.choice(groups)]
        cs=[]
        for x in sample:
            g=x['gold']['final'];p=x['prediction'];cs.append(counts(set(g['job']['mandatory'])&set(g['cv']['asserted']),set(p.get('matched',[])),TAXONOMY))
        f=metrics({k:sum(c[k] for c in cs) for k in ('tp','fp','fn','tn')})['f1']
        if f is None:return None
        vals.append(f)
    vals.sort();return {'lower':vals[math.floor(.025*(reps-1))],'upper':vals[math.ceil(.975*(reps-1))],'strata':len(strata),'reps':reps}
