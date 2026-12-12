require('./core.js');
const assert=require('node:assert/strict');
const c=globalThis.WorknelyGuestCore;
const families=[
['Excel','Spreadsheets',['spreadsheets','foi de calcul','fogli di calcolo','Tabellenkalkulation','tableur','hojas de cálculo'],Array(6).fill('Excel')],
['Git','GitHub',Array(6).fill('GitHub'),Array(6).fill('Git')],
['Salesforce','CRM',Array(6).fill('CRM'),Array(6).fill('Salesforce')],
['HubSpot','CRM',Array(6).fill('CRM'),Array(6).fill('HubSpot')],
['Figma','Design',['graphic design','design grafic','design grafico','Grafikdesign','design graphique','diseño gráfico'],Array(6).fill('Figma')],
['Canva','Design',['graphic design','design grafic','design grafico','Grafikdesign','design graphique','diseño gráfico'],Array(6).fill('Canva')],
['Nursing','Healthcare',['healthcare','îngrijirea pacienților','assistenza sanitaria','Gesundheitsversorgung','soins de santé','atención sanitaria'],['nursing','asistență medicală','assistenza infermieristica','Krankenpflege','soins infirmiers','enfermería']],
['Bilingual','Languages',['foreign languages','limbi străine','lingue straniere','Fremdsprachen','langues étrangères','idiomas extranjeros'],['bilingual','bilingv','bilingue','zweisprachig','bilingue','bilingüe']]
];
let passed=0,total=0;const failures=[];
function check(id,fn){total++;try{fn();passed++}catch(e){failures.push({id,error:e.message})}}
for(const [specific,broad,bs,ss] of families)for(let i=0;i<6;i++){
 const a=ss[i],b=bs[i],l=c.languages[i];
 check(specific+l+' mismatch',()=>{const x=c.analyze(b,a);assert.equal(x.ok,true);assert.equal(x.keywordScore,0);assert.equal(x.score,5);assert.ok(x.missing.includes(specific))});
 check(specific+l+' exact',()=>{const x=c.analyze(a,a);assert.ok(x.matched.includes(specific));assert.equal(x.keywordScore,100);assert.equal(x.score,60)});
 check(specific+l+' reverse',()=>{const x=c.analyze(a,b);assert.equal(x.keywordScore,0);assert.ok(x.missing.includes(broad))});
 check(specific+l+' negation',()=>{const x=c.analyze(['No ','Fără ','Senza ','Ohne ','Sans ','Sin '][i]+a,a);assert.ok(x.negated.includes(specific));assert.equal(x.keywordScore,0)});
 check(specific+l+' uncertainty',()=>{const x=c.analyze(['Learning ','Învăț ','Sto imparando ','Lerne ','J’apprends ','Estoy aprendiendo '][i]+a,a);assert.ok(x.review.includes(specific));assert.equal(x.keywordScore,0)});
}
for(const [a,b] of [['Salesforce','HubSpot'],['Figma','Canva']])for(const [x,y] of [[a,b],[b,a]])check(x+' vs '+y,()=>assert.equal(c.analyze(x,y).keywordScore,0));
console.log(JSON.stringify({version:c.version,total,passed,failures},null,2));if(failures.length)process.exitCode=1;
