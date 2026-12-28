import {position172} from './position-label-v172-data.mjs';
const map=new Map(position172.map(x=>[x.league+'|'+x.id,x]));
const eq=(a,b)=>a!=null&&b!=null&&String(a)===String(b);
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>eq(v,b[i]));
// Position metadata only. Registered main role is not an observed match position.
export function applyPosition172(r,c){
 const p=map.get(r?.league+'|'+r?.id);
 if(!p||!r.current||r.season!==2026||r.role||r.name!==p.name||!same(r.clubIds,p.clubIds)||!same(r.sourceIds,p.sourceIds)||
 r.games!==p.siteGames||r.minutes!==p.siteMinutes||r.goals!==p.siteGoals||!c||!eq(c.canonicalId,r.id)||
 !eq(c.canonicalClubId,p.clubIds[0])||!eq(c.player,p.providerId)||!eq(c.team,p.providerTeam)||
 c.phase!==p.candidatePhase||c.minutes!==p.candidateMinutes||
 (c.identitySha256??null)!==(p.candidateIdentitySha256??null)||!c.roles?.[p.family]||
 (r.dateOfBirth&&r.dateOfBirth!==p.dob))return r;
 const l=p.lineup,observed=!!l&&l.allAppearances>0&&l.listedAppearances>=4&&l.listedAppearances/l.allAppearances>=.7&&l.providerMinutes>0&&l.associatedMinutes/l.providerMinutes>=.7;
 return {...r,role:p.role,roleEvidence:observed?'observed':'registered',
 roleSource:observed?'FotMob · '+l.listedAppearances+'/'+l.allAppearances+' aparições na escalação':'FotMob · cadastro principal ('+p.providerLabel+')',
 roleReference:p.sourceUrl,roleLineupEvidence:observed?l:undefined,
 position172:{registeredRole:p.role,sourcePosition:p.providerLabel,previousMacro:r.macro??null,observed,sourceHash:p.profileSha256}};
}
