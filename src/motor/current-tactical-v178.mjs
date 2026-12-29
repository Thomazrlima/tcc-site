// Observed tactical decision aid, not predicted transfer success. No price in score.
// Cohorts, denominator and source requirements declared in docs/TACTICAL_V74.md.
import {currentMicro,coherentDisplayRecord} from './current-observations.mjs';
import {calibrationIndex} from './league-calibration-v178.mjs';
import {percentilDe} from './percentil.mjs';
import {priceFitFrontier} from './value-frontier.mjs';
const fin=Number.isFinite;
const clamp=x=>Math.max(0,Math.min(1,x));
const preparados=new WeakMap(),percentile=(a,x)=>{let p=preparados.get(a);if(!p)preparados.set(a,p=percentilDe(a));return p(x)};
const key=r=>r.league+'|'+r.id;
const metrics=['conversion','shots','shotsOn','shotAccuracy','passes','passCompletion','touches','touchesInOppBox','duelsWon','duelSuccess','recoveries','progressiveCarries','tackles','interceptions','blocks','clearances','shotAssists','bigChancesCreated','crossAccuracy','savePct'];
const positionAxis={
 keeper:{prevent:['savePct'],build:['passCompletion']},
 forward:{finish:['goals','conversion','shotAccuracy'],presence:['shotsOn','touchesInOppBox'],build:['passes','passCompletion'],create:['assists','shotAssists']},
 wide:{finish:['goals','conversion'],create:['assists','shotAssists','bigChancesCreated'],carry:['progressiveCarries','touchesInOppBox'],build:['passes','passCompletion']},
 midfield:{create:['assists','shotAssists','bigChancesCreated'],build:['passes','passCompletion','touches'],carry:['progressiveCarries'],prevent:['recoveries','duelSuccess']},
 defensive:{prevent:['tackles','interceptions','recoveries','duelSuccess'],build:['passes','passCompletion'],carry:['progressiveCarries'],aerial:['clearances','blocks']},
 fullback:{prevent:['tackles','interceptions','recoveries','duelSuccess'],build:['passes','passCompletion'],carry:['progressiveCarries'],create:['shotAssists','crossAccuracy']}
};
export function roleGroup(role){
 if(role==='Goalkeeper')return 'keeper';if(/Centre-Forward|Second Striker/.test(role||''))return 'forward';if(/Winger|Left Midfield|Right Midfield/.test(role||''))return 'wide';if(/Central Midfield|Attacking Midfield/.test(role||''))return 'midfield';if(/Left-Back|Right-Back/.test(role||''))return 'fullback';if(/Defensive Midfield|Centre-Back/.test(role||''))return 'defensive';return null;
}
function espnScope(r,verified){
 if(!r?.current)return null;const d=coherentDisplayRecord(r);
 if(d.displayScope)return r.espnAlternate;
 if(r.clubIds?.length!==1)return null;
 const s=verified[r.clubIds[0]+'|2026|'+r.league+'|'+r.id];
 return s&&s.games===r.games&&s.goals===r.goals&&s.assists===r.assists?s:null;
}
export function buildTacticalIndex(rows,verified,calibration){
 const by=new Map(),macroPeers=new Map(),cal=calibrationIndex(rows.map(coherentDisplayRecord),calibration);
 for(const original of rows){
  const r=coherentDisplayRecord(original),role=roleGroup(r.role);
  if(!r.macro||!r.valid||r.minutes<900||r.clubIds?.length!==1)continue;
  const s=espnScope(original,verified),raw={};
  for(const m of metrics)raw[m]=currentMicro(original,m,verified);
  // Ratio evidence must have exposure; reject tiny denominators and malformed ratios.
  if(!(s?.shots>=15))raw.conversion=raw.shotAccuracy=null;
  if(!(s?.passes>=50)&&!(r.keeper2026?.passes>=50))raw.passCompletion=null;
  if(!(s?.duels>=20))raw.duelSuccess=null;
  if(!(s?.crosses>=10))raw.crossAccuracy=null;
  if(!(r.keeper2026?.saves+r.keeper2026?.goalsConceded>=30)&&!(s?.saves+s?.goalsConceded>=30))raw.savePct=null;
  for(const k of ['conversion','shotAccuracy','passCompletion','duelSuccess','crossAccuracy','savePct'])if(fin(raw[k])&&(raw[k]<0||raw[k]>100))raw[k]=null;
  const c=cal.get(key(r));
  raw.goals=c?.points?.[1]??null;raw.assists=c?.points?.[0]??null;
  const g=r.league+'|'+role,m=r.league+'|'+r.macro,item={r,raw,role};if(!macroPeers.has(m))macroPeers.set(m,[]);macroPeers.get(m).push(item);if(role){if(!by.has(g))by.set(g,[]);by.get(g).push(item);}
 }
 const eligibleFields=items=>{const out={};for(const m of metrics){const a=items.map(x=>x.raw[m]).filter(fin);if(a.length>=15&&Math.max(...a)>Math.min(...a))out[m]=a;}return out;};
 const macroFields=new Map([...macroPeers].map(([k,v])=>[k,eligibleFields(v)]));
 const index=new Map();
 for(const [g,items] of by){
  const available=eligibleFields(items);
  for(const x of items){
   const scores={};for(const m of metrics){const pool=available[m]||macroFields.get(x.r.league+'|'+x.r.macro)?.[m];if(fin(x.raw[m])&&pool)scores[m]={p:percentile(pool,x.raw[m]),value:x.raw[m],peers:pool.length,basis:available[m]?'local_role':'local_macro'};}
   for(const m of ['goals','assists'])if(fin(x.raw[m]))scores[m]={p:x.raw[m],value:cal.get(key(x.r))?.[m==='goals'?'g':'a'],basis:'league_adjusted',peers:cal.get(key(x.r))?.peerCount};
   index.set(key(x.r),{role:x.role,scores});
  }
 }
 return index;
}
export function tacticalWeights(team,role,incumbentProfile=null){
 const axes=positionAxis[roleGroup(role)];if(!axes||!team||team.season!==2026)return null;
 const c=k=>team.metrics?.[k]?.percentile/100;
 const [pos,shots,conv,against,accuracy]=['possession','shots','finishing','shotsAgainst','passAccuracy'].map(c);
 if(![pos,shots,conv,against,accuracy].every(fin))return null;
 const control=clamp((pos+accuracy)/2),scarcity=1-clamp(shots),pressure=clamp((1-pos+against)/2);
 // Unit base per axis, + observed need (0..1). No learned or causal weight assertion.
 const strength={finish:1+(scarcity+1-clamp(conv))/2,presence:1+clamp(shots),create:1+scarcity,build:1+control,carry:1+(1-control),prevent:1+pressure,aerial:1+pressure};
 // If an incumbent is observed in this exact role, prioritize areas below the peer median.
 // Unknown incumbent metrics do not generate a need. The unit base remains.
 for(const [a,ms] of Object.entries(axes)){const ps=ms.map(m=>incumbentProfile?.scores?.[m]?.p).filter(fin);if(ps.length>=Math.ceil(ms.length*.7)){const deficit=Math.max(0,.5-ps.reduce((v,x)=>v+x,0)/(100*ps.length));strength[a]*=1+2*deficit;}}
 const total=Object.keys(axes).reduce((v,k)=>v+strength[k],0);
 return Object.fromEntries(Object.entries(axes).flatMap(([a,ms])=>ms.map(m=>[m,strength[a]/total/ms.length])));
}
export function tacticalFit(r,team,index,perturb=1,incumbent=null){
 const matched=incumbent?.role===r.role&&incumbent?.clubIds?.includes(String(team?.clubId))?index.get(key(incumbent)):null;
 const w=tacticalWeights(team,r.role,matched),item=index.get(key(r));if(!w||!item)return null;
 const rows=Object.entries(w).map(([metric,weight],i)=>({metric,weight:weight*(i%2===0?perturb:1/perturb),...item.scores[metric]}));
 const total=rows.reduce((a,b)=>a+b.weight,0);rows.forEach(x=>x.weight/=total);
 const coverage=rows.reduce((a,x)=>a+(fin(x.p)?x.weight:0),0),lower=rows.reduce((a,x)=>a+(fin(x.p)?x.weight*x.p:0),0),upper=Math.min(100,lower+100*(1-coverage));
 const essential={keeper:['savePct','passCompletion'],forward:['conversion','goals'],wide:['shotAssists','progressiveCarries'],midfield:['passes','passCompletion','shotAssists'],defensive:['duelSuccess','recoveries'],fullback:['duelSuccess','passes']}[item.role];
 const sufficient=coverage>=.7&&essential.every(k=>fin(item.scores[k]?.p));
 return {rows,coverage,lower,upper,sufficient,role:item.role,clubId:team.clubId,season:2026,incumbent:matched?{id:incumbent.id,role:incumbent.role,roleEvidence:incumbent.roleEvidence}:null};
}
export function rankTacticalCandidates(candidates,team,index,incumbent=null){
 const benchmark=incumbent?tacticalFit(incumbent,team,index,1,incumbent):null;
 return candidates.map(r=>({...r,tacticalRequested:true,tacticalFit:tacticalFit(r,team,index,1,incumbent),tacticalBenchmark:benchmark?.sufficient?{id:incumbent.id,name:incumbent.name,roleEvidence:incumbent.roleEvidence,lower:benchmark.lower,upper:benchmark.upper}:null})).sort((a,b)=>Number(!!b.tacticalFit?.sufficient)-Number(!!a.tacticalFit?.sufficient)||((b.tacticalFit?.sufficient?b.tacticalFit.lower:-1)-(a.tacticalFit?.sufficient?a.tacticalFit.lower:-1))||b.minutes-a.minutes||String(a.id).localeCompare(String(b.id)));
}

// Decision frontier uses only the observed market valuation and sufficient tactical evidence.
export function currentTacticalFrontier(rows){
 return priceFitFrontier(rows.map(r=>{const m=r.latestBudget||r.marketReference,valid=Number.isFinite(m?.value)&&m.value>0&&String(m.date).startsWith('2026');return {...r,latestBudget:valid?m:null,clubFit:r.tacticalFit?.sufficient&&valid?r.tacticalFit:null};}));
}
