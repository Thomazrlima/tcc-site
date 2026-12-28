import fs from 'node:fs';import assert from 'node:assert/strict';
import {positions175} from './new/position-label-v175-data.mjs';import {applyPosition175} from './new/position-label-v175.mjs';
const rows=JSON.parse(fs.readFileSync('../halftime-role-label-v171/runtime.json'));
let n=0;for(const p of positions175){
 const b=rows.find(x=>x.league===p.league&&x.id===p.id),r={...b,current:true,season:2026},c=b.candidate;
 const z=applyPosition175(r,c);assert.equal(z.role,p.role);assert.equal(z.roleEvidence,p.registrationOnly?'registered':'observed');assert.equal(z.macro,r.macro);assert.equal(z.games,r.games);assert.equal(z.minutes,r.minutes);assert.equal(z.goals,r.goals);assert.equal(z.roleReference,p.sourceUrl);n+=7;
 for(const m of [{current:false},{season:2025},{role:'Goalkeeper'},{name:'wrong'},{clubIds:[]},{sourceIds:[]},{games:r.games+1},{minutes:r.minutes+1},{goals:(r.goals??0)+1},{dateOfBirth:'1900-01-01'}]){const q={...r,...m};assert.equal(applyPosition175(q,c),q);n++}
 if(c)for(const m of [{canonicalId:'x'},{canonicalClubId:'x'},{player:'x'},{team:'x'},{phase:'x'},{minutes:c.minutes+1},{roles:{}}]){assert.equal(applyPosition175(r,{...c,...m}),r);n++}
 else{assert.equal(applyPosition175(r,{roles:{}}),r);n++}
}
console.log(n+' assertions pass')
