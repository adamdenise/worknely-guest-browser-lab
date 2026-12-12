from pathlib import Path
import sys,hashlib,base64,re
p=Path(sys.argv[1])
core=Path('stage03/semantic/core.js').read_bytes()
assert hashlib.sha256(core).hexdigest()=='0eb9a1210edd48bdd34c619917cf0d3c2ce5621558379949883c4633aac444ab'
(p/'core.js').write_bytes(core)
a=p/'app.js'
s=a.read_bytes().decode()
anchor='for(const [k,v] of items){'
patch="""if(result.ok){const explanations={en:'Evidence: 100 with qualifying action and metric, otherwise 30. Not an employer ATS score or hiring probability.',ro:'Dovezi: 100 cu acțiune și indicator eligibil, altfel 30. Nu este scorul angajatorului sau probabilitatea angajării.',it:'Risultati: 100 con azione e indicatore idonei, altrimenti 30. Non è il punteggio del datore né una probabilità di assunzione.',de:'Nachweise: 100 bei geeigneter Handlung und Kennzahl, sonst 30. Kein Arbeitgeber-ATS-Wert und keine Einstellungswahrscheinlichkeit.',fr:'Résultats : 100 avec action et indicateur admissibles, sinon 30. Ni score ATS employeur ni probabilité de recrutement.',es:'Logros: 100 con acción e indicador válidos, si no 30. No es una puntuación del empleador ni una probabilidad de contratación.'};items.push(['matched',${result.matched.length}/${result.matched.length+result.missing.length}]);for(const [i,w] of [[1,55],[2,30],[3,15]])items[i][1]+=` (× ${w}%)`;const note=document.createElement('p');note.textContent=explanations[lang];r.append(note);}"""
patch=patch.replace("['matched',${result.matched.length}/${result.matched.length+result.missing.length}]","['matched',`${result.matched.length}/${result.matched.length+result.missing.length}`]")
assert s.count(anchor)==1
a.write_bytes(s.replace(anchor,patch+anchor).encode())
h=p/'index.html';s=h.read_bytes().decode()
for f in ['core.js','app.js']:
 d=base64.b64encode(hashlib.sha256((p/f).read_bytes()).digest()).decode()
 s,n=re.subn(r'(src="/'+re.escape(f)+r'" integrity="sha256-)[^"]+',lambda m:m[1]+d,s);assert n==1
h.write_bytes(s.encode())
for f,d in {'app.js':'3d9a5e3b58fc0cb8f3c5737405defb136ffc4d193bfe3d3c0d1fb5e08e057c84','index.html':'d9e0a94ae1221b86d0a827f9a9fe54835596b49ffd5a1f5a0426b7e6411dbd2d'}.items():assert hashlib.sha256((p/f).read_bytes()).hexdigest()==d,f
print('Integrated exact modified files PASS')
