// Display-only selection. Do not change the CBF primary ranking and never mix sources.
export function coherentDisplayRecord(r){
 const a=r?.espnAlternate;
 if(!r?.current||r.assists!=null||!a||a.season!==2026||!Number.isFinite(a.minutes)||a.minutes<=0||!Number.isFinite(a.games)||!Number.isFinite(a.goals)||!Number.isFinite(a.assists))return r;
 return {...r,games:a.games,minutes:a.minutes,goals:a.goals,assists:a.assists,starts:a.starts??null,shots:a.shots??null,shotsOnTarget:a.shotsOnTarget??null,displayScope:'ESPN · 2026',cbfPrimary:{games:r.games,minutes:r.minutes,goals:r.goals,assists:r.assists}};
}
export function currentMicro(r,key,verified={}){
 if(!r?.current)return null;
 const g=r.keeper2026;
 if(g?.valid&&g.season===2026){
  const ratio=(a,b,f)=>Number.isFinite(a)&&Number.isFinite(b)&&b>0?f*a/b:null;
  const stats={savesTotal:g.saves,saves:ratio(g.saves,g.minutes,90),savePct:g.savePct,cleanSheetsCount:g.cleanSheets,cleanSheetRate:ratio(g.cleanSheets,g.games,100),goalsConcededTotal:g.goalsConceded,goalsConceded:ratio(g.goalsConceded,g.games,1),passes:ratio(g.passes,g.minutes,90),passCompletion:ratio(g.accuratePasses,g.passes,100)};
  if(key in stats)return stats[key]??null;
 }
 const display=coherentDisplayRecord(r);let s=display.displayScope?r.espnAlternate:null;
 if(!s&&r.clubIds?.length===1){
  const k=r.clubIds[0]+'|2026|'+r.league+'|'+r.id;const q=verified[k];
  if(q&&q.games===r.games&&q.goals===r.goals)s=q;
 }
 if(!s)return null;
 const ratio=(n,d,scale)=>Number.isFinite(n)&&Number.isFinite(d)&&d>0?scale*n/d:null;
 const rate=k=>ratio(s[k],s.minutes,90);
 const result={conversion:ratio(s.goals,s.shots,100),shots:rate('shots'),shotsOn:rate('shotsOnTarget'),shotAccuracy:ratio(s.shotsOnTarget,s.shots,100),passes:rate('passes'),passCompletion:ratio(s.accuratePasses,s.passes,100),duelsWon:rate('duelsWon'),duels:rate('duels'),duelSuccess:ratio(s.duelsWon,s.duels,100),recoveries:rate('recoveries'),progressiveCarries:rate('progressiveCarries'),touches:rate('touches'),touchesInOppBox:rate('touchesInOppBox'),tackles:rate('tackles'),interceptions:rate('interceptions'),blocks:rate('blocks'),clearances:rate('clearances'),shotAssists:rate('shotAssists'),bigChancesCreated:rate('bigChancesCreated'),bigChancesMissed:rate('bigChancesMissed'),crosses:rate('crosses'),crossAccuracy:ratio(s.accurateCrosses,s.crosses,100),longBalls:rate('longBalls'),longBallAccuracy:ratio(s.accurateLongBalls,s.longBalls,100),foulsDrawn:rate('foulsSuffered'),foulsCommitted:rate('foulsCommitted'),savesTotal:Number.isFinite(s.saves)?s.saves:null,saves:rate('saves'),savePct:r.role==='Goalkeeper'&&Number.isFinite(s.saves)&&Number.isFinite(s.goalsConceded)?ratio(s.saves,s.saves+s.goalsConceded,100):null,goalsConcededTotal:r.role==='Goalkeeper'?s.goalsConceded??null:null,cleanSheetsCount:r.role==='Goalkeeper'?s.cleanSheets??null:null,cleanSheetRate:r.role==='Goalkeeper'?ratio(s.cleanSheets,s.games,100):null};
 return result[key]??null;
}
