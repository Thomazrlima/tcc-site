import {evidence as q} from './iago-equivalence-v162-data.mjs';
const same=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((x,i)=>String(x)===String(b[i]));
function primary(r){return r?.season===2026&&r.current&&r.league===q.league&&r.id===q.id&&r.name===q.nameExpected&&r.role===q.registeredRole&&same(r.clubIds,[q.clubId])&&same(r.sourceIds,q.sourceIds)&&(!r.dateOfBirth||r.dateOfBirth===q.dob)&&r.games===q.siteGames&&r.minutes===q.siteMinutes&&r.goals===q.siteGoals;}
export function applyIago162(r){
 if(!primary(r)||r.espnAlternate||r.assists!=null)return r;
 return {...r,dateOfBirth:q.dob,identityAliases:[...new Set([...(r.identityAliases||[]),q.name])],roleEvidence:'observed',roleSource:'FotMob · 13/13 aparições como ponta-esquerda',roleReference:q.profile.link,espnAlternate:q.stats,espnResidual160:true,espnResidualProof:q.espnProof,iagoBridge162:true};
}
export function iagoBridgeOnly(index,r,opt={}){
 if(opt.role||opt.mode&&opt.mode!=='general'||!r?.iagoBridge162||r.season!==2026||!r.current||r.id!==q.id||r.league!==q.league||r.role!==q.registeredRole||r.name!==q.nameExpected||!same(r.clubIds,[q.clubId])||!same(r.sourceIds,q.sourceIds)||r.dateOfBirth!==q.dob||index.candidates[q.league+'|'+q.id+'|'+q.clubId])return null;
 if(r.cbfPrimary){if(r.cbfPrimary.minutes!==q.siteMinutes||r.cbfPrimary.games!==q.siteGames||r.cbfPrimary.goals!==q.siteGoals||r.displayScope!=='ESPN · 2026'||r.minutes!==q.providerMinutes||r.games!==q.providerGames||r.goals!==q.providerGoals||r.assists!==q.providerAssists)return null;}else if(!primary(r))return null;
 const s=r.espnAlternate;if(!s||s.espnId!==q.espnId||s.minutes!==q.providerMinutes||s.goals!==q.providerGoals||s.assists!==q.providerAssists)return null;
 const c=q.model.coefficients,fs=q.model.features.filter(k=>k!=='BRA2');
 if(fs.some(k=>!Number.isFinite(q.percentiles[k])))return null;
 const score=Math.max(0,Math.min(100,q.model.intercept+c.BRA2+fs.reduce((n,k)=>n+c[k]*q.percentiles[k],0)));
 if(Math.abs(score-q.general)>1e-6)return null;
 const names={goals:'Gols',xg:'xG',assists:'Assistências',xa:'xA',chances:'Chances criadas'};
 return {score,minutes:q.providerMinutes,games:q.providerGames,role:'W',partialEquivOnly:true,sourcePhase:q.league,verifiedPhase:q.league,source:'FotMob · equivalência de score geral para pontas',bridgeValues:fs.map(k=>({label:names[k],value:q.values[k],percentile:q.percentiles[k],unit:'/90'})),comparison:null};
}
export function mergeIago162(records,lg){
 if(lg!==q.league)return;const k=q.league+'|'+q.id,old=records[k]||[];
 if(old.some(x=>String(x.clubId)===q.clubId&&(x.phase||lg)===lg))return;
 records[k]=[...old,{...q.profile,partialCensus161:true,originalMetricCount161:0}];
}
