import {evidence as q} from './britez-recovery-v164-data.mjs';
const c=q.candidate,k='BRA2|262851|10870';
function exact(r){
 return r?.current&&r.season===2026&&r.league==='BRA2'&&r.id==='262851'&&r.name==='Emanuel Brítez'&&r.role==='Centre-Back'&&r.clubIds?.length===1&&String(r.clubIds[0])==='10870'&&r.sourceIds?.length===1&&r.sourceIds[0]==='cbf:775569'&&(!r.dateOfBirth||r.dateOfBirth===q.dob)&&r.games===q.cbfGames&&r.minutes===q.cbfMinutes&&r.goals===q.cbfGoals&&r.assists==null;
}
export function applyBritez164(r){
 if(!exact(r)||r.espnAlternate)return r;
 return {...r,dateOfBirth:q.dob,roleEvidence:'observed',roleSource:'FotMob · zagueiro em 12/12 aparições',roleReference:'https://www.fotmob.com/players/427614/',espnAlternate:q.stats,espnResidual160:true,espnResidualProof:q.espnProof,britezVerified164:true};
}
export function britezScope164(r){
 if(!r?.britezVerified164||r.season!==2026||!r.current||r.id!=='262851'||r.league!=='BRA2'||r.role!=='Centre-Back'||r.name!=='Emanuel Brítez'||r.clubIds?.length!==1||String(r.clubIds[0])!=='10870'||r.sourceIds?.length!==1||r.sourceIds[0]!=='cbf:775569'||r.dateOfBirth!==q.dob)return false;
 const s=r.espnAlternate;if(!s||s.espnId!=='200206'||s.games!==12||s.minutes!==1073||s.goals!==0||s.assists!==1)return false;
 if(r.cbfPrimary)return r.cbfPrimary.games===11&&r.cbfPrimary.minutes===982&&r.cbfPrimary.goals===0&&r.displayScope==='ESPN · 2026'&&r.games===12&&r.minutes===1073&&r.goals===0&&r.assists===1;
 return exact(r);
}
export function britezIndex164(rows){
 const r=rows.find(r=>britezScope164(r)&&r.espnAlternate===q.stats);
 return r?{'10870|2026|BRA2|262851':q.stats}:{};
}
export function installBritez164(index,overlay){
 if(overlay?.version!=='V129'||index.candidates[k]||overlay.candidates[k]||c.canonicalId!=='262851'||c.canonicalClubId!=='10870'||c.phase!=='BRA2'||c.minutes!==1073||c.games!==12||!c.identitySha256||!Number.isFinite(c.general)||!c.neutralMissing||!c.detail.roles.CB)return;
 index.candidates[k]=c;overlay.candidates[k]=c;
}
