const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
vm.runInThisContext(fs.readFileSync(process.argv[2],'utf8'));
const {createCoordinator}=WorknelyPDFCoordinator;
const content={fullName:'Synthetic',professionalTitle:'',contact:'',summary:'',experience:'',education:'',skills:''},settings={templateId:'ats',documentLanguage:'en',paperFormat:'a4'};
const bytes=new Uint8Array(100);bytes.set(Buffer.from('%PDF-'));const inspect=()=>({ok:true,pages:1});
(async()=>{for(const phase of ['render','inspect','throw']){let now=0,slow=true;const c=createCoordinator({clock:()=>now,timeout:10,render:()=>{if(slow&&phase==='render')now=11;if(slow&&phase==='throw'){now=11;throw Error('test')}return bytes},inspect:()=>{if(slow&&phase==='inspect')now=10;return inspect()}});assert.equal((await c.prepare(content,settings)).reason,'TIMEOUT');assert.equal(c.take({explicit:true}).ok,false);slow=false;assert.equal((await c.prepare(content,settings)).ok,true);assert.equal(c.take({explicit:true}).ok,true);console.log(phase,'PASS')}})().catch(e=>{console.error(e);process.exitCode=1});
