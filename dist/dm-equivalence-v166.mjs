import {data166 as data} from './dm-equivalence-v166-data.mjs';
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>String(x)===String(b[i]));
const lookup=r=>data.records[r?.league+'|'+r?.id];
function identity(r,q){return r?.season===2026&&r.current&&r.league===q.league&&r.id===q.id&&r.name===q.name&&r.role===q.role&&same(r.clubIds,[q.clubId])&&same(r.sourceIds,q.sourceIds)&&(!r.dateOfBirth||r.dateOfBirth===q.dob);}
function primary(r,q){return r.games===q.siteGames&&r.minutes===q.siteMinutes&&r.goals===q.siteGoals;}
function alternate(s,q){return s&&s.espnId===q.espnId&&s.games===q.providerGames&&s.minutes===q.providerMinutes&&s.goals===q.providerGoals&&s.assists===q.providerAssists;}
export function applyDM166(r){
 const q=lookup(r);if(!q||!identity(r,q)||!primary(r,q)||r.espnAlternate&&!alternate(r.espnAlternate,q)||r.assists!==q.providerAssists||['shots','shotsOnTarget','yellows','reds'].some(k=>r[k]!=null&&r[k]!==q.stats[k]))return r;
 const old=r.espnAlternate||{};if(Object.keys(q.stats).some(k=>typeof q.stats[k]==='number'&&typeof old[k]==='number'&&q.stats[k]!==old[k]))return r;
 return {...r,dateOfBirth:q.dob,roleEvidence:'observed',roleSource:'FotMob · '+q.dmAppearances+'/'+q.providerGames+' aparições como volante',roleReference:'https://www.fotmob.com/players/'+q.fmId+'/',espnAlternate:{...old,...q.stats},espnResidual160:true,espnResidualProof:q.espnProof,dmVerified166:true};
}
export function dmIndex166(rows){
 const all={};for(const r of rows){const q=lookup(r);if(q&&r.dmVerified166&&identity(r,q)&&primary(r,q)&&alternate(r.espnAlternate,q))all[q.clubId+'|2026|'+q.league+'|'+q.id]=r.espnAlternate;}return all;
}
export function dmBridgeOnly166(index,r,opt={}){
 const q=lookup(r);if(!q||opt.role||opt.mode&&opt.mode!=='general'||!r.dmVerified166||!identity(r,q)||r.dateOfBirth!==q.dob||!alternate(r.espnAlternate,q)||index.candidates[q.league+'|'+q.id+'|'+q.clubId])return null;
 if(r.cbfPrimary){if(r.cbfPrimary.games!==q.siteGames||r.cbfPrimary.minutes!==q.siteMinutes||r.cbfPrimary.goals!==q.siteGoals||r.displayScope!=='ESPN · 2026'||r.games!==q.providerGames||r.minutes!==q.providerMinutes||r.goals!==q.providerGoals||r.assists!==q.providerAssists)return null;}else if(!primary(r,q))return null;
 const {features,coef,intercept}=data.model;if(features.some(k=>!Number.isFinite(q.values[k])))return null;
 const score=Math.max(0,Math.min(100,intercept+features.reduce((n,k)=>n+coef[k]*q.values[k],0)));if(Math.abs(score-q.general)>1e-6)return null;
 const names={totalTackles:'Desarmes',interceptions:'Interceptações',accuratePasses:'Passes certos',passSuccess:'Acerto de passes',accurateLongBalls:'Bolas longas certas',longSuccess:'Acerto de bolas longas'};
 return {score,minutes:q.providerMinutes,games:q.providerGames,role:'DM',bridgeOnly:true,dmBridge166:true,sourcePhase:q.league,verifiedPhase:q.league,source:'ESPN · modelo de equivalência para volantes',bridgeValues:features.map(k=>({label:names[k],value:q.values[k]*(k.endsWith('Success')?100:1),unit:k.endsWith('Success')?'%':'/90'})),comparison:null,scopeNote:'ESPN e FotMob: '+q.providerGames+' jogos, '+q.providerMinutes+' min, '+q.providerGoals+' G/'+q.providerAssists+' A, '+q.dmAppearances+' aparições como volante. CBF: '+q.siteGames+' jogos, '+q.siteMinutes+' min e '+q.siteGoals+' G; observações separadas.'};
}
