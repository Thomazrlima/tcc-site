import {evidence as q} from './luca-recovery-v163-data.mjs';
const c=q.candidate,k='BRA2|421718|2863';
function exact(r){
 return r?.current&&r.season===2026&&r.league==='BRA2'&&r.id==='421718'&&r.name==='Luca Sosa'&&r.role==='Centre-Back'&&r.clubIds?.length===1&&String(r.clubIds[0])==='2863'&&r.sourceIds?.length===1&&r.sourceIds[0]==='cbf:972544'&&(!r.dateOfBirth||r.dateOfBirth===q.dob)&&r.games===q.cbfGames&&r.minutes===q.cbfMinutes&&r.goals===q.cbfGoals&&r.assists===0;
}
export function applyLuca163(r){
 if(!exact(r)||r.espnAlternate)return r;
 return {...r,dateOfBirth:q.dob,roleEvidence:'observed',roleSource:'FotMob · zagueiro em 12 das 13 aparições; 1 sem posição',roleReference:'https://www.fotmob.com/players/585911/',espnAlternate:q.stats,espnResidual160:true,espnResidualProof:q.espnProof,lucaVerified163:true};
}
export function lucaIndex163(rows){
 const r=rows.find(r=>exact(r)&&r.lucaVerified163&&r.espnAlternate===q.stats);
 return r?{'2863|2026|BRA2|421718':q.stats}:{};
}
export function installLuca163(index,overlay){
 if(overlay?.version!=='V129'||index.candidates[k]||overlay.candidates[k]||c.canonicalId!=='421718'||c.canonicalClubId!=='2863'||c.phase!=='BRA2'||c.minutes!==1012||c.games!==13||!c.identitySha256||!Number.isFinite(c.general)||!c.neutralMissing||!c.detail.roles.CB)return;
 index.candidates[k]=c;overlay.candidates[k]=c;
}
