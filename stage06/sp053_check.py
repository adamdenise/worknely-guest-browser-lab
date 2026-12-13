import fitz,json,pathlib,sys,itertools
root=pathlib.Path(sys.argv[1])
norm=lambda s:' '.join(s.split())
for lang,template,fmt in itertools.product(('en','ro','it','de','fr','es'),('ats','classic','executive','modern','creative'),('a4','letter')):
 name=f'{lang}-{template}-{fmt}'
 d=json.loads((root/(name+'.json')).read_text())
 pre=norm(d['preview'])
 with fitz.open(root/(name+'.pdf')) as doc:
  actual=norm(' '.join(p.get_text() for p in doc))
  assert len(doc)>=2,name
 assert pre==actual,name
 assert all(pre.count(norm(v))==1 and actual.count(norm(v))==1 for v in d['content'].values()),name
 print(name,'PASS')
