import {britezScope164} from './britez-recovery-v164.mjs';
import {groups} from './fotmob-role-groups-v104.mjs';
import {opta} from './role-score-v102.mjs';
const roleMap={'Centre-Forward':'CF','Right Winger':'W','Left Winger':'W','Right Midfield':'W','Left Midfield':'W','Attacking Midfield':'AM','Central Midfield':'CM','Defensive Midfield':'DM','Centre-Back':'CB','Left-Back':'FB','Right-Back':'FB','Goalkeeper':'GK'};
export const fotmobRole=r=>groups[r]?r:roleMap[r]??null;
const leagueOf=p=>p.split('-')[0];
export function resolveCandidate(index,row){
 if(!row?.id||!row.league)return null;
 const clubs=[...new Set((row.clubIds??[]).map(String))];
 const matches=clubs.map(club=>index.candidates[`${row.league}|${row.id}|${club}`]).filter(Boolean).filter(c=>!c.scopeGuard164||britezScope164(row));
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
 const dims=Object.entries(groups[role]).map(([d,[base,ms]])=>({d,ms,weight:base*(1+2*(target.needs[d]??0))}));
 const total=dims.reduce((s,r)=>s+r.weight,0);let weights={};for(const a of dims)for(const k of a.ms)weights[k]=a.weight/total/a.ms.length;
 const policy=candidate.rolePolicies?.[role];const p=target.percentiles,needs=target.needs,mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
 if(policy==='CB80'){const dw=Object.fromEntries(['tackles','interceptions','recoveries','clearances'].map(k=>[k,1+2*needs[['tackles','recoveries'].includes(k)?'press':'boxDefense']]));const aw=Object.fromEntries(['passes','longPasses','lineBreak'].map(k=>[k,1+2*needs[k==='longPasses'?'switch':'link']]));weights={...Object.fromEntries(Object.entries(dw).map(([k,v])=>[k,.8*v/Object.values(dw).reduce((a,b)=>a+b,0)])),...Object.fromEntries(Object.entries(aw).map(([k,v])=>[k,.2*v/Object.values(aw).reduce((a,b)=>a+b,0)]))};}
 else if(['FB2','AM1','WMasked'].includes(policy)){
  if(!p)return null;
  const supply=mean([p.shotsOnTarget,p.bigChances]),control=mean([p.possession,p.passAccuracy]),direct=mean([p.crosses,p.longBalls]),defWork=mean([1-p.possession,p.tackles,p.clearances]);
  const a=policy==='FB2'?{defense:Math.pow(.2+defWork,2),attack:Math.pow(.2+control+.3*direct,2)}:policy==='AM1'?{organize:.2+control,create:.2+1-supply}:{finish:.4+.6*(1-supply),dribble:.3+.6*(1-control),create:.4+.6*supply};
  const axes=policy==='FB2'?{defense:['tackles','interceptions','recoveries'],attack:['xa','chances','dribble']}:policy==='AM1'?{organize:['passes','lineBreak'],create:['chances','xa','assists']}:{finish:['goals','xg'],dribble:['dribble'],create:['chances','xa','assists']};
  const den=Object.values(a).reduce((s,v)=>s+v,0),mixed=Object.fromEntries(Object.entries(weights).map(([k,v])=>[k,.5*v]));for(const [k,ms] of Object.entries(axes))for(const m of ms)mixed[m]=(mixed[m]??0)+.5*a[k]/den/ms.length;
  const cv=Object.entries(mixed).reduce((s,[k,w])=>s+(Number.isFinite(pct[k])?w:0),0);if(cv>=.7)weights=mixed;else if(policy==='WMasked')return null;
 }
 // V178: a fonte não traz bolas longas certas para goleiros. A medida sai e o peso vai para as que têm dado.
 if(role==='GK'){delete weights.longPasses;const s=Object.values(weights).reduce((x,y)=>x+y,0);for(const k in weights)weights[k]/=s;
  // Decisão do autor: gols evitados divide o peso com % de defesas. Sem esse dado, fica com o peso todo.
  if(Number.isFinite(pct.savePct))weights.savePct=weights.goalsPrevented=weights.goalsPrevented/2;}
 let coverage=0,score=0;const metrics=[];
 for(const [m,weight] of Object.entries(weights)){const p=pct[m];const observed=Number.isFinite(p);if(observed){coverage+=weight;score+=weight*p;}metrics.push({metric:m,weight,value:candidate.detail.values?.[m]??null,percentile:observed?p:null})}
 const from=opta[leagueOf(candidate.phase)],to=opta[target.league];if(coverage<.7||!Number.isFinite(from)||!Number.isFinite(to))return null;
 const factor=Math.min(1,from/to),neutralCorrection=candidate.neutralMissing&&role!=='GK'?Math.max(0,1-coverage)*50*factor:0;const measured=(role==='GK'?score/coverage:score)*factor+neutralCorrection,shrink=candidate.shortExposure?candidate.minutes/(candidate.minutes+1200):1,adjusted=50*factor+(measured-50*factor)*shrink;return {score:adjusted,rolePolicy:policy,rolePolicies:candidate.rolePolicies,neutralCorrection:neutralCorrection*shrink,exposureCorrection:adjusted-measured,shortExposure:candidate.shortExposure===true,lowerExposure:candidate.lowerExposure===true,coverage,factor,role,metrics,sourcePhase:candidate.phase,targetPhase:target.phase,source:candidate.source||'FotMob · avaliação por função',provisional:candidate.provisional===true,...(role==='GK'?{semDefesas:!Number.isFinite(pct.savePct)}:{})};
}
// This function never widens the already eligible app pool. Pass the exact result of filterByMarketYear + age/role/league/club filters.
export function rankFotmobV105(index,eligibleRows,{destination=null,role=null,mode='general',incumbent=null}={}){
 const target=resolveDestination(index,destination??{}),functionRole=fotmobRole(role),ranked=[],unscored=[];
 const starter=incumbent?resolveCandidate(index,incumbent):null;
 for(const row of eligibleRows){const c=resolveCandidate(index,row);let value=null,reason=null;
  if(!c)reason='Identidade/clube/recorte FotMob não verificados';else if(role&&!functionRole)reason='Função não validada no V105';else if(functionRole&&!c.roles[functionRole])reason='Função sem evidência FotMob suficiente';else if(mode==='club'){
    if(!target)reason='Clube destino sem vínculo coletivo validado';else if(!functionRole)reason='Selecione uma função';else value=contextualScore(c,functionRole,target);
    if(!value&&!reason)reason='Cobertura ponderada insuficiente';
  }else {const score=functionRole?c.roles[functionRole].general:c.general;if(Number.isFinite(score))value={score,role:functionRole,sourcePhase:c.phase,source:c.source||'FotMob · média contextual por liga',neutralCorrection:functionRole?c.roles[functionRole].neutralCorrection:c.neutralCorrection,provisional:c.provisional===true,rolePolicies:c.rolePolicies,rolePolicy:functionRole?c.rolePolicies?.[functionRole]:null,shortExposure:c.shortExposure===true,lowerExposure:c.lowerExposure===true};else reason='Nota geral não disponível';}
  if(!value){unscored.push({...row,fotmobScore:null,fotmobUnavailable:reason});continue;}
  // Incumbent is only a comparison, not an unvalidated alteration of V105. Require same source phase as destination.
  let comparison=null;if(mode==='club'&&starter&&target&&starter.phase===target.phase&&starter.team===target.id&&functionRole){const s=contextualScore(starter,functionRole,target);if(s)comparison={score:s.score,difference:value.score-s.score,incumbentId:incumbent.id,incumbentName:incumbent.name,source:'FotMob V105, mesmo destino e mesma função'}}
  ranked.push({...row,fotmobScore:{...value,comparison,verifiedPhase:c.verifiedPhase,latestPhase:c.latestPhase,minutes:c.minutes}});
 }
 ranked.sort((a,b)=>b.fotmobScore.score-a.fotmobScore.score||String(a.id).localeCompare(String(b.id)));
 return {ranked,unscored,eligibleCount:eligibleRows.length,scoredCount:ranked.length,destination:target,mode};
}
