import unittest,copy
from closure import *
from test_validate import fixture
def bundle():
    a=fixture();p=dict(ok=True,matched=sorted(TAXONOMY),missing=[],score=67,keywordScore=100,structure=25,evidence=30,findings=[dict(label=k,found=k=='Skills',filled=k=='Skills') for k in sorted(SECTIONS)],review=[],negated=[],jobReview=[],optional=[],excluded=[])
    return dict(fixture_only=True,records=[dict(input=a[1][0],gold=a[2][0],prediction=p)])
class Tests(unittest.TestCase):
    def test_full_schema(self):
        b=bundle();self.assertFalse(inspect_fixture(b)['official_acceptance'])
        b['records'][0]['gold']['labels_b']['extra']=True
        with self.assertRaises(ValueError):inspect_fixture(b)
    def test_signature(self):
        raw=json.dumps(bundle()).encode()
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)
            def run(*args):subprocess.run(['openssl',*args],check=True,capture_output=True)
            run('genpkey','-algorithm','ED25519','-out',str(p/'private'))
            run('pkey','-in',str(p/'private'),'-pubout','-out',str(p/'public'))
            (p/'data').write_bytes(b'WORKNELY-FIXTURE-V1\x00'+raw)
            run('pkeyutl','-sign','-inkey',str(p/'private'),'-rawin','-in',str(p/'data'),'-out',str(p/'sig'))
            key=(p/'public').read_bytes();sig=(p/'sig').read_bytes();h=hashlib.sha256(key).hexdigest()
            self.assertFalse(signed_fixture(raw,sig,key,h)['official_acceptance'])
            with self.assertRaises(ValueError):signed_fixture(raw+b' ',sig,key,h)
            with self.assertRaises(ValueError):signed_fixture(raw,sig,key,'0'*64)
            with self.assertRaises(PermissionError):signed_fixture(raw,sig,key,h,mode='official')
    def test_support(self):
        r=inspect_fixture(bundle());self.assertEqual(r['concept_support']['evaluation']['en']['Excel'],{'positive':1,'negative':0});self.assertFalse(r['evaluation_concept_gate'])
    def test_language_bootstrap(self):
        b=bundle();x=copy.deepcopy(b['records'][0]);x['input'].update(id='fixture-two',family_group='two');x['gold']['id']='fixture-two';b['records'].append(x)
        r=inspect_fixture(b)['per_language_bootstrap']['evaluation'];self.assertEqual(r['en']['lower'],1);self.assertIsNone(r['ro'])
    def test_components(self):
        b=bundle();self.assertTrue(all(inspect_fixture(b)['component_details'][0]['components'].values()))
        b['records'][0]['prediction']['keywordScore']=99
        with self.assertRaises(ValueError):inspect_fixture(b)
    def test_observability(self):
        d=inspect_fixture(bundle())['component_details'][0];self.assertIsNone(d['unknown_detection']);self.assertIsNone(d['full_cv_extraction'])
if __name__=='__main__':unittest.main(verbosity=2)
