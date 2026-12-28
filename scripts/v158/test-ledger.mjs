import fs from 'node:fs';import assert from 'node:assert/strict';import{repairExtendedLedger,repairExtendedRoster}from './new/ledger-recovery-v158.mjs';
const d=JSON.parse(fs.readFileSync('../halftime-ledger-extended-v158/results.json')).accepted,a=JSON.parse(fs.readFileSync('../halftime-ledger-extended-v158/runtime.json')),b=JSON.parse(fs.readFileSync('../halftime-ledger-extended-v158/runtime-after.json')),post=new Map(b.map(r=>[r.league+'|'+r.id,r]));let tested=0,negative=0,fields=0,unchanged=0,roster=0;
for(const r of a){const k=r.league+'|'+r.id,x=d[k],q={...r,season:2026,current:true},z=repairExtendedLedger(q),actual=post.get(k);assert(actual);
 if(!x){assert.equal(z,q);unchanged++;continue;}
 for(const[f,v]of Object.entries(x.counts)){assert.equal(z[f],v);assert.equal(actual[f],v);fields++;}
 for(const f of ['id','league','name','role','club','minutes','games','goals'])assert.deepEqual(z[f],q[f]);assert.equal(actual.display.assists,x.counts.assists);
 const known={...q,assists:99,yellows:99,reds:99,shots:100,shotsOnTarget:99};assert.deepEqual(repairExtendedLedger(known),known);
 for(const p of [{minutes:r.minutes+1},{games:r.games+1},{goals:r.goals+1},{clubIds:['other']},{sourceIds:['other']},{dateOfBirth:'1900-01-01'},{season:2025},{current:false},{name:'other'}]){const n={...q,...p};assert.equal(repairExtendedLedger(n),n);negative++;}
 // Simulated historical roster row exact same source/club/season must preserve own fields.
 const rp={id:r.id,sourceId:x.sourceIds[0],games:r.games,minutes:r.minutes,goals:r.goals,assists:null};const rr={league:r.league,season:2026,clubId:x.clubId};
 assert.equal(repairExtendedRoster(rp,rr).assists,x.counts.assists);const wrong={...rr,season:2025};assert.equal(repairExtendedRoster(rp,wrong),rp);roster++;
 tested++;
}
assert.equal(tested,209);assert.equal(fields,729);assert.equal(unchanged,1315);assert.equal(negative,1881);assert.equal(roster,209);
console.log({tested,fields,unchanged,negative,roster});
