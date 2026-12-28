import {roleData} from './role-calibration-v150-data.mjs';
const eq=(a,b)=>Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<1e-6;
export function installRoleCalibration(index,overlay){
 if(overlay?.version!=='V129')return;
 for(const[k,a]of Object.entries(roleData.corrections)){
  const c=index.candidates[k];if(!c||c.minutes<900||!['BRA1','BRA2'].includes(c.phase)||!eq(c.general,a.old)||!Object.entries(a.roles).every(([r,z])=>eq(c.roles[r]?.general,z.old)))continue;
  const newRoles={...c.roles};const policies={};for(const[r,z]of Object.entries(a.roles)){newRoles[r]={...newRoles[r],general:z.new};policies[r]=z.mode;}
  const n={...c,roles:newRoles,general:a.new,rolePolicies:policies};index.candidates[k]=n;if(overlay.candidates[k])overlay.candidates[k]=n;
 }
 for(const[k,c]of Object.entries(roleData.newCandidates)){
  if(index.candidates[k]||overlay.candidates[k]||k!==c.phase+'|'+c.canonicalId+'|'+c.canonicalClubId||!c.identitySha256||c.minutes<600||!Number.isFinite(c.general))continue;
  index.candidates[k]=c;overlay.candidates[k]=c;
 }
}
