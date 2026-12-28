import {keeperCardSummary as espnSummary} from './keeper-card-v170.mjs';
import {keeperFm171} from './keeper-fm-v172-data.mjs';
// Same technical denominator, explicit provider/phase. No estimation of saves totals from rounded rates.
const same=(a,b)=>String(a)===String(b);
const sameClubs=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>same(x,b[i]));
const number=(x)=>Number.isFinite(x)&&x>=0;
function exactFm(r,c,display){
 const p=keeperFm171[r.league+'|'+r.id];
 if(!p||!c||!c.roles?.GK||!same(c.canonicalId,r.id)||!same(p.id,r.id)||p.league!==r.league||
 !same(c.player,p.providerId)||!same(c.team,p.providerTeam)||!same(c.canonicalClubId,p.clubId)||
 !sameClubs(r.clubIds,p.clubIds)||!r.clubIds.some(x=>same(x,p.clubId))||
 c.phase!==p.phase||c.verifiedPhase!==p.verifiedPhase||c.latestPhase!==p.latestPhase||
 c.minutes!==p.minutes||(c.games!=null&&c.games!==p.games)||
 (c.identitySha256??null)!==p.identitySha256||
 !(p.games>0&&p.minutes>0&&number(p.savesP90)))return null;
 if(p.proof){
  if(p.savePct!==null||c.detail?.values?.saves!==p.savesP90)return null;
  if(p.proof==='candidate-games'){if(c.games!==p.games)return null;}
  else if(p.proof==='verified-technical-counts'){const a=display.fotmobAlternate;if(!a||!same(a.playerId,p.providerId)||!same(a.teamId,p.providerTeam)||!same(a.clubId,p.clubId)||a.phase!==p.phase||a.minutes!==p.minutes||a.games!==p.games||a.providerSeason!==p.phaseLabel)return null;}
  else if(p.proof==='exact-phase-primary'){if(r.source!=='current2026fotmob'||!same(r.fotmobId,p.providerId)||!same(r.fotmobTeamId,p.providerTeam)||r.fotmobPhase!==p.phase||r.fotmobProviderSeason!==p.phaseLabel||r.minutes!==p.minutes||r.games!==p.games)return null;}
  else return null;
 }else if(!number(p.savePct)||p.savePct>100)return null;
 return p;
}
export function keeperCardSummary(r,display,verified={},candidate=null){
 const e=espnSummary(r,display,verified);
 if(!e)return null;
 if(e.scope&&(e.saves!=null||e.savePct!=null)){
  const {saves,...rest}=e;
  return {...rest,savesP90:number(saves)&&e.minutes>0?saves*90/e.minutes:null,savesTotal:saves,source:'ESPN'};
 }
 const p=exactFm(r,candidate,display);
 if(p)return {games:p.games,minutes:p.minutes,savesP90:p.savesP90,savePct:p.savePct,
  savesTotal:null,scope:'FotMob · '+p.phaseLabel+(p.clubIds.length>1?' · múltiplos clubes':''),source:'FotMob'};
 return {games:e.games,minutes:e.minutes,savesP90:null,savePct:null,savesTotal:null,scope:null,source:null};
}
