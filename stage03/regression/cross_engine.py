import json, pathlib, sys
from playwright.sync_api import sync_playwright
p=pathlib.Path(__file__).parent
rows=json.loads((p/'cases.json').read_text())
assert len(rows)==65
out={}
with sync_playwright() as pw:
 for name in ['firefox','webkit']:
  try:
   with getattr(pw,name).launch() as b:
    page=b.new_page();page.route('**/*',lambda route:route.abort());page.add_script_tag(path=str(p/'core.js'))
    actual=page.evaluate('''rows=>rows.map(r=>{const x=WorknelyGuestCore.analyze(r.role==='resume'?r.text:'SQL',r.role==='job'?r.text:'SQL');const has=k=>(x[k]||[]).some(v=>v.toLowerCase()==='sql');return r.role==='resume'?(has('matched')?'positive':has('negated')?'negated':has('review')?'review':'absent'):(has('optional')?'optional':has('excluded')?'excluded':has('jobReview')?'review_or_negated':has('matched')?'positive':'absent')})''',rows)
    out[name]={'version':b.version,'total':len(actual),'passed':sum(a==r['expected'] and a==r['actual'] for a,r in zip(actual,rows)), 'actual':actual}
  except Exception as e:out[name]={'status':'NOT_RUN','reason':str(e)}
(p/'cross-engine-results.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));sys.exit(0 if all(v.get('passed')==65 for v in out.values()) else 1)
