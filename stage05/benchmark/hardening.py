"""Fixture-only hardening; no official execution path."""
import hashlib,hmac,json,math,random,collections
from metrics import evaluate_fixture,counts,metrics,LANGS
TAXONOMY=frozenset(["Excel","Communication","Customer Service","Data Analysis","Teamwork","Problem Solving","SQL","Python","JavaScript","HTML","CSS","Project Management","Leadership","SEO","Marketing","Sales","Microsoft Word","Power BI","Tableau","Git","CRM","Administrative Support","Time Management","Attention to Detail","Adaptability","Research","Writing","Design","Healthcare","Languages","Spreadsheets","GitHub","Salesforce","HubSpot","Figma","Canva","Nursing","Bilingual"])
SECTIONS={'Professional summary','Experience','Education','Skills'}
def require(ok,msg):
    if not ok: raise ValueError(msg)
def strict_json(raw):
    def pairs(xs):
        d={}
        for k,v in xs:
            require(k not in d,'duplicate key');d[k]=v
        return d
    def bad(x):raise ValueError('nonfinite')
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)
def admit_fixture(raw,expected_sha256,*,mode='fixture'):
    if mode!='fixture':raise PermissionError('R08/B08 OPEN')
    require(hmac.compare_digest(hashlib.sha256(raw).hexdigest(),expected_sha256),'digest mismatch')
    rows=strict_json(raw)
    require(type(rows) is list,'records')
    return evaluate(rows)
def keys(x,k):
    require(type(x) is dict and set(x)==set(k.split()),'schema keys')
def concepts(x):
    require(type(x) is list and all(type(v) is str and v in TAXONOMY for v in x) and len(set(x))==len(x),'concept set')
    return set(x)
def score(m,n,s,e):return math.floor(math.floor(m/n*100+.5)*.55+s*25*.30+e*.15+.5)
def evaluate(rows):
    groups={};diagnostics=[];support={};clusters=collections.defaultdict(list)
    for x in rows:
        keys(x,'fixture_only id lang split family_group domain gold prediction')
        require(x['fixture_only'] is True and all(type(x[k]) is str and x[k].strip() for k in ('id','family_group','domain')),'fixture metadata')
        require(x['lang'] in LANGS and x['split'] in ('evaluation','challenge'),'partition')
        require(groups.setdefault(x['family_group'],x['split'])==x['split'],'cross split group')
        g=x['gold'];p=x['prediction'];keys(g,'job cv unknown critical noScore rationale scoring')
        keys(g['job'],'mandatory optional excluded uncertain');keys(g['cv'],'asserted negated review absent')
        for role in ('job','cv'):
            sets=[concepts(v) for v in g[role].values()]
            require(sum(map(len,sets))==len(set.union(*sets)),'overlapping labels')
        req=set(g['job']['mandatory']);pos=set(g['cv']['asserted'])
        require(req<=set().union(*(set(v) for v in g['cv'].values())),'unassessed mandatory')
        require(type(g['critical']) is bool and type(g['rationale']) is str and g['rationale'].strip(),'gold metadata')
        require(g['noScore'] in (None,'MISSING_INPUT','NO_RECOGNIZED_SKILLS'),'reason')
        require((g['noScore'] is None)==bool(req),'score applicability')
        require(type(g['unknown']) is list,'unknown list')
        for u in g['unknown']:
            keys(u,'role concept context');require(u['role'] in ('cv','job') and all(type(u[k]) is str and u[k].strip() for k in ('concept','context')),'unknown metadata')
        require(type(p) is dict and type(p.get('ok')) is bool,'prediction')
        expected=None
        if req:
            z=g['scoring'];keys(z,'filled achievement')
            require(type(z['filled']) is list and all(type(v) is str and v in SECTIONS for v in z['filled']) and len(set(z['filled']))==len(z['filled']) and type(z['achievement']) is int and z['achievement'] in (30,100),'score labels')
            expected=score(len(req&pos),len(req),len(z['filled']),z['achievement'])
        else:require(g['scoring'] is None,'no score labels')
        if p['ok']:
            keys(p,'ok matched missing score');m=concepts(p['matched']);concepts(p['missing'])
            require(type(p['score']) is int and 0<=p['score']<=100,'score range')
        else:
            keys(p,'ok reason');m=set()
        fp=m-(req&pos)
        errors={k:sorted(fp&set(v)) for k,v in g['cv'].items()}
        errors.update(nonmandatory=sorted(fp-req),missed=sorted((req&pos)-m),unassessed=sorted(fp-set().union(*(set(v) for v in g['cv'].values()))))
        diagnostics.append(dict(id=x['id'],split=x['split'],lang=x['lang'],unknown_gold_count=len(g['unknown']),unknown_detection=None,score_expected=expected,score_correct=None if expected is None else p['ok'] and p['score']==expected,errors=errors))
        k=(x['split'],x['lang']);a=support.setdefault(k,dict(n=0,positive=set(),negative=set(),domains=set(),groups=set()))
        a['n']+=1;a['positive'].update(req&pos);a['negative'].update(req-pos);a['domains'].add(x['domain']);a['groups'].add(x['family_group'])
        clusters[(x['split'],x['family_group'])].append(counts(req&pos,m,TAXONOMY))
    report=evaluate_fixture(rows,TAXONOMY)
    report['diagnostics']=diagnostics
    report['support']={s:{l:{k:sorted(v) if isinstance(v,set) else v for k,v in support.get((s,l),dict(n=0,positive=set(),negative=set(),domains=set(),groups=set())).items()} for l in LANGS} for s in ('evaluation','challenge')}
    report['distribution_gate']=all(a['n']==n and a['positive'] and a['negative'] for s,n in [('evaluation',100),('challenge',30)] for a in report['support'][s].values())
    report['bootstrap']={s:bootstrap([v for (sp,g),v in clusters.items() if sp==s]) for s in ('evaluation','challenge')}
    report['score_gate']=bool([d for d in diagnostics if d['score_expected'] is not None]) and all(d['score_correct'] is not False for d in diagnostics)
    return report
def bootstrap(groups,reps=1000,seed=1729):
    if len(groups)<2:return None
    rng=random.Random(seed);values=[]
    for _ in range(reps):
        sample=[c for _ in groups for c in rng.choice(groups)]
        v=metrics({k:sum(c[k] for c in sample) for k in ('tp','fp','fn','tn')})['f1']
        if v is None:return None
        values.append(v)
    values.sort()
    return {'lower':values[math.floor(.025*(reps-1))],'upper':values[math.ceil(.975*(reps-1))],'groups':len(groups),'reps':reps,'seed':seed}
