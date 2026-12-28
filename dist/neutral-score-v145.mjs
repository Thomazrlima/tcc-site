import {neutralData} from './neutral-score-v145-data.mjs';
const eq=(a,b)=>Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<1e-6;
export function installNeutralScore(index,season,overlay){
 if(overlay?.version!=='V129')return;
 for(const [k,c] of Object.entries(neutralData.newCandidates)){
  if(!index.candidates[k]&&!overlay.candidates[k]&&k===c.phase+'|'+c.canonicalId+'|'+c.canonicalClubId&&c.identitySha256&&c.minutes>=600&&Number.isFinite(c.general)){index.candidates[k]=c;overlay.candidates[k]=c;}
 }
 for(const [k,a] of Object.entries(neutralData.corrections)){const c=index.candidates[k];if(!c||!eq(c.general,a.old)||!Object.entries(a.roles).every(([r,z])=>eq(c.roles[r]?.general,z.old)))continue;
  const roles=Object.fromEntries(Object.entries(c.roles).map(([r,z])=>[r,{...z,general:a.roles[r].new,neutralCorrection:a.roles[r].delta}]));
  const n={...c,roles,general:a.new,neutralCorrection:a.new-a.old,neutralMissing:true};index.candidates[k]=n;if(overlay.candidates[k])overlay.candidates[k]=n;
 }
 for(const [k,a]of Object.entries(neutralData.season)){const s=season[k];if(s&&eq(s.general,a.old))season[k]={...s,general:a.new,neutralCorrection:a.new-a.old};}
}
