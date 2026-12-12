"""Offline corpus preflight. No engine execution or gold publication."""
import argparse, hashlib, json, pathlib, re, unicodedata, itertools, math
from datetime import datetime
from difflib import SequenceMatcher

def require(ok, msg):
    if not ok: raise ValueError(msg)
def digest(b): return hashlib.sha256(b).hexdigest()
def norm(s): return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
def unique_pairs(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,'duplicate JSON key')
        out[k]=v
    return out
def parse(s):
    return json.loads(s,object_pairs_hook=unique_pairs,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON')))
def read(p): return parse(p.read_text(encoding='utf-8'))
def jsonl(p): return [parse(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
def check_schema(v,s):
    if 'enum' in s: require(v in s['enum'],'enum')
    if 'const' in s: require(type(v)==type(s['const']) and v==s['const'],'const')
    types={'object':dict,'array':list,'string':str,'boolean':bool,'null':type(None)}
    if 'type' in s:
        t=s['type']; require(type(v) in [types[k] for k in (t if isinstance(t,list) else [t])],'type')
    if isinstance(v,dict) and 'properties' in s:
        require(set(s.get('required',[]))<=set(v),'required')
        require(set(v)<=set(s['properties']),'extra property')
        for k,a in v.items(): check_schema(a,s['properties'][k])
    if isinstance(v,list):
        if s.get('uniqueItems'): require(len({json.dumps(a,sort_keys=True) for a in v})==len(v),'duplicate item')
        for a in v: check_schema(a,s.get('items',{}))
    if isinstance(v,str):
        require(len(v)>=s.get('minLength',0) and len(v.encode('utf-16-le'))//2<=s.get('maxLength',10**9),'length')
def timestamp(s):
    t=datetime.fromisoformat(s.replace('Z','+00:00')); require(t.tzinfo is not None,'timezone'); return t
def semantic(l):
    return {k:({a:sorted(b) for a,b in v.items()} if k in ('job','cv') else sorted(v,key=lambda a:json.dumps(a,sort_keys=True)) if k=='unknown' else v) for k,v in l.items() if k!='rationale'}
def labels(l,row):
    for role in ('job','cv'):
        a=list(itertools.chain.from_iterable(l[role].values())); require(len(a)==len(set(a)),'incompatible labels')
    for u in l['unknown']: require(u['concept'].strip() and u['context'].strip(),'unknown context')
    mandatory=set(l['job']['mandatory']); cv=l['cv']
    require(mandatory<=set(itertools.chain.from_iterable(cv.values())),'mandatory CV label missing')
    reason='MISSING_INPUT' if not row['resume'].strip() or not row['job'].strip() else 'NO_RECOGNIZED_SKILLS' if not mandatory else None
    require(l['noScore']==reason,'no-score contract')
    require((l['scoring'] is None)==(reason is not None),'scoring applicability')
    if reason is None:
        k=math.floor(len(mandatory&set(cv['asserted']))/len(mandatory)*100+.5)
        st=25*len(l['scoring']['filled']); e=l['scoring']['achievement']
        return math.floor(k*.55+st*.30+e*.15+.5)
def validate(slots,rows,gold,schema,people,history,decisions):
    ids={s['id']:s for s in slots}; require(len(ids)==len(slots),'duplicate slot')
    require(len(rows)==len(gold)==len(slots),'incomplete corpus')
    require(set(ids)=={r['id'] for r in rows}=={g['id'] for g in gold},'ID mismatch')
    require(len({r['id'] for r in rows})==len(rows) and len({g['id'] for g in gold})==len(gold),'duplicate record')
    gm={g['id']:g for g in gold}; groups={}; sources={}; seen={}; texts=[]; coverage=set(); flags=set()
    for h in history:
        require(re.fullmatch('[0-9a-f]{64}',h['sha256']) is not None,'historical hash')
        require(digest(norm(h['text']).encode())==h['sha256'],'historical text hash')
        seen[h['sha256']]='historical'; texts.append(('historical:'+h['sha256'],norm(h['text']),'historical'))
    for row in rows:
        check_schema(row,schema['$defs']['input']); g=gm[row['id']]; check_schema(g,schema['$defs']['gold'])
        slot=ids[row['id']]; require(all(row[k]==slot[k] for k in ('split','lang')),'slot mismatch')
        for k in ('family_group','domain'): require(row[k].strip(),'blank metadata')
        p=row['provenance']; require(all(p[k].strip() for k in ('rights','source_id','author_id')),'provenance')
        for table,key in ((groups,row['family_group']),(sources,p['source_id'])):
            require(table.setdefault(key,row['split'])==row['split'],'cross split group/source')
        roles=[p['author_id'],g['reviewer_a'],g['reviewer_b']]+([g['adjudicator']] if g['adjudicator'] else [])
        require(len(set(roles))==len(roles),'role collision')
        for i,who in enumerate(roles):
            person=people[who]; require(person['independent'] is True and person['conflict_free'] is True and row['lang'] in person['languages'] and person['qualification'].strip(),'attestation')
            require(('author' if i==0 else 'reviewer' if i<3 else 'adjudicator') in person['roles'],'role qualification')
        require(timestamp(g['signed_at'])>=timestamp(row['authored_at']),'chronology')
        for k in ('labels_a','labels_b','final'): labels(g[k],row)
        a,b,f=map(lambda k:semantic(g[k]),('labels_a','labels_b','final'))
        require((a==b==f and g['adjudicator'] is None) or (a!=b and bool(g['adjudicator'])),'adjudication')
        if row['split']=='evaluation': coverage.update(g['final']['job']['mandatory'])
        for role in ('resume','job'):
            n=norm(row[role])
            if not n: continue
            h=digest(n.encode()); require(h not in seen,'exact duplicate'); seen[h]=row['id']
            for other,t,split in texts:
                if min(len(n),len(t))>=20 and min(len(n),len(t))/max(len(n),len(t))>=.85 and SequenceMatcher(None,n,t,autojunk=True).ratio()>=.9:
                    flags.add(tuple(sorted((row['id']+':'+role,other))))
            texts.append((row['id']+':'+role,n,row['split']))
    require(coverage==set(schema['$defs']['gold']['properties']['final']['properties']['job']['properties']['mandatory']['items']['enum']),'coverage')
    require(flags=={tuple(sorted(d['pair'])) for d in decisions if d['decision']=='DISTINCT' and d['reviewer'] in people and people[d['reviewer']]['independent'] is True and people[d['reviewer']]['conflict_free'] is True and d['rationale'].strip()},'unresolved similarity')
    return {'records':len(rows),'coverage':len(coverage),'similarity_flags':len(flags)}
def manifest(root,paths):
    result=[]
    for name in sorted(set(paths)):
        p=root/name; require(not p.is_symlink() and p.resolve().is_relative_to(root.resolve()) and p.is_file(),'unsafe manifest path')
        result.append(digest(p.read_bytes())+'  '+name)
    return '\n'.join(result)+'\n'
def main():
    p=argparse.ArgumentParser(); p.add_argument('private_dir',type=pathlib.Path); p.add_argument('--verify',action='store_true'); a=p.parse_args()
    root=a.private_dir; names=['slots.json','schema-v2.json','inputs.jsonl','gold.jsonl','people.json','history.json','similarity.json','candidate.js','metrics.py','acceptance.json','custody.json','validate_v2.py']
    for name in ('slots.json','schema-v2.json','validate_v2.py'):
        require((root/name).read_bytes()==pathlib.Path(__file__).with_name(name).read_bytes(),'infrastructure pin mismatch')
    custody=read(root/'custody.json'); require(custody['historical_inventory_complete'] is True and custody['policy_approved'] is True and custody['private_gold'] is True,'custody attestations')
    slots=read(root/'slots.json'); require(len(slots)==780 and all(sum(s['split']==split and s['lang']==lang for s in slots)==n for split,n in [('evaluation',100),('challenge',30)] for lang in ['en','ro','it','de','fr','es']),'slot distribution')
    require(digest((root/'candidate.js').read_bytes())=='0eb9a1210edd48bdd34c619917cf0d3c2ce5621558379949883c4633aac444ab','candidate pin')
    result=validate(slots,jsonl(root/'inputs.jsonl'),jsonl(root/'gold.jsonl'),read(root/'schema-v2.json'),read(root/'people.json'),read(root/'history.json'),read(root/'similarity.json'))
    m=manifest(root,names); target=root/'SHA256SUMS'
    if a.verify: require(target.read_text()==m,'manifest mismatch')
    else:
        with target.open('x',encoding='utf-8',newline='\n') as f:f.write(m)
    print(json.dumps(result))
if __name__=='__main__': main()
