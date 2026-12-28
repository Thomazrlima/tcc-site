import fs from 'node:fs';import assert from 'node:assert/strict';import {repairResidualCounts,repairResidualRoster,installResidual159,mergeResidual159Profiles}from './new/residual-recovery-v159.mjs';import{contextualScore}from './new/fotmob-ranking-v150.mjs';
const P='../halftime-ledger-residual-v159/',single=JSON.parse(fs.readFileSync(P+'results.json')).accepted,multi=JSON.parse(fs.readFileSync(P+'multi-results.json')).accepted,all={...single,...multi},before=JSON.parse(fs.readFileSync('../halftime-ledger-extended-v158/runtime-after.json')),after=new Map(JSON.parse(fs.readFileSync(P+'runtime-after.json')).map(r=>[r.league+'|'+r.id,r]));
let fields=0,test=0,neg=0,roster=0;
for(const row of before){const r={...row,season:2026,current:true},k=r.league+'|'+r.id,x=all[k],q=repairResidualCounts(r),actual=after.get(k);
 if(!x){assert.equal(q,r);continue;}for(const[f,v]of Object.entries(x.counts)){assert.equal(q[f],v);assert.equal(actual[f],v);fields++}assert.equal(actual.display.assists,x.counts.assists);assert.equal(q.minutes,r.minutes);assert.equal(q.goals,r.goals);assert.equal(q.games,r.games);assert.deepEqual(q.clubIds,r.clubIds);assert.equal(repairResidualCounts({...r,assists:99,yellows:99,reds:99,shots:100,shotsOnTarget:99}).assists,99);
 for(const p of [{minutes:r.minutes+1},{games:r.games+1},{goals:r.goals+1},{clubIds:['other']},{sourceIds:['other']},{dateOfBirth:'1900-01-01'},{season:2025},{current:false},{name:'other'}]){const n={...r,...p};assert.equal(repairResidualCounts(n),n);neg++;}
 for(const id of x.clubIds||[x.clubId]){const c=x.perClub?.[id]||x,rp={id:r.id,sourceId:x.sourceIds[0],games:c.games,minutes:c.siteMinutes,goals:c.goals,assists:null};const m={league:r.league,season:2026,clubId:id};assert.equal(repairResidualRoster(rp,m).assists,c.counts.assists);const wrong={...rp,games:rp.games+1};assert.equal(repairResidualRoster(wrong,m),wrong);roster++}
 if(x.perClub)assert.equal(Object.values(x.perClub).reduce((s,r)=>s+r.counts.assists,0),x.counts.assists);test++
}
assert.equal(test,48);assert.equal(fields,159);assert.equal(roster,72);assert.equal(neg,432);
const c={candidates:{}},o={version:'V129',candidates:{}};installResidual159(c,o);assert.equal(Object.keys(c.candidates).length,8);
const teams=JSON.parse(fs.readFileSync('new/fotmob-role-lab-v105.json')).clubs,avg=a=>a.reduce((s,x)=>s+x,0)/a.length;let ctx=0,metrics=0;
for(const z of Object.values(c.candidates)){const role=Object.keys(z.roles)[0],by={};for(const t of teams){const f=contextualScore(z,role,t);if(!f)continue;assert(f.coverage>=.7&&f.score>=0&&f.score<=100);((by[t.league]??={})[t.id]??=[]).push(f.score);ctx++}assert(Math.abs(avg(Object.values(by).map(v=>avg(Object.values(v).map(avg))))-z.general)<1e-6);}
const p={};mergeResidual159Profiles(p,'BRA1');mergeResidual159Profiles(p,'BRA2');metrics=Object.values(p).flat().reduce((s,z)=>s+Object.keys(z.metrics).length,0);assert.equal(ctx,1936);assert.equal(metrics,276);
console.log({test,fields,roster,neg,ctx,metrics});
