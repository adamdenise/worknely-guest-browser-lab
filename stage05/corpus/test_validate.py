import unittest, copy, tempfile, pathlib, json
from validate import validate, manifest, labels, digest, norm
S=json.loads(pathlib.Path(__file__).with_name('schema-v2.json').read_text())
IDS=S['$defs']['gold']['properties']['final']['properties']['job']['properties']['mandatory']['items']['enum']
def fixture():
    slot={'id':'fixture-only','split':'evaluation','lang':'en'}
    row={**slot,'family_group':'fixture','domain':'fixture','resume':'Synthetic fixture alpha','job':'Synthetic fixture beta','provenance':{'source_id':'fixture','rights':'synthetic fixture','author_id':'a','synthetic':True,'pii_review':True},'authored_at':'2026-01-01T00:00:00Z'}
    l={'job':{'mandatory':IDS,'optional':[],'excluded':[],'uncertain':[]},'cv':{'asserted':IDS,'negated':[],'review':[],'absent':[]},'unknown':[],'critical':False,'noScore':None,'rationale':'Artificial schema test, not a gold annotation','scoring':{'filled':['Skills'],'achievement':30}}
    g={'id':slot['id'],'reviewer_a':'b','reviewer_b':'c','adjudicator':None,'labels_a':copy.deepcopy(l),'labels_b':copy.deepcopy(l),'final':copy.deepcopy(l),'signed_at':'2026-01-02T00:00:00Z'}
    people={k:{'independent':True,'conflict_free':True,'languages':['en'],'qualification':'fixture only','roles':[role]} for k,role in [('a','author'),('b','reviewer'),('c','reviewer')]}
    return [[slot],[row],[g],S,people,[],[]]
class Tests(unittest.TestCase):
    def test_valid(self): self.assertEqual(validate(*fixture())['coverage'],38)
    def test_score(self):
        a=fixture(); self.assertEqual(labels(a[2][0]['final'],a[1][0]),67)
    def reject(self,change):
        a=fixture();change(a)
        with self.assertRaises((ValueError,KeyError)):validate(*a)
    def test_incomplete(self): self.reject(lambda a:a[1].clear())
    def test_role_collision(self): self.reject(lambda a:a[2][0].update(reviewer_b='b'))
    def test_conflict(self): self.reject(lambda a:a[4]['b'].update(conflict_free=False))
    def test_pii(self): self.reject(lambda a:a[1][0]['provenance'].update(pii_review=False))
    def test_labels(self): self.reject(lambda a:a[2][0]['final']['cv']['negated'].append('Excel'))
    def test_no_score(self): self.reject(lambda a:a[2][0]['final'].update(noScore='MISSING_INPUT'))
    def test_disagreement(self): self.reject(lambda a:a[2][0]['labels_b'].update(critical=True))
    def test_duplicate(self): self.reject(lambda a:a[1][0].update(job=a[1][0]['resume']))
    def test_history(self): self.reject(lambda a:a[5].append({'text':a[1][0]['resume'],'sha256':digest(norm(a[1][0]['resume']).encode())}))
    def test_similarity(self): self.reject(lambda a:a[1][0].update(job='Synthetic fixture alphax'))
    def test_coverage(self):
        def change(a):
            for k in ('labels_a','labels_b','final'): a[2][0][k]['job']['mandatory']= ['Excel']
        self.reject(change)
    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d);(p/'x').write_text('a');m=manifest(p,['x']);(p/'x').write_text('b');self.assertNotEqual(m,manifest(p,['x']))
    def test_path(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):manifest(pathlib.Path(d),['../x'])
if __name__=='__main__':unittest.main(verbosity=2)
