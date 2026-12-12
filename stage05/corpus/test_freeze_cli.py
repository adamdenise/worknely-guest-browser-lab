import copy, json, pathlib, random, shutil, subprocess, sys, tempfile
from test_validate import fixture
from validate_v2 import read, digest
HERE=pathlib.Path(__file__).parent
def main():
    with tempfile.TemporaryDirectory(prefix='synthetic-freeze-') as d:
        p=pathlib.Path(d)
        for n in ('slots.json','schema-v2.json','validate_v2.py'): shutil.copyfile(HERE/n,p/n)
        shutil.copyfile(HERE.parent.parent/'stage03/semantic/core.js',p/'candidate.js')
        slots=read(p/'slots.json'); a=fixture(); rng=random.Random(93); rows=[]; gold=[]
        for person in a[4].values():person['languages']=['en','ro','it','de','fr','es']
        for slot in slots:
            row=copy.deepcopy(a[1][0]); g=copy.deepcopy(a[2][0])
            row.update({k:slot[k] for k in ('id','split','lang')});row['family_group']=slot['id'];row['provenance']['source_id']=slot['id']
            row['resume']=''.join(rng.choices('abcdefghijklmnopqrstuvwxyz',k=48));row['job']=''.join(rng.choices('abcdefghijklmnopqrstuvwxyz',k=48));g['id']=slot['id'];rows.append(row);gold.append(g)
        for n,data in [('inputs.jsonl',rows),('gold.jsonl',gold)]: (p/n).write_text(''.join(json.dumps(v)+'\n' for v in data))
        for n,data in [('people.json',a[4]),('history.json',[]),('similarity.json',[]),('acceptance.json',{'fixture_only':True}),('custody.json',{'historical_inventory_complete':True,'policy_approved':True,'private_gold':True,'fixture_only':True})]: (p/n).write_text(json.dumps(data))
        (p/'metrics.py').write_text('# fixture placeholder only\n')
        def run(name,args,ok,reason=None):
            q=subprocess.run([sys.executable,str(HERE/'validate_v2.py'),str(p),*args],capture_output=True,text=True)
            assert (q.returncode==0)==ok,(name,q.stdout,q.stderr)
            if reason:assert reason in q.stderr,(name,q.stderr)
            print(name,'PASS',q.stdout.strip(),flush=True)
        run('FREEZE',[],True)
        m=(p/'SHA256SUMS').read_bytes();assert len(m.splitlines())==12
        run('READMIT',['--verify'],True)
        for n in ('schema-v2.json','slots.json','validate_v2.py','candidate.js','acceptance.json'):
            b=(p/n).read_bytes();(p/n).write_bytes(b+b' ')
            run('TAMPER '+n,['--verify'],False,'manifest mismatch' if n=='acceptance.json' else 'candidate pin' if n=='candidate.js' else 'infrastructure pin mismatch')
            (p/n).write_bytes(b)
        assert (p/'SHA256SUMS').read_bytes()==m
        run('RESTORED',['--verify'],True)
if __name__=='__main__':main()
