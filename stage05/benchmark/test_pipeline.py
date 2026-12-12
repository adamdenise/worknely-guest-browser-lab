import unittest,copy
from pipeline import *
from test_closure import bundle
class Tests(unittest.TestCase):
    def test_pipeline(self):
        x=bundle()['records'][0];a=x['input'];a.update(resume='Excel',job='Excel')
        for k in ('labels_a','labels_b','final'):
            g=x['gold'][k];g['job']['mandatory']=['Excel'];g['cv']['asserted']=['Excel'];g['scoring']['filled']=[]
        raw=encode([{k:a[k] for k in ('id','resume','job')}])
        candidate=(ROOT/'stage03/semantic/core.js').read_bytes()
        pred=predict(raw,candidate);self.assertEqual(pred,predict(raw,candidate))
        self.assertEqual(strict_json(pred)[0]['prediction']['matched'],['Excel'])
        with self.assertRaises(PermissionError):predict(raw,candidate,mode='official')
        with self.assertRaises(ValueError):predict(raw,candidate+b' ')
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d);freeze(p/'pred',pred)
            with self.assertRaises(FileExistsError):freeze(p/'pred',pred)
            gold=encode([{'input':a,'gold':x['gold']}]);policy=encode({'fixture_only':True})
            m=manifest(raw,pred,gold,policy)
            def run(*args):subprocess.run(['openssl',*args],check=True,capture_output=True)
            run('genpkey','-algorithm','ED25519','-out',str(p/'private'))
            run('pkey','-in',str(p/'private'),'-pubout','-outform','DER','-out',str(p/'key'))
            (p/'data').write_bytes(b'WORKNELY-MANIFEST-V1\x00'+m)
            run('pkeyutl','-sign','-inkey',str(p/'private'),'-rawin','-in',str(p/'data'),'-out',str(p/'sig'))
            key=(p/'key').read_bytes();sig=(p/'sig').read_bytes()
            report=evaluate_frozen(raw,pred,gold,policy,m,sig,key,digest(key))
            self.assertTrue(report['component_gate']);self.assertFalse(report['official_acceptance']);self.assertFalse(report['consolidated_fixture_gate'])
            with self.assertRaises(ValueError):evaluate_frozen(raw,pred+b' ',gold,policy,m,sig,key,digest(key))
            with self.assertRaises(ValueError):verify_signature(m,sig,b'x'*44,digest(b'x'*44))
    def test_correlated(self):
        x=bundle()['records'][0];rows=[]
        for group in ('a','b'):
            for lang in ('en','ro'):
                y=copy.deepcopy(x);y['input'].update(family_group=group,lang=lang);rows.append(y)
        r=correlated(rows);self.assertEqual((r['lower'],r['upper'],r['strata']),(1,1,1))
        self.assertIsNone(correlated(rows[:2]))
if __name__=='__main__':unittest.main(verbosity=2)
