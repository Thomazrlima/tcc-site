import fs from 'node:fs';import assert from 'node:assert/strict';import {installPositionRecovery,repairObservedPosition,repairObservedRoster,mergePositionProfiles} from './new/position-recovery-v157.mjs';import{contextualScore}from './new/fotmob-ranking-v150.mjs';
const actual=JSON.parse(fs.readFileSync('../halftime-finance-distribution-v156/runtime.json')).find(r=>r.k==='BRA2|cbf:548446').r[0];
const row=repairObservedPosition(actual);assert.equal(row.role,'Right-Back');assert.equal(row.roleEvidence,'observed');assert.equal(row.assists,0);assert.equal(row.shots,3);assert.equal(row.shotsOnTarget,1);assert.equal(row.yellows,0);assert.equal(row.reds,0);assert.equal(row.minutes,747);assert.equal(row.games,11);assert.equal(row.value,null);assert.equal(row.marketReference,null);assert.equal(row.id,actual.id);
for(const patch of [{role:'Centre-Back'},{minutes:746},{games:10},{goals:1},{clubIds:['other']},{dateOfBirth:'2002-04-17'},{sourceIds:['cbf:other']},{name:'other'},{season:2025},{current:false}]){
 const x={...actual,...patch};assert.equal(repairObservedPosition(x),x);
}
const orig=JSON.parse(fs.readFileSync('new/historical-rosters/2863.json'))['2863|2026|BRA2'],p=orig.players.find(x=>x.sourceId==='cbf:548446'),r=repairObservedRoster(p,orig);assert.equal(r.profilePosition.role,'Right-Back');assert.equal(r.profilePosition.macro,'D');assert.equal(r.assists,0);assert.equal(r.minutes,p.minutes);assert.equal(r.latestMarket,null);
const index={candidates:{}},o={version:'V129',candidates:{}};installPositionRecovery(index,o);const c=index.candidates['BRA2|cbf:548446|2863'];assert(c);assert.equal(Object.keys(index.candidates).length,1);
const teams=JSON.parse(fs.readFileSync('new/fotmob-role-lab-v105.json')).clubs,by={};let checks=0;const avg=a=>a.reduce((s,v)=>s+v,0)/a.length;
for(const t of teams){const f=contextualScore(c,'FB',t);if(!f)continue;assert(f.coverage>=.7&&f.score>=0&&f.score<=100);((by[t.league]??={})[t.id]??=[]).push(f.score);checks++}
const x=avg(Object.values(by).map(v=>avg(Object.values(v).map(avg))));assert(Math.abs(x-c.general)<1e-6);assert.equal(checks,242);
const pr={};mergePositionProfiles(pr,'BRA2');const p0=pr['BRA2|cbf:548446'][0];assert.equal(Object.keys(p0.metrics).length,36);assert.equal(p0.minutes,748);assert.equal(p0.games,11);mergePositionProfiles(pr,'BRA2');assert.equal(pr['BRA2|cbf:548446'].length,1);
console.log({candidate:c.general,contexts:checks,metrics:Object.keys(p0.metrics).length,negativeTests:10,exactRoster:true,price:null});
const {repairLedgerCounts,repairLedgerRoster}=await import('./new/position-recovery-v157.mjs');
const ledgers=JSON.parse(fs.readFileSync('../halftime-position-v157/ledger.json')),live=JSON.parse(fs.readFileSync('../halftime-position-v157/live-ledgers-155.json'));
let repaired=0,negative=0;
for(const r of live){const x=ledgers[r.league+'|'+r.id];assert(x);const row={...r,season:2026,current:true};const a=repairLedgerCounts(row);assert.equal(a.assists,x.counts.assists);assert.equal(a.minutes,row.minutes);assert.equal(a.games,row.games);assert.equal(a.goals,row.goals);assert.equal(a.id,row.id);assert.equal(a.yellows,x.counts.yellows);assert.equal(a.reds,x.counts.reds);repaired++;
const known={...row,assists:99,yellows:99,reds:99};assert.deepEqual(repairLedgerCounts(known),known);
for(const p of [{minutes:row.minutes-1},{games:row.games+1},{goals:row.goals+1},{clubIds:['other']},{sourceIds:['other']},{dateOfBirth:'1900-01-01'},{season:2025},{current:false}]){const n={...row,...p};assert.equal(repairLedgerCounts(n),n);negative++}}
assert.equal(repaired,26);console.log({ledgerCounts:26,negative,exactSources:true});
