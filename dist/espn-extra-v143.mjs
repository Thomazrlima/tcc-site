import { verifiedESPNRecords } from './espn-extra-v143-data.mjs';
const records=new Map(verifiedESPNRecords.map(x=>[x.league+'|'+x.id,x]));
// Add only same-competition, same-ID, verified ESPN observation; leave primary CBF totals untouched.
export function applyVerifiedESPN(r){
 const x=records.get(r?.league+'|'+r?.id);
 if(!x||r.season!==2026||!r.current||r.name!==x.name||r.clubIds?.length!==1||String(r.clubIds[0])!==x.clubId||!x.sourceIds.some(s=>r.sourceIds?.includes(s))||r.games!==x.games||r.minutes!==x.minutes||r.goals!==x.goals||r.dateOfBirth&&r.dateOfBirth!==x.dob)return r;
 const p={...r,dateOfBirth:r.dateOfBirth??x.dob,age:r.age??x.age,role:r.role??x.role,macro:r.macro??x.macro,roleEvidence:r.role?r.roleEvidence:'registered',roleSource:r.role?r.roleSource:x.sourceUrl,espnAlternate:x.stats};
 if(p.role==='Goalkeeper'&&Number.isFinite(x.stats.saves)&&Number.isFinite(x.stats.goalsConceded))p.keeper2026={...x.stats,id:x.id};
 return p;
}
export function verifiedESPNIndex(rows){
 const out={};for(const r of rows){const x=records.get(r.league+'|'+r.id);if(x&&r.espnAlternate===x.stats)out[x.clubId+'|2026|'+x.league+'|'+x.id]=x.stats;}return out
}
