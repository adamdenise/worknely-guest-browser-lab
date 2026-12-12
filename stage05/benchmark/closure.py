import pathlib,sys,hashlib,subprocess,tempfile,collections,math
from hardening import *
from metrics import counts
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'corpus'))
from validate_v2 import check_schema,labels,timestamp,semantic
ROOT=pathlib.Path(__file__).resolve().parent.parent
def signed_fixture(raw,signature,public_key,expected_key_digest,*,mode='fixture'):
    if mode!='fixture':raise PermissionError('R08/B08 OPEN')
    require(hashlib.sha256(public_key).hexdigest()==expected_key_digest,'key pin')
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d)
        for n,b in [('key',public_key),('sig',signature),('data',b'WORKNELY-FIXTURE-V1\x00'+raw)]: (p/n).write_bytes(b)
        q=subprocess.run(['openssl','pkeyutl','-verify','-pubin','-inkey',str(p/'key'),'-rawin','-in',str(p/'data'),'-sigfile',str(p/'sig')],capture_output=True,timeout=10)
        require(q.returncode==0,'signature invalid')
    return inspect_fixture(strict_json(raw))
def inspect_fixture(bundle):
    keys(bundle,'fixture_only records')
    require(bundle['fixture_only'] is True and type(bundle['records']) is list,'fixture only')
    schema=strict_json((ROOT/'corpus/schema-v2.json').read_bytes())['$defs']
    require(set(schema['gold']['properties']['final']['properties']['job']['properties']['mandatory']['items']['enum'])==TAXONOMY,'taxonomy pin')
    projected=[];details=[];support=collections.defaultdict(collections.Counter);clusters=collections.defaultdict(lambda:collections.defaultdict(list))
    for x in bundle['records']:
        keys(x,'input gold prediction')
        a,g,p=x['input'],x['gold'],x['prediction']
        check_schema(a,schema['input']);check_schema(g,schema['gold'])
        require(a['id']==g['id'] and a['id'].startswith('fixture-'),'fixture identity')
        require(timestamp(g['signed_at'])>=timestamp(a['authored_at']),'chronology')
        roles=[a['provenance']['author_id'],g['reviewer_a'],g['reviewer_b']]+([g['adjudicator']] if g['adjudicator'] else [])
        require(len(roles)==len(set(roles)),'role collision')
        for k in ('labels_a','labels_b','final'):labels(g[k],a)
        u,v,w=[semantic(g[k]) for k in ('labels_a','labels_b','final')]
        require((u==v==w and g['adjudicator'] is None) or (u!=v and bool(g['adjudicator'])),'adjudication')
        f=g['final'];req=set(f['job']['mandatory']);pos=set(f['cv']['asserted'])
        require(type(p) is dict and type(p.get('ok')) is bool,'prediction')
        component=None
        if p['ok']:
            keys(p,'ok matched missing score keywordScore structure evidence findings review negated jobReview optional excluded')
            m=concepts(p['matched']);n=concepts(p['missing'])
            for k in ('review','negated','jobReview','optional','excluded'):concepts(p[k])
            require(not m&n and bool(m|n),'prediction eligibility')
            require(type(p['findings']) is list and len(p['findings'])==4,'findings')
            for z in p['findings']:
                keys(z,'label found filled');require(z['label'] in SECTIONS and type(z['found']) is bool and type(z['filled']) is bool and (not z['filled'] or z['found']),'finding')
            require({z['label'] for z in p['findings']}==SECTIONS,'section labels')
            for k in ('score','keywordScore','structure','evidence'):require(type(p[k]) is int and 0<=p[k]<=100,'component type')
            require(p['evidence'] in (30,100),'evidence range')
            kw=math.floor(len(m)/len(m|n)*100+.5);st=25*sum(z['filled'] for z in p['findings'])
            require(p['keywordScore']==kw and p['structure']==st and p['score']==math.floor(kw*.55+st*.30+p['evidence']*.15+.5),'internal arithmetic')
            if f['scoring'] is not None:
                z=f['scoring'];component={'keyword':kw==math.floor(len(req&pos)/len(req)*100+.5),'structure':st==25*len(z['filled']),'evidence':p['evidence']==z['achievement'],'sections':{q['label'] for q in p['findings'] if q['filled']}==set(z['filled'])}
            pred={k:p[k] for k in ('ok','matched','missing','score')}
        else:
            require(set(p) in ({'ok','reason'},{'ok','reason','review','negated','jobReview','optional','excluded'}),'abstention fields')
            for k in set(p)-{'ok','reason'}:concepts(p[k])
            m=set();pred={k:p[k] for k in ('ok','reason')}
        projected.append({**{k:a[k] for k in ('id','lang','split','family_group','domain')},'fixture_only':True,'gold':f,'prediction':pred})
        key=(a['split'],a['lang'])
        for c in req:support[key][(c,'positive' if c in pos else 'negative')]+=1
        clusters[key][a['family_group']].append(counts(req&pos,m,TAXONOMY))
        details.append({'id':a['id'],'components':component,'unknown_detection':None,'unknown_reason':'not exposed by candidate','full_cv_extraction':None})
    report=evaluate(projected)
    report['component_details']=details
    report['concept_support']={s:{l:{c:{k:support[(s,l)][(c,k)] for k in ('positive','negative')} for c in sorted(TAXONOMY)} for l in LANGS} for s in ('evaluation','challenge')}
    report['per_language_bootstrap']={s:{l:bootstrap(list(clusters[(s,l)].values())) for l in LANGS} for s in ('evaluation','challenge')}
    report['evaluation_concept_gate']=all(v['positive'] and v['negative'] for l in report['concept_support']['evaluation'].values() for v in l.values())
    report['official_acceptance']=False
    return report
