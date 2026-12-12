import unittest,json,hashlib,copy
from hardening import *
def fixture(i='fixture-a'):
    return dict(fixture_only=True,id=i,lang='en',split='evaluation',family_group=i,domain='fixture',gold=dict(job=dict(mandatory=['Excel','SQL'],optional=[],excluded=[],uncertain=[]),cv=dict(asserted=['Excel'],negated=['SQL'],review=[],absent=[]),unknown=[dict(role='job',concept='fixture unknown',context='fixture')],critical=False,noScore=None,rationale='fixture',scoring=dict(filled=['Skills'],achievement=30)),prediction=dict(ok=True,matched=['Excel'],missing=['SQL'],score=40))
class Tests(unittest.TestCase):
    def test_schema_taxonomy(self):
        for k,v in [('matched',['Fake']),('score',True),('extra',1)]:
            a=fixture();a['prediction'][k]=v
            with self.assertRaises(ValueError):evaluate([a])
        a=fixture();a['gold']['cv']['absent']=['SQL']
        with self.assertRaises(ValueError):evaluate([a])
    def test_admission(self):
        raw=json.dumps([fixture()]).encode();h=hashlib.sha256(raw).hexdigest()
        self.assertFalse(admit_fixture(raw,h)['official_acceptance'])
        with self.assertRaises(ValueError):admit_fixture(raw+b' ',h)
        with self.assertRaises(PermissionError):admit_fixture(raw,h,mode='official')
        with self.assertRaises(ValueError):strict_json('{"x":1,"x":2}')
    def test_distribution(self):
        a=fixture();r=evaluate([a]);self.assertFalse(r['distribution_gate'])
        b=fixture('fixture-b');b['family_group']=a['family_group'];b['split']='challenge'
        with self.assertRaises(ValueError):evaluate([a,b])
    def test_bootstrap(self):
        a=fixture();b=fixture('fixture-b')
        r=evaluate([a,b])['bootstrap']['evaluation']
        self.assertEqual((r['lower'],r['upper'],r['groups']),(1,1,2))
        self.assertIsNone(evaluate([a])['bootstrap']['evaluation'])
    def test_unknown(self):
        d=evaluate([fixture()])['diagnostics'][0]
        self.assertEqual(d['unknown_gold_count'],1);self.assertIsNone(d['unknown_detection'])
    def test_score(self):
        a=fixture();self.assertTrue(evaluate([a])['score_gate'])
        a['prediction']['score']=41;self.assertFalse(evaluate([a])['score_gate'])
    def test_semantic(self):
        a=fixture();a['prediction']['matched']=['SQL'];a['prediction']['missing']=['Excel']
        d=evaluate([a])['diagnostics'][0]['errors']
        self.assertEqual(d['negated'],['SQL']);self.assertEqual(d['missed'],['Excel'])
if __name__=='__main__':unittest.main(verbosity=2)
