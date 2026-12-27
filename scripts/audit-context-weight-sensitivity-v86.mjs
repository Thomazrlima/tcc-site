import fs from 'node:fs';
import {buildTacticalIndex,tacticalFit} from '../dist/current-tactical-v74.mjs';
import {filterByMarketYear} from '../dist/market-period.mjs';
import {selectTeamStyle} from '../dist/club-fit.mjs';
const get=n=>JSON.parse(fs.readFileSync(new URL('../dist/'+n+'.json',import.meta.url)));
const latam=get('current-latam-tactical-2026'),rows=[...get('current-players-2026').players,...latam.players],verified={...get('espn-observations-2026-verified'),...latam.observations},market=get('current-market-index').players,styles=get('espn-team-style-2026').profiles;
for(const r of rows)if(r.marketReference&&(!market[r.id]||market[r.id].date<r.marketReference.date))market[r.id]=r.marketReference;
const ix=buildTacticalIndex(rows,verified,get('league-calibration').tcc),clubs=[...new Set(Object.values(styles).filter(t=>t.season===2026).map(t=>String(t.clubId)))].sort(),roles=['Centre-Forward','Left Winger','Right Winger','Central Midfield','Defensive Midfield','Centre-Back','Left-Back','Right-Back','Goalkeeper'];
const axes={keeper:[['savePct'],['passCompletion']],forward:[['goals','conversion','shotAccuracy'],['shotsOn','touchesInOppBox'],['passes','passCompletion'],['assists','shotAssists']],wide:[['goals','conversion'],['assists','shotAssists','bigChancesCreated'],['progressiveCarries','touchesInOppBox'],['passes','passCompletion']],midfield:[['assists','shotAssists','bigChancesCreated'],['passes','passCompletion','touches'],['progressiveCarries'],['recoveries','duelSuccess']],defensive:[['tackles','interceptions','recoveries','duelSuccess'],['passes','passCompletion'],['progressiveCarries'],['clearances','blocks']],fullback:[['tackles','interceptions','recoveries','duelSuccess'],['passes','passCompletion'],['progressiveCarries'],['shotAssists','crossAccuracy']]};
const lambdas=[0,1,2,4];
function variant(f,lambda){const ax=axes[f.role],base=new Map(ax.flatMap(a=>a.map(k=>[k,1/(ax.length*a.length)]))),rs=f.rows.map(r=>({...r,w:base.get(r.metric)*Math.pow(r.weight/base.get(r.metric),lambda)})),sum=rs.reduce((s,r)=>s+r.w,0);const cov=rs.reduce((s,r)=>s+(Number.isFinite(r.p)?r.w/sum:0),0),score=rs.reduce((s,r)=>s+(Number.isFinite(r.p)?r.w*r.p/sum:0),0);return {cov,score};}
const results=[];
for(const role of roles){
 const pool=filterByMarketYear(rows.filter(r=>r.role===role&&r.minutes>=900&&r.age>=18&&r.age<=29),2026,3000000,market);
 const fits=new Map();for(const id of clubs){const t=selectTeamStyle(styles,id,2026);if(!t)continue;
  const inc=rows.filter(r=>r.role===role&&['observed','registered'].includes(r.roleEvidence)&&r.clubIds?.length===1&&String(r.clubIds[0])===id&&r.minutes>=900).sort((a,b)=>Number(b.roleEvidence==='observed')-Number(a.roleEvidence==='observed')||(b.starts??0)-(a.starts??0)||b.minutes-a.minutes)[0]??null;
  const a=pool.map(r=>({r,f:tacticalFit(r,t,ix,1,inc)})).filter(x=>x.f?.sufficient).map(x=>({...x,vs:Object.fromEntries(lambdas.map(l=>[l,variant(x.f,l)]))}));
  fits.set(id,a);
 }
 const stat=Object.fromEntries(lambdas.map(l=>[l,{pairN:0,firstDifferent:0,orderDifferent:0,topChangedVersusCurrent:0,clubN:0}]));
 let insuff=0,fixedSizes=0;
 for(let i=0;i<clubs.length;i++)for(let j=i+1;j<clubs.length;j++){const A=clubs[i],B=clubs[j];if(!fits.has(A)||!fits.has(B))continue;
  const a=fits.get(A),b=fits.get(B),mapB=new Map(b.map(x=>[x.r.id,x]));
  // Same candidate pool for both clubs, and sufficient coverage under all intensities.
  const aa=a.filter(x=>mapB.has(x.r.id)&&!x.r.clubIds.map(String).some(c=>c===A||c===B)&&lambdas.every(l=>x.vs[l].cov>=.7&&mapB.get(x.r.id).vs[l].cov>=.7));
  if(aa.length<2){insuff++;continue} const bb=aa.map(x=>mapB.get(x.r.id));fixedSizes+=aa.length;
  const top=(xs,l)=>xs.slice().sort((x,y)=>y.vs[l].score-x.vs[l].score||String(x.r.id).localeCompare(String(y.r.id))).slice(0,5).map(x=>String(x.r.id));
  const ta=top(aa,1),tb=top(bb,1);
  for(const l of lambdas){const x=top(aa,l),y=top(bb,l),s=stat[l];s.pairN++;s.firstDifferent+=Number(x[0]!==y[0]);s.orderDifferent+=Number(x.join(',')!==y.join(','));s.topChangedVersusCurrent+=Number(x[0]!==ta[0])+Number(y[0]!==tb[0]);s.clubN+=2}
 }
 results.push({role,pool:pool.length,insuff,meanFixedPool:fixedSizes/Math.max(1,stat[1].pairN),stat});
}
const out={method:'Ex ante sensitivity only (no model selection): lambda=0 equal axis baseline; lambda=1 current; lambda=2 and 4 amplify current axis weight relative to equal-axis base via power transform, keeping underlying observations. Fixed common candidate pool excludes both clubs and requires >=70% coverage under all intensities and current essential evidence. No 2026 target fitting and no claim predictive superiority. Same age, minutes, budget €3m, roles, clubs V85.',results};
fs.writeFileSync(new URL('../docs/context-weight-sensitivity-v86.json',import.meta.url),JSON.stringify(out,null,2)+'\n');
for(const x of results)console.log(x.role,x.stat[1].pairN,...lambdas.map(l=>[l,(100*x.stat[l].firstDifferent/Math.max(1,x.stat[l].pairN)).toFixed(1),(100*x.stat[l].topChangedVersusCurrent/Math.max(1,x.stat[l].clubN)).toFixed(1)]));
