import {groups} from './fotmob-role-groups-v104.mjs';
import {opta} from './role-score-v102.mjs';
const roleMap={'Centre-Forward':'CF','Right Winger':'W','Left Winger':'W','Right Midfield':'W','Left Midfield':'W','Attacking Midfield':'AM','Central Midfield':'CM','Defensive Midfield':'DM','Centre-Back':'CB','Left-Back':'FB','Right-Back':'FB','Goalkeeper':'GK'};
export const fotmobRole=r=>groups[r]?r:roleMap[r]??null;
const leagueOf=p=>p.split('-')[0];
export function resolveCandidate(index,row){
 if(!row?.id||!row.league)return null;
 const clubs=[...new Set((row.clubIds??[]).map(String))];
 const matches=clubs.map(club=>index.candidates[`${row.league}|${row.id}|${club}`]).filter(Boolean);
 if(row.fotmobPhase){const exact=matches.filter(c=>c.phase===row.fotmobPhase&&(!row.fotmobTeamId||c.team===String(row.fotmobTeamId)));return exact.length===1?exact[0]:null;}
 if(matches.length===1)return matches[0];
 if(!matches.length||new Set(matches.map(c=>c.player)).size!==1)return null;
 // Multi-club in a known split calendar: only a unique latest phase is resolvable. Same-phase conflict is not an ordering.
 const newest=index.latestPhase?.[row.league];const latest=matches.filter(c=>c.phase===newest);return newest&&latest.length===1?latest[0]:null;
}
export function resolveDestination(index,{clubId,league}={}){if(clubId==null||!league)return null;return index.destinations[`${league}|${clubId}`]??null}
export function contextualScore(candidate,role,target){
 if(!candidate||!target||!groups[role]||!candidate.roles[role]||candidate.minutes < (candidate.shortExposure===true?(candidate.lowerExposure===true?300:450):candidate.provisional===true?600:900))return null;
 const pct=candidate.detail?.roles?.[role];if(!pct)return null;
 const weights=Object.entries(groups[role]).map(([d,[base,ms]])=>({d,ms,weight:base*(1+2*(target.needs[d]??0))}));
 const total=weights.reduce((s,r)=>s+r.weight,0);let coverage=0,score=0;const metrics=[];
 for(const d of weights)for(const m of d.ms){const weight=d.weight/total/d.ms.length,p=pct[m];const observed=Number.isFinite(p);if(observed){coverage+=weight;score+=weight*p;}metrics.push({metric:m,weight,value:candidate.detail.values?.[m]??null,percentile:observed?p:null})}
 const from=opta[leagueOf(candidate.phase)],to=opta[target.league];if(coverage<.7||!Number.isFinite(from)||!Number.isFinite(to))return null;
 const factor=Math.min(1,from/to),neutralCorrection=candidate.neutralMissing&&role!=='GK'?Math.max(0,1-coverage)*50*factor:0;const measured=score*factor+neutralCorrection,shrink=candidate.shortExposure?candidate.minutes/(candidate.minutes+1200):1,adjusted=50*factor+(measured-50*factor)*shrink;return {score:adjusted,neutralCorrection:neutralCorrection*shrink,exposureCorrection:adjusted-measured,shortExposure:candidate.shortExposure===true,lowerExposure:candidate.lowerExposure===true,coverage,factor,role,metrics,sourcePhase:candidate.phase,targetPhase:target.phase,source:candidate.source||'FotMob · avaliação por função',provisional:candidate.provisional===true};
}
// This function never widens the already eligible app pool. Pass the exact result of filterByMarketYear + age/role/league/club filters.
export function rankFotmobV105(index,eligibleRows,{destination=null,role=null,mode='general',incumbent=null}={}){
 const target=resolveDestination(index,destination??{}),functionRole=fotmobRole(role),ranked=[],unscored=[];
 const starter=incumbent?resolveCandidate(index,incumbent):null;
 for(const row of eligibleRows){const c=resolveCandidate(index,row);let value=null,reason=null;
  if(!c)reason='Identidade/clube/recorte FotMob não verificados';else if(role&&!functionRole)reason='Função não validada no V105';else if(functionRole&&!c.roles[functionRole])reason='Função sem evidência FotMob suficiente';else if(mode==='club'){
    if(!target)reason='Clube destino sem vínculo coletivo validado';else if(!functionRole)reason='Selecione uma função';else value=contextualScore(c,functionRole,target);
    if(!value&&!reason)reason='Cobertura ponderada insuficiente';
  }else {const score=functionRole?c.roles[functionRole].general:c.general;if(Number.isFinite(score))value={score,role:functionRole,sourcePhase:c.phase,source:c.source||'FotMob · média contextual por liga',neutralCorrection:functionRole?c.roles[functionRole].neutralCorrection:c.neutralCorrection,provisional:c.provisional===true,shortExposure:c.shortExposure===true,lowerExposure:c.lowerExposure===true};else reason='Nota geral não disponível';}
  if(!value){unscored.push({...row,fotmobScore:null,fotmobUnavailable:reason});continue;}
  // Incumbent is only a comparison, not an unvalidated alteration of V105. Require same source phase as destination.
  let comparison=null;if(mode==='club'&&starter&&target&&starter.phase===target.phase&&starter.team===target.id&&functionRole){const s=contextualScore(starter,functionRole,target);if(s)comparison={score:s.score,difference:value.score-s.score,incumbentId:incumbent.id,incumbentName:incumbent.name,source:'FotMob V105, mesmo destino e mesma função'}}
  ranked.push({...row,fotmobScore:{...value,comparison,verifiedPhase:c.verifiedPhase,latestPhase:c.latestPhase,minutes:c.minutes}});
 }
 ranked.sort((a,b)=>b.fotmobScore.score-a.fotmobScore.score||String(a.id).localeCompare(String(b.id)));
 return {ranked,unscored,eligibleCount:eligibleRows.length,scoredCount:ranked.length,destination:target,mode};
}
