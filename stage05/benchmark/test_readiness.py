import unittest,copy
from readiness import *
from test_validate import fixture
from test_closure import bundle
class Tests(unittest.TestCase):
    def test_diagnostics(self):
        x=bundle()['records'][0];a={x['input']['id']:{'family':None,'context':None}}
        d=diagnostics([x],a)
        self.assertTrue(d['designated_score_gate']);self.assertFalse(d['challenge_axis_gate']);self.assertIsNone(d['domain_balance_gate'])
        x['prediction']={'ok':False,'reason':'NO_RECOGNIZED_SKILLS'}
        self.assertFalse(diagnostics([x],a)['designated_score_gate'])
        self.assertIsNone(diagnostics([x],a)['context_metrics'][0]['metrics'])
    def test_custody(self):
        f=fixture();x=bundle()['records'][0]
        raw=encode([{k:x['input'][k] for k in ('id','resume','job')}]);pred=encode([{'id':x['input']['id'],'prediction':x['prediction']}]);gold=encode([{k:x[k] for k in ('input','gold')}]);policy=encode({'fixture_only':True})
        c=encode(dict(fixture_only=True,slots=f[0],people=f[4],history=f[5],decisions=f[6],assignments={x['input']['id']:{'family':None,'context':None}}))
        m=encode({'manifest':strict_json(manifest(raw,pred,gold,policy)),'custody':digest(c)})
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)
            def run(*args):subprocess.run(['openssl',*args],check=True,capture_output=True)
            run('genpkey','-algorithm','ED25519','-out',str(p/'private'))
            run('pkey','-in',str(p/'private'),'-pubout','-outform','DER','-out',str(p/'key'))
            (p/'data').write_bytes(b'WORKNELY-MANIFEST-V1\x00'+m)
            run('pkeyutl','-sign','-inkey',str(p/'private'),'-rawin','-in',str(p/'data'),'-out',str(p/'sig'))
            key=(p/'key').read_bytes();sig=(p/'sig').read_bytes()
            z=admit(raw,pred,gold,policy,c,m,sig,key,digest(key))
            self.assertEqual(z['admission']['coverage'],38);self.assertFalse(z['official_acceptance'])
            with self.assertRaises(ValueError):admit(raw,pred,gold,policy,c+b' ',m,sig,key,digest(key))
if __name__=='__main__':unittest.main(verbosity=2)
