import {positions175} from './position-label-v175-data.mjs';
const map=new Map(positions175.map(x=>[x.league+'|'+x.id,x]));
const eq=(a,b)=>a!=null&&b!=null&&String(a)===String(b);
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>eq(v,b[i]));
// Verified position metadata, not a score. A registered role is not a claim of dominant lineup exposure.
export function applyPosition175(r,c){
 const p=map.get(r?.league+'|'+r?.id);
 if(!p||!r.current||r.season!==2026||r.role||r.name!==p.name||!same(r.clubIds,p.clubIds)||!same(r.sourceIds,p.sourceIds)||r.games!==p.games||r.minutes!==p.minutes||r.goals!==p.goals||(r.dateOfBirth&&r.dateOfBirth!==p.dob))return r;
 if(p.scored){
  if(!p.official||!c||!eq(c.canonicalId,r.id)||!eq(c.canonicalClubId,p.clubIds[0])||!eq(c.player,p.providerId)||!eq(c.team,p.providerTeam)||c.phase!==p.league||c.minutes!==p.providerMinutes||!c.roles?.[p.family])return r;
 }else if(c||!p.priorCrosswalk||!same(p.priorCrosswalk.sourceIds,r.sourceIds)||!eq(p.priorCrosswalk.fmId,p.providerId)||!eq(p.priorCrosswalk.fmTeam,p.providerTeam)||p.priorCrosswalk.dob!==p.dob)return r;
 const l=p.lineup,observed=!p.registrationOnly&&p.scored&&l?.allAppearances===r.games&&l.listedAppearances>=4&&l.listedAppearances/l.allAppearances>=.7&&l.providerMinutes===p.providerMinutes&&l.associatedMinutes/l.providerMinutes>=.7;
 return {...r,role:p.role,roleEvidence:observed?'observed':'registered',roleSource:observed?'FotMob · '+l.listedAppearances+'/'+l.allAppearances+' aparições na escalação':'FotMob · cadastro principal ('+p.providerLabel+')',roleReference:p.sourceUrl,roleLineupEvidence:observed?l:undefined,position172:{registeredRole:p.role,sourcePosition:p.providerLabel,previousMacro:r.macro??null,observed,sourceHash:p.sha256,release:'V175'}};
}
