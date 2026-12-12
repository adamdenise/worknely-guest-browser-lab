import unittest,copy,json,pathlib
from metrics import evaluate_fixture,counts,metrics
S=json.loads((pathlib.Path(__file__).parent.parent/'corpus/schema-v2.json').read_text())
U=set(S['$defs']['gold']['properties']['final']['properties']['job']['properties']['mandatory']['items']['enum'])
def item(i='fixture-1',lang='en',split='evaluation'):
    return {'fixture_only':True,'id':i,'lang':lang,'split':split,'gold':{'job':{'mandatory':['Excel','SQL']},'cv':{'asserted':['Excel'],'absent':['SQL']},'noScore':None,'critical':False},'prediction':{'ok':True,'matched':['Excel'],'missing':['SQL']}}
class Tests(unittest.TestCase):
    def test_confusion(self):
        c=metrics(counts({'Excel','SQL'},{'Excel','Python'},U))
        self.assertEqual((c['tp'],c['fp'],c['fn'],c['tn']),(1,1,1,35))
        self.assertEqual((c['precision'],c['recall'],c['f1']),(.5,.5,.5))
    def test_split_language(self):
        a=item();b=item('fixture-2','ro','challenge')
        b['prediction']={'ok':True,'matched':['SQL'],'missing':['Excel']};b['gold']['critical']=True
        r=evaluate_fixture([a,b],U);e=r['splits']['evaluation'];c=r['splits']['challenge']
        self.assertEqual(e['overall']['matched']['f1'],1)
        self.assertEqual(c['overall']['critical_false_credit'],1)
        self.assertEqual(c['languages']['ro']['eligible_absent_false_credit'],1)
        self.assertEqual(c['overall']['false_positive_cases'][0]['concepts'],['SQL'])
        self.assertFalse(r['proposed_fixture_gates']['critical'])
        self.assertIsNone(e['macro_language']['matched']['f1'])
    def test_abstention(self):
        a=item();a['prediction']={'ok':False,'reason':'NO_RECOGNIZED_SKILLS'}
        r=evaluate_fixture([a],U)['splits']['evaluation']['overall']
        self.assertEqual((r['abstention'],r['matched']['fn'],r['exact_pair_accuracy']),(1,1,0))
        a['gold']['job']['mandatory']=[];a['gold']['noScore']='NO_RECOGNIZED_SKILLS'
        r=evaluate_fixture([a],U)['splits']['evaluation']['overall']
        self.assertEqual(r['no_score_accuracy'],1);self.assertIsNone(r['matched']['precision'])
    def test_eligibility(self):
        a=item();a['prediction']['missing']=['Python']
        r=evaluate_fixture([a],U)['splits']['evaluation']['overall']
        self.assertEqual(r['eligibility']['f1'],.5);self.assertEqual(r['exact_pair_accuracy'],0)
    def test_lock(self):
        with self.assertRaises(PermissionError):evaluate_fixture([item()],U,mode='official')
        a=item();a['fixture_only']=False
        with self.assertRaises(PermissionError):evaluate_fixture([a],U)
    def test_invalid(self):
        a=item();a['prediction']['missing']=['Excel']
        with self.assertRaises(ValueError):evaluate_fixture([a],U)
        with self.assertRaises(ValueError):evaluate_fixture([item(),item()],U)
    def test_positive_gates(self):
        rows=[]
        for l in ('en','ro','it','de','fr','es'):
            rows.append(item('fixture-'+l,l))
        for s in ('evaluation','challenge'):
            a=item('fixture-no-'+s,split=s);a['gold']['job']['mandatory']=[];a['gold']['noScore']='NO_RECOGNIZED_SKILLS';a['prediction']={'ok':False,'reason':'NO_RECOGNIZED_SKILLS'};rows.append(a)
        a=item('fixture-critical',split='challenge');a['gold']['critical']=True;rows.append(a)
        r=evaluate_fixture(rows,U)
        self.assertTrue(all(r['proposed_fixture_gates'].values()));self.assertFalse(r['official_acceptance'])
if __name__=='__main__':unittest.main(verbosity=2)
