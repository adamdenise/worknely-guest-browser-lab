from pipeline import *
from validate_v2 import validate
def admit(raw,predictions,gold,policy,custody,signed,sig,key,anchor,*,mode='fixture'):
    fixture_only(mode)
    c=strict_json(custody)
    keys(c,'fixture_only slots people history decisions assignments')
    require(c['fixture_only'] is True,'fixture custody')
    # Bind custody bytes to the signed manifest, not just the evaluation records.
    base=manifest(raw,predictions,gold,policy)
    envelope=encode({'manifest':strict_json(base),'custody':digest(custody)})
    require(signed==envelope,'custody manifest mismatch')
    verify_signature(envelope,sig,key,anchor)
    a=strict_json(raw);p=strict_json(predictions);g=strict_json(gold)
    require(strict_json(policy)=={'fixture_only':True},'fixture policy')
    ids=[x['id'] for x in a]
    require(ids==[x['id'] for x in p]==[x['input']['id'] for x in g],'ID binding')
    records=[]
    for i,x in enumerate(g):
        keys(x,'input gold');keys(a[i],'id resume job');keys(p[i],'id prediction')
        require(all(a[i][k]==x['input'][k] for k in a[i]),'input binding')
        records.append({**x,'prediction':p[i]['prediction']})
    schema=strict_json((ROOT/'stage05/corpus/schema-v2.json').read_bytes())
    # Fixture registry deliberately separate from the real unfilled registry.
    require(all(s['id'].startswith('fixture-') for s in c['slots']),'fixture slots')
    admission=validate(c['slots'],[x['input'] for x in records],[x['gold'] for x in records],schema,c['people'],c['history'],c['decisions'])
    report=inspect_fixture({'fixture_only':True,'records':records})
    report['admission']=admission
    report.update(diagnostics(records,c['assignments']))
    require(base==manifest(raw,predictions,gold,policy),'infrastructure changed')
    report['official_acceptance']=False
    report['external_gates']={'B08':'OPEN','R08':'OPEN'}
    return report
def diagnostics(records,assignments):
    require(type(assignments) is dict and set(assignments)=={x['input']['id'] for x in records},'assignment IDs')
    axes=collections.Counter();domains=collections.defaultdict(set);contexts=[];scored=[];unscored=[]
    for x in records:
        a=x['input'];g=x['gold']['final'];p=x['prediction'];z=assignments[a['id']]
        keys(z,'family context')
        if a['split']=='challenge':
            require(z['family'] in ('Excel','Git','CRM','Design','Healthcare','Languages') and z['context'] in ('explicit','ambiguous','negated','uncertain','mixed'),'challenge axis')
            axes[(a['lang'],z['family'],z['context'])]+=1
        else:require(z=={'family':None,'context':None},'evaluation axis')
        domains[(a['split'],a['lang'])].add(a['domain'])
        if g['scoring'] is not None:
            req=set(g['job']['mandatory']);z=g['scoring'];kw=math.floor(len(req&set(g['cv']['asserted']))/len(req)*100+.5);st=25*len(z['filled']);e=z['achievement']
            scored.append(bool(p['ok'] and p['keywordScore']==kw and p['structure']==st and p['evidence']==e and p['score']==math.floor(kw*.55+st*.30+e*.15+.5) and {f['label'] for f in p['findings'] if f['filled']}==set(z['filled'])))
        else:unscored.append(not p['ok'] and p.get('reason')==g['noScore'])
        for name,expected in [('review',g['cv']['review']),('negated',g['cv']['negated']),('optional',g['job']['optional']),('excluded',g['job']['excluded']),('jobReview',g['job']['uncertain'])]:
            # jobReview combines negation and uncertainty; gold does not separate job negation.
            value=None if name=='jobReview' or name not in p else metrics(counts(set(expected),set(p[name]),TAXONOMY))
            contexts.append({'id':a['id'],'category':name,'metrics':value})
    axis_gate=all(axes[(l,f,c)]==1 for l in LANGS for f in ('Excel','Git','CRM','Design','Healthcare','Languages') for c in ('explicit','ambiguous','negated','uncertain','mixed'))
    return {'challenge_axis_gate':axis_gate,'domain_inventory':{s:{l:sorted(domains[(s,l)]) for l in LANGS} for s in ('evaluation','challenge')},'domain_balance_gate':None,'designated_score_gate':bool(scored) and all(scored),'designated_no_score_gate':bool(unscored) and all(unscored),'context_metrics':contexts,'unknown_detection':None,'full_cv_extraction':None,'correlated_bootstrap':{s:correlated([x for x in records if x['input']['split']==s]) for s in ('evaluation','challenge')},'technical_ready_for_official':False}
