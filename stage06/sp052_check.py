import pathlib,json,sys,fitz
root=pathlib.Path(sys.argv[1]); norm=lambda s:' '.join(s.split())
def compare(expected,actual):return norm(expected)==norm(actual)
for lang in ('en','ro','it','de','fr','es'):
 d=json.loads((root/(lang+'.json')).read_text()); preview=d['preview']; expected=list(d['content'].values());
 with fitz.open(root/(lang+'.pdf')) as pdf: actual='\n'.join(p.get_text() for p in pdf)
 assert all(norm(preview).count(v)==1 and norm(actual).count(v)==1 for v in expected),lang
 assert [norm(preview).index(v) for v in expected]==sorted(norm(preview).index(v) for v in expected),lang
 assert compare(preview,actual),(lang,preview,actual)
 actual=norm(actual)
 for mutated in [actual.replace(expected[0],'',1),actual+' '+expected[0],actual.replace(expected[0],expected[1],1),actual.replace(expected[0],expected[0][:-1]+'X',1)]:assert not compare(preview,mutated)
 print(lang,'7/7 fields, full preview/PDF equality, 4/4 negative comparator controls PASS')
