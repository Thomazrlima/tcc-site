import fs from 'node:fs';
import assert from 'node:assert/strict';
import {position172} from './new/position-label-v172-data.mjs';
import {applyPosition172} from './new/position-label-v172.mjs';
const records=JSON.parse(fs.readFileSync('../halftime-role-label-v171/runtime.json'));
let n=0,observed=0;
for(const p of position172){
 const r0=records.find(r=>r.id===p.id&&r.league===p.league);
 const r={...r0,current:true,season:2026},c=r0.candidate;
 const fixed=applyPosition172(r,c);
 assert.equal(fixed.role,p.role);assert.equal(fixed.roleEvidence,p.registrationOnly?'registered':'observed');
 assert.equal(fixed.macro,r.macro);assert.equal(fixed.games,r.games);assert.equal(fixed.minutes,r.minutes);assert.equal(fixed.goals,r.goals);
 assert.equal(fixed.position172.previousMacro,r.macro??null);assert.equal(fixed.roleReference,p.sourceUrl);
 if(!p.registrationOnly)observed++;
 n+=8;
 for(const mod of [{current:false},{season:2025},{role:'Goalkeeper'},{name:r.name+' x'},{clubIds:[]},{clubIds:[...r.clubIds,'fake']},{sourceIds:[]},{minutes:r.minutes+1},{games:r.games+1},{goals:(r.goals??0)+1},{dateOfBirth:'1900-01-01'}]){
  const altered={...r,...mod};assert.equal(applyPosition172(altered,c),altered);n++;
 }
 for(const mod of [{canonicalId:'fake'},{canonicalClubId:'fake'},{player:'fake'},{team:'fake'},{phase:'fake'},{minutes:c.minutes+1},{identitySha256:'bad'},{roles:{}}]){
  assert.equal(applyPosition172(r,{...c,...mod}),r);n++;
 }
}
assert.equal(observed,7);console.log(n+' gate assertions pass');
