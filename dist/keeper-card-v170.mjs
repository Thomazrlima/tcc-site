import {coherentDisplayRecord,currentMicro} from './current-observations.mjs';
// A goalkeeper's four summary cells must share one observed technical exposure.
// Keep the primary league/CBF record, model and financial eligibility unchanged.
export function keeperCardSummary(r,display,verified={}){
 if(!r?.current||r.season!==2026||r.role!=='Goalkeeper')return null;
 const good=(x)=>Number.isFinite(x?.games)&&x.games>0&&Number.isFinite(x.minutes)&&x.minutes>0;
 const validStat=(n)=>Number.isFinite(n)&&n>=0?n:null;
 let stat=r.keeper2026?.valid&&r.keeper2026.season===2026&&good(r.keeper2026)?r.keeper2026:null;
 if(!stat){
  const d=coherentDisplayRecord(r);
  const q=d.displayScope?r.espnAlternate:r.clubIds?.length===1?verified[r.clubIds[0]+'|2026|'+r.league+'|'+r.id]:null;
  if(q?.valid&&q.season===2026&&good(q)&&(d.displayScope||q.games===r.games&&q.goals===r.goals))stat=q;
 }
 if(!stat)return {games:display.games,minutes:display.minutes,saves:null,savePct:null,scope:null};
 const saves=validStat(currentMicro(r,'savesTotal',verified)),pct=validStat(currentMicro(r,'savePct',verified));
 if(saves===null&&(pct===null||pct>100))return {games:display.games,minutes:display.minutes,saves:null,savePct:null,scope:null};
 return {games:stat.games,minutes:stat.minutes,saves,savePct:pct<=100?pct:null,scope:'ESPN · 2026'};
}
