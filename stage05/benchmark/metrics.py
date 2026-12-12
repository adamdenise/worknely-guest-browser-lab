"""Offline metrics infrastructure. Official benchmark deliberately unavailable."""
import math
LANGS=('en','ro','it','de','fr','es')
def ratio(a,b): return a/b if b else None
def counts(expected,predicted,universe):
    if not expected<=universe or not predicted<=universe: raise ValueError('unknown concept')
    return dict(tp=len(expected&predicted),fp=len(predicted-expected),fn=len(expected-predicted),tn=len(universe-(expected|predicted)))
def metrics(c):
    p=ratio(c['tp'],c['tp']+c['fp']);r=ratio(c['tp'],c['tp']+c['fn'])
    return {**c,'precision':p,'recall':r,'f1':ratio(2*c['tp'],2*c['tp']+c['fp']+c['fn'])}
def aggregate(rows):
    out={}
    for key in ('matched','eligibility'):
        out[key]=metrics({k:sum(r[key][k] for r in rows) for k in ('tp','fp','fn','tn')})
    out.update(n=len(rows),exact_pair_accuracy=ratio(sum(r['exact'] for r in rows),len(rows)),abstention=ratio(sum(r['abstain'] for r in rows),len(rows)),no_score_accuracy=ratio(sum(r['no_score_correct'] for r in rows),sum(r['no_score_expected'] for r in rows)),critical_false_credit=sum(r['critical_fp'] for r in rows),eligible_absent_false_credit=ratio(sum(r['absent_fp'] for r in rows),sum(r['absent_n'] for r in rows)),false_positive_cases=[{'id':r['id'],'concepts':r['fp_ids']} for r in rows if r['fp_ids']])
    return out
def evaluate_fixture(records,universe,*,mode='fixture'):
    if mode!='fixture': raise PermissionError('R08 OPEN: official benchmark locked')
    universe=set(universe)
    if len(universe)!=38: raise ValueError('taxonomy size')
    seen=set();rows=[]
    for item in records:
        if item.get('fixture_only') is not True: raise PermissionError('fixture marker required')
        i=item['id'];lang=item['lang'];split=item['split']
        if i in seen or lang not in LANGS or split not in ('evaluation','challenge'): raise ValueError('identity or split')
        seen.add(i);g=item['gold'];p=item['prediction']
        required=set(g['job']['mandatory']);asserted=set(g['cv']['asserted']);expected=required&asserted
        if type(p['ok']) is not bool: raise ValueError('prediction status')
        if p['ok']:
            m=set(p['matched']);missing=set(p['missing'])
            if m&missing or len(m)!=len(p['matched']) or len(missing)!=len(p['missing']) or not m|missing: raise ValueError('prediction sets')
            eligibility=m|missing
        else:
            if p['reason'] not in ('MISSING_INPUT','NO_RECOGNIZED_SKILLS') or p.get('matched') or p.get('missing'): raise ValueError('invalid abstention')
            m=set();eligibility=set()
        cm=counts(expected,m,universe);ce=counts(required,eligibility,universe)
        absent=required&set(g['cv']['absent']);fp=m-expected
        reason=g['noScore'];correct=not p['ok'] and p.get('reason')==reason
        exact=(correct if reason else p['ok'] and m==expected and eligibility==required)
        rows.append(dict(id=i,lang=lang,split=split,matched=cm,eligibility=ce,exact=exact,abstain=not p['ok'],no_score_expected=reason is not None,no_score_correct=reason is not None and correct,critical_fp=len(fp) if g['critical'] else 0,absent_fp=len(m&absent),absent_n=len(absent),fp_ids=sorted(fp)))
    report={}
    for split in ('evaluation','challenge'):
        subset=[r for r in rows if r['split']==split]
        overall=aggregate(subset);by={l:aggregate([r for r in subset if r['lang']==l]) for l in LANGS}
        macro={}
        for kind in ('matched','eligibility'):
            macro[kind]={}
            for k in ('precision','recall','f1'):
                vals=[by[l][kind][k] for l in LANGS]
                macro[kind][k]=sum(vals)/6 if all(v is not None for v in vals) else None
        report[split]={'overall':overall,'languages':by,'macro_language':macro}
    ev=report['evaluation'];ch=report['challenge']
    def at(v,t):return v is not None and v>=t
    m=ev['overall']['matched']
    gates={'micro':at(m['precision'],.95) and at(m['recall'],.85) and at(m['f1'],.89),'language':all(at(v['matched']['precision'],.90) and at(v['matched']['recall'],.80) and at(v['eligibility']['precision'],.90) and at(v['eligibility']['recall'],.90) for v in ev['languages'].values()),'critical':any(r['critical_fp'] or (r['split']=='challenge' and records[j]['gold']['critical']) for j,r in enumerate(rows) if r['split']=='challenge') and ch['overall']['critical_false_credit']==0,'no_score':all(report[s]['overall']['no_score_accuracy']==1 for s in report)}
    return {'fixture_only':True,'official_acceptance':False,'splits':report,'proposed_fixture_gates':gates}
