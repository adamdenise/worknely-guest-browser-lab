import unittest, copy, tempfile, pathlib, random, json, subprocess, shutil, sys
from validate_v2 import *
from test_validate import fixture, S, IDS
HERE=pathlib.Path(__file__).parent
class Hardening(unittest.TestCase):
    def test_json(self):
        for s in ['{"a":1,"a":2}','{"a":NaN}']:
            with self.assertRaises(ValueError):parse(s)
    def test_utf16(self):
        check_schema('😀'*15000,{'type':'string','maxLength':30000})
        with self.assertRaises(ValueError):check_schema('😀'*15001,{'type':'string','maxLength':30000})
    def test_rounding(self):
        cases=[[m,n,s,e] for n in range(1,39) for m in range(n+1) for s in range(5) for e in [30,100]]
        js="let a=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify(a.map(([m,n,s,e])=>Math.round(Math.round(m/n*100)*.55+s*25*.30+e*.15))))"
        expected=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(cases).encode()))
        actual=[math.floor(math.floor(m/n*100+.5)*.55+s*25*.30+e*.15+.5) for m,n,s,e in cases]
        self.assertEqual(actual,expected)
        print('ROUNDING CASES',len(cases),flush=True)
    def test_adjudication(self):
        a=fixture();g=a[2][0];g['labels_b']['critical']=True;g['adjudicator']='d'
        a[4]['d']={**a[4]['b'],'roles':['adjudicator']}
        self.assertEqual(validate(*a)['records'],1)
    def test_capacity(self):
        a=fixture(); slots=read(HERE/'slots.json');rows=[];gold=[];rng=random.Random(27)
        people=a[4]
        for p in people.values():p['languages']=['en','ro','it','de','fr','es']
        for slot in slots:
            row=copy.deepcopy(a[1][0]);g=copy.deepcopy(a[2][0])
            row.update({k:slot[k] for k in ('id','split','lang')});row['family_group']=slot['id'];row['provenance']['source_id']=slot['id']
            row['resume']=''.join(rng.choices('abcdefghijklmnopqrstuvwxyz',k=48));row['job']=''.join(rng.choices('abcdefghijklmnopqrstuvwxyz',k=48));g['id']=slot['id'];rows.append(row);gold.append(g)
        result=validate(slots,rows,gold,S|{'$defs':read(HERE/'schema-v2.json')['$defs']},people,[],[])
        self.assertEqual(result['records'],780);print('CAPACITY',result,flush=True)
        rows[-1]['family_group']=rows[0]['family_group']
        with self.assertRaisesRegex(ValueError,'cross split'):validate(slots,rows,gold,read(HERE/'schema-v2.json'),people,[],[])
    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)
            for n in ['schema-v2.json','validate_v2.py','slots.json']:shutil.copyfile(HERE/n,p/n)
            names=['schema-v2.json','validate_v2.py','slots.json'];m=manifest(p,names)
            self.assertEqual(m,manifest(p,names))
            for n in names:
                b=(p/n).read_bytes();(p/n).write_bytes(b+b' ')
                self.assertNotEqual(m,manifest(p,names));(p/n).write_bytes(b)
if __name__=='__main__':unittest.main(verbosity=2)
