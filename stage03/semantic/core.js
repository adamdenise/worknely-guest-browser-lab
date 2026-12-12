/* Guest ATS v1.0.9-stage03.09.2: bounded multilingual lexical/context rules; not semantic AI. */
(()=>{
'use strict';
const dictionary = {
  'Excel': ['excel','microsoft excel','spreadsheets'],
  'Communication': ['communication','communicating','verbal communication','written communication'],
  'Customer Service': ['customer service','customer support','client support','customer inquiries'],
  'Data Analysis': ['data analysis','data analytics','analyzing data','analyse data'],
  'Teamwork': ['teamwork','team collaboration','collaborative work','working in a team'],
  'Problem Solving': ['problem solving','problem-solving','troubleshooting','resolve problems','solving problems'],
  'SQL': ['sql','structured query language'], 'Python': ['python'], 'JavaScript': ['javascript','js'], 'HTML': ['html'], 'CSS': ['css'],
  'Project Management': ['project management','managing projects'], 'Leadership': ['leadership','team lead','leading teams'],
  'SEO': ['seo','search engine optimization'], 'Marketing': ['marketing','digital marketing'], 'Sales': ['sales','selling'],
  'Microsoft Word': ['microsoft word','ms word'], 'Power BI': ['power bi','powerbi'], 'Tableau': ['tableau'], 'Git': ['git','github'],
  'CRM': ['crm','salesforce','hubspot'], 'Administrative Support': ['administrative support','administrative tasks','office administration'],
  'Time Management': ['time management','prioritization','prioritisation'], 'Attention to Detail': ['attention to detail','detail oriented','detail-oriented'],
  'Adaptability': ['adaptability','adaptable','flexibility'], 'Research': ['research','market research'], 'Writing': ['writing','copywriting','content writing'],
  'Design': ['graphic design','visual design','figma','canva'], 'Healthcare': ['healthcare','patient care','nursing'], 'Languages': ['multilingual','foreign languages','bilingual']
};
const languages = Object.freeze(["en","ro","it","de","fr","es"]);
const localized = {
  "Excel": [
    "Excel|Microsoft Excel|foi de calcul",
    "Excel|fogli di calcolo",
    "Excel|Tabellenkalkulation",
    "Excel|tableur|feuilles de calcul",
    "Excel|hojas de cálculo"
  ],
  "Communication": [
    "Comunicare|comunicare verbală|comunicare scrisă",
    "Comunicazione|comunicazione verbale|comunicazione scritta",
    "Kommunikation|schriftliche Kommunikation|mündliche Kommunikation",
    "Communication|communication écrite|communication orale",
    "Comunicación|comunicación oral|comunicación escrita"
  ],
  "Customer Service": [
    "Servicii clienți|relații cu clienții|asistență clienți",
    "Servizio clienti|assistenza clienti",
    "Kundenservice|Kundenbetreuung",
    "Service client|service clientèle|assistance clientèle",
    "Atención al cliente|servicio al cliente|soporte al cliente"
  ],
  "Data Analysis": [
    "Analiză de date|analiza datelor",
    "Analisi dei dati|analisi dati",
    "Datenanalyse|Datenauswertung",
    "Analyse de données|analyse des données",
    "Análisis de datos|analítica de datos"
  ],
  "Teamwork": [
    "Lucru în echipă|muncă în echipă|colaborare în echipă",
    "Lavoro di squadra|lavoro in team",
    "Teamarbeit|Zusammenarbeit im Team",
    "Travail en équipe|collaboration en équipe",
    "Trabajo en equipo|colaboración en equipo"
  ],
  "Problem Solving": [
    "Rezolvarea problemelor|soluționarea problemelor",
    "Risoluzione dei problemi|risoluzione problemi",
    "Problemlösung|Problemlösungsfähigkeit",
    "Résolution de problèmes|résolution des problèmes",
    "Resolución de problemas|solución de problemas"
  ],
  "SQL": [
    "SQL|limbaj SQL",
    "SQL|linguaggio SQL",
    "SQL|SQL-Abfragen",
    "SQL|requêtes SQL",
    "SQL|consultas SQL"
  ],
  "Python": [
    "Python",
    "Python",
    "Python",
    "Python",
    "Python"
  ],
  "JavaScript": [
    "JavaScript",
    "JavaScript",
    "JavaScript",
    "JavaScript",
    "JavaScript"
  ],
  "HTML": [
    "HTML",
    "HTML",
    "HTML",
    "HTML",
    "HTML"
  ],
  "CSS": [
    "CSS",
    "CSS",
    "CSS",
    "CSS",
    "CSS"
  ],
  "Project Management": [
    "Management de proiect|gestionarea proiectelor|managementul proiectelor",
    "Gestione progetti|gestione dei progetti",
    "Projektmanagement|Projektleitung",
    "Gestion de projet|gestion de projets",
    "Gestión de proyectos|dirección de proyectos"
  ],
  "Leadership": [
    "Leadership|conducerea echipei|coordonarea echipei",
    "Leadership|gestione del team|guida del team",
    "Führungskompetenz|Teamleitung|Personalführung",
    "Leadership|gestion d'équipe|management d'équipe",
    "Liderazgo|dirección de equipos"
  ],
  "SEO": [
    "SEO|optimizare pentru motoarele de căutare",
    "SEO|ottimizzazione per i motori di ricerca",
    "SEO|Suchmaschinenoptimierung",
    "SEO|référencement naturel",
    "SEO|optimización para motores de búsqueda"
  ],
  "Marketing": [
    "Marketing|marketing digital",
    "Marketing|marketing digitale",
    "Marketing|Online-Marketing",
    "Marketing|marketing numérique",
    "Marketing|marketing digital|mercadotecnia"
  ],
  "Sales": [
    "Vânzări|tehnici de vânzare",
    "Vendite|tecniche di vendita",
    "Vertrieb|Verkauf",
    "Vente|techniques de vente",
    "Ventas|técnicas de venta"
  ],
  "Microsoft Word": [
    "Microsoft Word|MS Word",
    "Microsoft Word|MS Word",
    "Microsoft Word|MS Word",
    "Microsoft Word|MS Word",
    "Microsoft Word|MS Word"
  ],
  "Power BI": [
    "Power BI",
    "Power BI",
    "Power BI",
    "Power BI",
    "Power BI"
  ],
  "Tableau": [
    "Tableau",
    "Tableau",
    "Tableau",
    "Tableau Software",
    "Tableau"
  ],
  "Git": [
    "Git|GitHub",
    "Git|GitHub",
    "Git|GitHub",
    "Git|GitHub",
    "Git|GitHub"
  ],
  "CRM": [
    "CRM|gestionarea relațiilor cu clienții",
    "CRM|gestione delle relazioni con i clienti",
    "CRM|Kundenbeziehungsmanagement",
    "CRM|gestion de la relation client",
    "CRM|gestión de relaciones con clientes"
  ],
  "Administrative Support": [
    "Suport administrativ|asistență administrativă|sarcini administrative",
    "Supporto amministrativo|assistenza amministrativa",
    "Administrative Unterstützung|Büroverwaltung",
    "Assistance administrative|support administratif",
    "Apoyo administrativo|asistencia administrativa"
  ],
  "Time Management": [
    "Gestionarea timpului|managementul timpului|prioritizare",
    "Gestione del tempo|gestione delle priorità",
    "Zeitmanagement|Priorisierung",
    "Gestion du temps|gestion des priorités",
    "Gestión del tiempo|priorización"
  ],
  "Attention to Detail": [
    "Atenție la detalii",
    "Attenzione ai dettagli",
    "Detailgenauigkeit|Liebe zum Detail",
    "Souci du détail|attention aux détails",
    "Atención al detalle|atención a los detalles"
  ],
  "Adaptability": [
    "Adaptabilitate|flexibilitate",
    "Adattabilità|flessibilità",
    "Anpassungsfähigkeit|Flexibilität",
    "Adaptabilité|flexibilité",
    "Adaptabilidad|flexibilidad"
  ],
  "Research": [
    "Cercetare|cercetare de piață",
    "Ricerca|ricerca di mercato",
    "Forschung|Marktforschung",
    "Recherche|étude de marché",
    "Investigación|investigación de mercado"
  ],
  "Writing": [
    "Redactare|redactare de conținut|copywriting",
    "Scrittura|redazione di contenuti|copywriting",
    "Texten|Texterstellung|Copywriting",
    "Rédaction|rédaction de contenu|copywriting",
    "Redacción|redacción de contenidos|copywriting"
  ],
  "Design": [
    "Design grafic|design vizual|Figma|Canva",
    "Design grafico|grafica|Figma|Canva",
    "Grafikdesign|visuelles Design|Figma|Canva",
    "Design graphique|conception graphique|Figma|Canva",
    "Diseño gráfico|diseño visual|Figma|Canva"
  ],
  "Healthcare": [
    "Îngrijirea pacienților|asistență medicală|îngrijiri medicale",
    "Assistenza sanitaria|assistenza ai pazienti|assistenza infermieristica",
    "Gesundheitsversorgung|Patientenpflege|Krankenpflege",
    "Soins de santé|soins aux patients|soins infirmiers",
    "Atención sanitaria|atención al paciente|enfermería"
  ],
  "Languages": [
    "Limbi străine|multilingv|bilingv",
    "Lingue straniere|multilingue|bilingue",
    "Fremdsprachen|mehrsprachig|zweisprachig",
    "Langues étrangères|multilingue|bilingue",
    "Idiomas extranjeros|multilingüe|bilingüe"
  ]
};

// Separate specific concepts; no inferred proficiency or directional credit.
const semanticGroups={"Excel":[["Spreadsheets",["spreadsheets"],["foi de calcul","fogli di calcolo","Tabellenkalkulation","tableur|feuilles de calcul","hojas de cálculo"]]],"Git":[["GitHub",["github"],["GitHub","GitHub","GitHub","GitHub","GitHub"]]],"CRM":[["Salesforce",["salesforce"],["Salesforce","Salesforce","Salesforce","Salesforce","Salesforce"]],["HubSpot",["hubspot"],["HubSpot","HubSpot","HubSpot","HubSpot","HubSpot"]]],"Design":[["Figma",["figma"],["Figma","Figma","Figma","Figma","Figma"]],["Canva",["canva"],["Canva","Canva","Canva","Canva","Canva"]]],"Healthcare":[["Nursing",["nursing"],["asistență medicală","assistenza infermieristica","Krankenpflege","soins infirmiers","enfermería"]]],"Languages":[["Bilingual",["bilingual"],["bilingv","bilingue","zweisprachig","bilingue","bilingüe"]]]};
for(const [parent,children] of Object.entries(semanticGroups)){for(const [id,terms,labels] of children){dictionary[parent]=dictionary[parent].filter(t=>!terms.includes(t.toLowerCase()));localized[parent]=localized[parent].map((v,i)=>v.split('|').filter(t=>!labels[i].split('|').some(a=>a.toLowerCase()===t.toLowerCase())).join('|'));dictionary[id]=terms;localized[id]=labels;}}
const headings={
 'Professional summary':['professional summary|summary|profile|about me|objective','rezumat profesional|rezumat|profil profesional|profil|obiectiv','profilo professionale|profilo|riepilogo|obiettivo','kurzprofil|profil|berufliches profil|zusammenfassung','profil professionnel|profil|résumé|objectif','perfil profesional|perfil|resumen profesional|resumen|objetivo'],
 'Experience':['experience|work experience|professional experience|employment|work history','experiență profesională|experiență|istoric profesional','esperienza professionale|esperienza|esperienze lavorative','berufserfahrung|erfahrung|beruflicher werdegang','expérience professionnelle|expérience|parcours professionnel','experiencia profesional|experiencia|experiencia laboral'],
 'Education':['education|academic background|qualifications','educație|studii|formare profesională','formazione|istruzione|studi','ausbildung|bildung|studium','formation|éducation|études','formación|educación|estudios'],
 'Skills':['skills|key skills|technical skills|core competencies|competencies','competențe|abilități|competențe tehnice','competenze|abilità|competenze tecniche','fähigkeiten|kenntnisse|kompetenzen','compétences|aptitudes|compétences techniques','competencias|habilidades|competencias técnicas']
};
const fields=['fullName','professionalTitle','contact','summary','experience','education','skills'];
const limits=Object.freeze({fullName:160,professionalTitle:200,contact:500,summary:3000,experience:12000,education:4000,skills:3000,text:30000});
function checked(v,max){if(typeof v!=='string')throw new Error('INVALID_INPUT');if(v.length>max)throw new Error('TOO_LONG');return v.replace(/\r\n?|[\u0085\u2028\u2029]/g,'\n').trim();}
function normalize(s){return s.toLowerCase().normalize('NFKD').replace(/\p{M}/gu,'').replace(/ß/g,'ss').replace(/œ/g,'oe').replace(/[‐‑–—]/g,'-').replace(/[’‘]/g,"'").replace(/[^\S\n]+/g,' ');}
const escape=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
function wordRegex(terms){return new RegExp('(?:^|[^\\p{L}\\p{N}])(?:'+[...new Set(terms.map(normalize))].sort((a,b)=>b.length-a.length).map(x=>escape(x).replace(/ /g,'[ -]+')).join('|')+')(?=$|[^\\p{L}\\p{N}])','u');}
function phraseRegex(terms){return new RegExp('(?<![\\p{L}\\p{N}])(?:'+[...new Set(terms.map(normalize))].sort((a,b)=>b.length-a.length).map(x=>escape(x).replace(/ /g,'[ -]+')).join('|')+')(?![\\p{L}\\p{N}])','gu');}
const matchers=Object.entries(dictionary).map(([id,terms])=>[id,phraseRegex([...terms,...localized[id].flatMap(x=>x.split('|'))])]);
function mentionIds(clause){const hits=matchers.flatMap(([id,re])=>[...clause.matchAll(re)].map(m=>({id,start:m.index,end:m.index+m[0].length})));hits.sort((a,b)=>a.start-b.start||b.end-a.end);const accepted=new Set();let maxEnd=-1,maxStart=-1;for(const h of hits){if(h.end<maxEnd||(h.end===maxEnd&&h.start>maxStart))continue;accepted.add(h.id);if(h.end>maxEnd){maxEnd=h.end;maxStart=h.start;}}return [...accepted];}
// A clause is deliberately coarse: uncertain or contradictory mentions receive no credit.
// This does not resolve grammar, scope, irony, quotations or actual proficiency.
const contrast=/(?:\b(?:but|however|whereas|insa|dar|totusi|ma|pero|tuttavia|aber|jedoch|sondern|mais|pourtant|sin embargo|sino)\b)/gu;
const notOnly=/\b(?:not only|nu doar|nu numai|non solo|nicht nur|pas seulement|no solo|no solamente)\b/g;
const neg=wordRegex(['no','not','never','without','lack','lacking','none','cannot','can\'t','couldn\'t','unable','don\'t','doesn\'t','didn\'t','haven\'t','hasn\'t','nu','n-am','n-are','fara','nici','lipsa','nicio','niciun','nu am','non','senza','nessun','nessuna','privo di','priva di','kein','keine','keinen','keiner','keinerlei','nicht','ohne','nie','mangel','pas','sans','aucun','aucune','jamais','sin','ningun','ninguna','nunca','carezco']);
const uncertain=wordRegex(['learning','currently learning','want to learn','beginner','basic knowledge','interested in','no verified experience','job requires','vacancy requires','not yet','in curs de invatare','incepator','incepatoare','cunostinte de baza','vreau sa invat','invat','in apprendimento','principiante','conoscenze di base','sto imparando','lerne','anfanger','grundkenntnisse','mochte lernen','en cours d apprentissage','en cours d\'apprentissage','debutant','notions de base','je souhaite apprendre',"j'apprends",'aprendiendo','principiante','conocimientos basicos','quiero aprender']);
const optional=wordRegex(['optional','nice to have','preferred','a plus','desirable','opțional','preferabil','avantaj','facoltativo','preferibile','gradito','wunschenswert','von vorteil','optional','facultatif','souhaitable','un atout','opcional','deseable','se valorara']);
const notRequired=wordRegex(['not required','not necessary','no requirement','no experience required','not mandatory','nu este necesar','nu sunt necesare','nu se cere','non richiesto','non richiesta','non necessario','nicht erforderlich','nicht notwendig','pas requis','pas nécessaire','non requis','no se requiere','no es necesario','no requerido']);
function clauses(s){return normalize(s).replace(/(?:https?:\/\/|www\.)[^\s]+|[\w.+-]+@[\w.-]+\.[a-z]{2,}/gu,' ').split(/\n|[;!?]|(?<!\d)\.|\.(?!\d)/u).flatMap(x=>x.replace(notOnly,' ').split(contrast)).map(x=>x.trim()).filter(Boolean);}
const listHeads={
 job:{positive:['required','required skills','requirements','mandatory skills','cerinte','competente obligatorii','requisiti','competenze richieste','anforderungen','erforderliche kenntnisse','exigences','competences requises','requisitos','competencias requeridas'],optional:['optional','optional skills','nice to have','preferred skills','optional requirements','optionale','competente optionale','avantaje','facoltativo','competenze facoltative','wunschenswert','optionale kenntnisse','facultatif','competences souhaitees','opcional','competencias opcionales','deseable'],excluded:['not required','skills not required','no experience required','nu sunt necesare','competente neobligatorii','non richiesto','competenze non richieste','nicht erforderlich','nicht erforderliche kenntnisse','non requis','competences non requises','no requerido','competencias no requeridas']},
 resume:{positive:['skills','competențe','competenze','kenntnisse','competences','competencias'],negated:['no experience with','no skills in','skills not possessed','fara experienta in','competente pe care nu le detin','nessuna esperienza con','keine erfahrung mit','aucune experience en','sin experiencia en'],review:['skills to learn','learning','currently learning','competente in curs de invatare','in curs de invatare','competenze da imparare','in apprendimento','noch zu lernen','lerne','competences a apprendre','en cours d apprentissage',"en cours d'apprentissage",'competencias por aprender','aprendiendo']}
};
function scopedClauses(text,role){const map=new Map(Object.entries(listHeads[role]).flatMap(([k,rs])=>rs.map(x=>[normalize(x),k])));const result=[];let scope='positive';for(const raw of text.split('\n')){let line=normalize(raw).trim();if(!line)continue;const i=line.indexOf(':');const key=(i<0?line:line.slice(0,i)).trim();if(map.has(key)){scope=map.get(key);line=i<0?'':line.slice(i+1).trim();}else if(headMap.has(key)){scope='positive';}if(line){for(const clause of clauses(line))result.push({clause,scope});}}return result;}
const assertionAfterComma=/(?<=,)\s*(?=(?:i am |i |je )?(?:proficient in|skilled in|experienced in|stapanesc|padroneggio|beherrsche|maitrise|domino)\b)/gu;
const metaCue=wordRegex(['term','terminology','termenul','termine','begriff','terme','termino','termen','glossary','glosar','glossario','glossar','glossaire','glosario']);
const explicitSuffix=wordRegex(['expert','proficient','avansat','avansata','esperto','esperta','fortgeschritten','experte','expertin','avance','avancee','avanzado','avanzada']);
function splitExplicitAssertion(clause){const i=clause.lastIndexOf(',');if(i<0)return [clause];const left=clause.slice(0,i).trim(),right=clause.slice(i+1).trim();if(!(neg.test(left)||uncertain.test(left))||neg.test(right)||uncertain.test(right)||vacancyCue.test(right)||metaCue.test(right))return [clause];const ids=mentionIds(right);if(ids.length!==1||!explicitSuffix.test(right))return [clause];const suffix=/ (?:expert|proficient|avansat|avansata|esperto|esperta|fortgeschritten|experte|expertin|avance|avancee|avanzado|avanzada)$/u;const skill=right.replace(suffix,'');if(skill===right||!matchers.some(([id,re])=>id===ids[0]&&[...skill.matchAll(re)].some(m=>m[0]===skill)))return [clause];return [left,right];}
function calibratedClauses(text,role){return scopedClauses(text,role).flatMap(({clause,scope})=>role==='resume'&&scope==='positive'?clause.split(assertionAfterComma).flatMap(splitExplicitAssertion).map(x=>({clause:x.trim(),scope})): [{clause,scope}]);}
// Paired punctuation, including German low-high quotation marks. In a
// metalinguistic clause, quoted skill terms are not confirmed competence.
const quotePairs=[/(?<![\p{L}\p{N}])'([^'\n]+)'(?![\p{L}\p{N}])/gu,/“([^”\n]+)”/gu,/„([^“”\n]+)[“”]/gu,/«([^»\n]+)»/gu,/"([^"\n]+)"/gu];
function metaQuotedIds(clause){if(!metaCue.test(clause))return new Set();return new Set(quotePairs.flatMap(re=>[...clause.matchAll(re)].flatMap(m=>mentionIds(m[1]))));}
// Deliberately narrow ambiguity cues; review rather than infer lack of skill.
// A positive and ambiguous mention in the same CV remains REVIEW.
const ambiguityCues={
 'Tableau':wordRegex(['painting','painted','paintings','flowers','still life','wall art','tableau de fleurs','tableau noir','tableau blanc','tableau de bord de voiture','peinture','peint','fleurs','salon','cadre','dipinto','quadro','gemalde','blumen','cuadro','flores']),
 'Research':wordRegex(['appartamento','affitto','abitazione','wohnung','mietwohnung','logement','appartement','vivienda','alquiler','apartamento','rental apartment','house hunting','chirie','locuinta','apartment search','ricerca casa','ricerca di casa','recherche de maison','busqueda de vivienda','cautare locuinta']),
 'Adaptability':wordRegex(['working hours','work schedule','schedule flexibility','flexible hours','arbeitszeiten','arbeitszeit','horario','horaria','horarios','orario','orari','horaires','horaire','program de lucru','programul de lucru','program flexibil','shift flexibility','flexibility of shifts','flessibilita dei turni','flexibilite des horaires','flexibilidad de turnos','flexibilitate a turelor','schichtflexibilitat'])
};
const vacancyCue=wordRegex(['required for the vacancy','required for the job','required for this role','required for the position','job posting requires','the employer requires','cerut pentru post','necesar pentru postul vacant','necesar pentru acest post','cerut pentru postul vacant','richiesto per la posizione','necessario per il posto','richiesto per il posto','fur die stelle erforderlich','fur die stelle benotigt','fur diese stelle erforderlich','requis pour le poste','necessaire pour ce poste','exige pour le poste','requerido para el puesto','necesario para el puesto','exigido para el puesto']);
const teamAdaptation=/^(?:adaptability in teams|adaptabilitate in echipa|adattabilita in team|anpassungsfahigkeit im team|adaptabilite en equipe|adaptabilidad en equipo) (?:and|si|e|und|et|y) (?:flexible working hours|program flexibil|orario flessibile|flexible arbeitszeiten|horaires flexibles|horario flexible)$/u;
function ambiguous(id,clause){if(id==='Adaptability'&&teamAdaptation.test(clause))return false;return ambiguityCues[id]?.test(clause)===true;}
function classify(text,role){const found=new Map();for(const {clause,scope} of calibratedClauses(text,role)){const quoted=role==='resume'?metaQuotedIds(clause):new Set();const n=neg.test(clause),u=uncertain.test(clause),o=role==='job'&&(scope==='optional'||optional.test(clause)),e=role==='job'&&(scope==='excluded'||notRequired.test(clause));for(const id of mentionIds(clause)){const state=e?'excluded':n||scope==='negated'?'negated':u||scope==='review'||quoted.has(id)||(role==='resume'&&(vacancyCue.test(clause)||ambiguous(id,clause)))?'review':o?'optional':'positive';if(!found.has(id))found.set(id,new Set());found.get(id).add(state);}}const result={positive:[],negated:[],review:[],optional:[],excluded:[]};for(const [id] of matchers){const states=found.get(id);if(!states)continue;const state=states.size===1?[...states][0]:'review';result[state].push(id);}return result;}
const headMap=new Map(Object.entries(headings).flatMap(([k,rs])=>rs.flatMap(s=>s.split('|').map(v=>[normalize(v),k]))));
const placeholder=/^(?:n\/?a|none|nil|null|tbd|todo|not applicable|not provided|no experience|no education|fara experienta|fara studii|nessuna esperienza|keine erfahrung|aucune experience|sin experiencia|fara|nimic|necompletat|nu se aplica|nessuno|non applicabile|keine|nicht zutreffend|aucun|sans objet|ninguno|no aplica|por completar|\[.*\]|\{.*\}|x+)$/u;
const otherHead=wordRegex(['contact','contact details','references','certifications','interests','hobbies','projects','languages','date de contact','referinte','certificari','contatti','referenze','certificazioni','kontakt','referenzen','zertifikate','coordonnees','references','certifications','contacto','referencias','certificaciones']);
function meaningful(s){const x=normalize(s).replace(/^[\s•*\-–—]+/u,'').replace(/[.!]+$/u,'').trim();return /[\p{L}\p{N}]/u.test(x)&&!placeholder.test(x);}
function sections(text){const seen=new Set(),filled=new Set();let current=null;for(const raw of text.split('\n')){const line=normalize(raw).trim();const i=line.indexOf(':');const key=(i<0?line:line.slice(0,i)).trim();if(headMap.has(key)){current=headMap.get(key);seen.add(current);if(i>=0&&meaningful(line.slice(i+1)))filled.add(current);continue;}if((i<0||!line.slice(i+1).trim())&&key.length<60&&otherHead.test(key)&&!/[,.]/.test(key)){// reset only exact-ish short standalone heading, not a content paragraph
 if(['contact','contact details','references','certifications','interests','hobbies','projects','languages','date de contact','referinte','certificari','contatti','referenze','certificazioni','kontakt','referenzen','zertifikate','coordonnees','contacto','referencias','certificaciones'].includes(key)){current=null;continue;}}
 if(current&&meaningful(line))filled.add(current);
 }return Object.keys(headings).map(label=>({label,found:seen.has(label),filled:filled.has(label)}));}
const action=wordRegex(['increased','reduced','improved','delivered','managed','completed','grew','saved','am crescut','am redus','am imbunatatit','am finalizat','am gestionat','crescut','redus','gestionat','aumentato','ridotto','migliorato','gestito','completato','gesteigert','reduziert','verbessert','abgeschlossen','geleitet','augmente','reduit','ameliore','gere','realise','aumente','reduje','mejore','gestione','complete','aumentado','reducido','gestionado']);
const metric=/(?<![\p{L}\p{N}.,-])([0-9]+(?:[.,][0-9]+)?)\s*(?:%|\s+(?:clients?|projects?|customers?|reports?|cases?|hours?|clienti|proiecte|rapoarte|cazuri|ore|progetti|rapporti|casi|kunden|projekte|berichte|falle|stunden|projets|rapports|heures|proyectos|informes|casos|horas)\b)/gu;
function achievement(text){return clauses(text).some(x=>!neg.test(x)&&!uncertain.test(x)&&action.test(x)&&[...x.matchAll(metric)].some(m=>Number(m[1].replace(',','.'))>0))?100:30;}
function locale(v){return languages.includes(v)?v:'en';}
function skillLabel(id,lang='en'){return Object.hasOwn(localized,id)&&locale(lang)!=='en'?localized[id][languages.indexOf(locale(lang))-1].split('|')[0]:id;}
function build(data,lang='en'){if(!data||typeof data!=='object')throw new Error('INVALID_INPUT');const f=Object.fromEntries(fields.map(k=>[k,checked(data[k],limits[k])]));if(!f.fullName)throw new Error('NAME_REQUIRED');const hs=Object.values(headings).map(x=>x[languages.indexOf(locale(lang))].split('|')[0].toUpperCase());return [f.fullName.toUpperCase(),f.professionalTitle,f.contact,'',hs[0],f.summary,'',hs[1],f.experience,'',hs[2],f.education,'',hs[3],f.skills].join('\n').replace(/\n{3,}/g,'\n\n');}
function analyze(resume,job){resume=checked(resume,limits.text);job=checked(job,limits.text);if(!resume||!job)return {ok:false,reason:'MISSING_INPUT'};const r=classify(resume,'resume'),j=classify(job,'job');const context={review:r.review,negated:r.negated,jobReview:[...j.review,...j.negated],optional:j.optional,excluded:j.excluded};if(!j.positive.length)return {ok:false,reason:'NO_RECOGNIZED_SKILLS',...context};const matched=j.positive.filter(x=>r.positive.includes(x)),missing=j.positive.filter(x=>!r.positive.includes(x)),keywordScore=Math.round(matched.length/j.positive.length*100);const findings=sections(resume),structure=Math.round(findings.filter(x=>x.filled).length/findings.length*100),evidence=achievement(resume);return {ok:true,score:Math.round(keywordScore*.55+structure*.30+evidence*.15),keywordScore,structure,evidence,matched,missing,findings,...context};}
globalThis.WorknelyGuestCore=Object.freeze({version:'1.0.9-stage03.09.2',build,analyze,skillLabel,limits,fields:Object.freeze(fields),languages});
})();
