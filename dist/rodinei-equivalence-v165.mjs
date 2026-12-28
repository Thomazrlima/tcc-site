import {evidence as q} from './rodinei-equivalence-v165-data.mjs';
const same=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((x,i)=>String(x)===String(b[i]));
function primary(r){return r?.season===2026&&r.current&&r.league===q.league&&r.id===q.id&&r.name===q.nameExpected&&r.role===q.registeredRole&&same(r.clubIds,[q.clubId])&&same(r.sourceIds,q.sourceIds)&&(!r.dateOfBirth||r.dateOfBirth===q.dob)&&r.games===q.siteGames&&r.minutes===q.siteMinutes&&r.goals===q.siteGoals;}
export function applyRodinei165(r){
 if(!primary(r)||r.espnAlternate||(r.assists!=null&&r.assists!==q.providerAssists)||['shots','shotsOnTarget','yellows','reds'].some(k=>r[k]!=null&&r[k]!==q.stats[k]))return r;
 return {...r,dateOfBirth:q.dob,roleEvidence:'observed',roleSource:'FotMob · 13/13 aparições como lateral-direito',roleReference:q.profile.link,espnAlternate:q.stats,espnResidual160:true,espnResidualProof:q.espnProof,rodineiVerified165:true};
}
export function rodineiIndex165(rows){const r=rows.find(r=>primary(r)&&r.rodineiVerified165&&r.espnAlternate===q.stats);return r?{'221|2026|BRA1|185966':q.stats}:{};}
export function rodineiBridgeOnly(index,r,opt={}){
 if(opt.role||opt.mode&&opt.mode!=='general'||!r?.rodineiVerified165||r.season!==2026||!r.current||r.id!==q.id||r.league!==q.league||r.role!==q.registeredRole||r.name!==q.nameExpected||!same(r.clubIds,[q.clubId])||!same(r.sourceIds,q.sourceIds)||r.dateOfBirth!==q.dob||index.candidates[q.league+'|'+q.id+'|'+q.clubId])return null;
 if(r.cbfPrimary){if(r.cbfPrimary.minutes!==q.siteMinutes||r.cbfPrimary.games!==q.siteGames||r.cbfPrimary.goals!==q.siteGoals||r.displayScope!=='ESPN · 2026'||r.minutes!==q.providerMinutes||r.games!==q.providerGames||r.goals!==q.providerGoals||r.assists!==q.providerAssists)return null;}else if(!primary(r))return null;
 const s=r.espnAlternate;if(!s||s.espnId!==q.espnId||s.minutes!==q.providerMinutes||s.goals!==q.providerGoals||s.assists!==q.providerAssists)return null;
 const c=q.coefficients,fs=Object.keys(c);if(fs.some(k=>!Number.isFinite(q.values[k])))return null;
 const score=Math.max(0,Math.min(100,q.intercept+fs.reduce((n,k)=>n+c[k]*q.values[k],0)));
 if(Math.abs(score-q.general)>1e-6)return null;
 const names={totalTackles:'Desarmes',interceptions:'Interceptações',shotAssists:'Passes para finalização',accurateCrosses:'Cruzamentos certos',crossSuccess:'Acerto de cruzamentos',accuratePasses:'Passes certos',passSuccess:'Acerto de passes',accurateLongBalls:'Bolas longas certas'};
 return {score,minutes:q.providerMinutes,games:q.providerGames,role:'FB',bridgeOnly:true,sourcePhase:q.league,verifiedPhase:q.league,source:'ESPN · modelo de equivalência de score por função',bridgeValues:fs.map(k=>({label:names[k],value:q.values[k]*(k.endsWith('Success')?100:1),unit:k.endsWith('Success')?'%':'/90'})),comparison:null};
}
export function mergeRodinei165(records,lg){
 if(lg!==q.league)return;const k=q.league+'|'+q.id,old=records[k]||[];
 if(old.some(x=>String(x.clubId)===q.clubId&&(x.phase||lg)===lg))return;
 records[k]=[...old,{...q.profile,partialCensus161:true,originalMetricCount161:0}];
}
