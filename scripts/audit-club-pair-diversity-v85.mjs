import fs from 'node:fs';
import {buildTacticalIndex,tacticalFit} from '../dist/current-tactical-v74.mjs';
import {filterByMarketYear} from '../dist/market-period.mjs';
import {selectTeamStyle} from '../dist/club-fit.mjs';
const get=n=>JSON.parse(fs.readFileSync(new URL('../dist/'+n+'.json',import.meta.url)));
const latam=get('current-latam-tactical-2026'),rows=[...get('current-players-2026').players,...latam.players],verified={...get('espn-observations-2026-verified'),...latam.observations},market=get('current-market-index').players,styles=get('espn-team-style-2026').profiles;
for(const r of rows)if(r.marketReference&&(!market[r.id]||market[r.id].date<r.marketReference.date))market[r.id]=r.marketReference;
const ix=buildTacticalIndex(rows,verified,get('league-calibration').tcc),clubs=[...new Set(Object.values(styles).filter(t=>t.season===2026).map(t=>String(t.clubId)))].sort(),roles=['Centre-Forward','Left Winger','Right Winger','Central Midfield','Defensive Midfield','Centre-Back','Left-Back','Right-Back','Goalkeeper'];
const budgets=[300000,1000000,3000000,10000000],results=[];
const jc=(a,b)=>{const x=new Set(a.map(r=>String(r.id))),y=new Set(b.map(r=>String(r.id)));return x.size&&y.size?[...x].filter(i=>y.has(i)).length/new Set([...x,...y]).size:null};
for(const role of roles){
 const pool=filterByMarketYear(rows.filter(r=>r.role===role&&r.minutes>=900&&r.age>=18&&r.age<=29),2026,10000000,market);
 const scores=new Map(),profiles=new Map(),incs=new Map();
 for(const id of clubs){const t=selectTeamStyle(styles,id,2026);if(!t)continue;profiles.set(id,t);
  const inc=rows.filter(r=>r.role===role&&['observed','registered'].includes(r.roleEvidence)&&r.clubIds?.length===1&&String(r.clubIds[0])===id&&r.minutes>=900).sort((a,b)=>Number(b.roleEvidence==='observed')-Number(a.roleEvidence==='observed')||(b.starts??0)-(a.starts??0)||b.minutes-a.minutes)[0]??null;incs.set(id,inc);
  const score=pool.map(r=>({r,f:tacticalFit(r,t,ix,1,inc)})).filter(x=>x.f?.sufficient).sort((a,b)=>b.f.lower-a.f.lower||String(a.r.id).localeCompare(String(b.r.id)));
  scores.set(id,score);
 }
 for(const cap of budgets){const eligible=pool.filter(r=>r.marketReference.value<=cap);const c={role,cap,clubs:profiles.size,globalCandidates:eligible.length,clubWithCandidates:0,clubWithIncumbent:0,pairs:0,insufficient:0,sameOrder:0,differentOrder:0,sameTop:0,topCount:0,overlapSum:0,meanEligible:0};
  const s=new Map();for(const id of profiles.keys()){const a=(scores.get(id)||[]).filter(x=>x.r.marketReference.value<=cap);s.set(id,a);const own=a.filter(x=>!x.r.clubIds.map(String).includes(id));c.clubWithCandidates+=Number(own.length>0);c.clubWithIncumbent+=Number(!!incs.get(id));c.meanEligible+=own.length}
  for(let i=0;i<clubs.length;i++)for(let j=i+1;j<clubs.length;j++){const a=clubs[i],b=clubs[j];if(!s.has(a)||!s.has(b))continue;c.pairs++;
   const ext=x=>!x.r.clubIds.map(String).some(k=>k===a||k===b),left=s.get(a).filter(ext).slice(0,5).map(x=>x.r),right=s.get(b).filter(ext).slice(0,5).map(x=>x.r);
   if(left.length<2||right.length<2){c.insufficient++;continue}
   if(left.map(r=>r.id).join(',')===right.map(r=>r.id).join(','))c.sameOrder++;else c.differentOrder++;
   c.sameTop+=Number(left[0].id===right[0].id);c.topCount++;c.overlapSum+=jc(left,right);
  }
  c.meanEligible/=Math.max(1,c.clubs);c.meanJaccard=c.topCount?c.overlapSum/c.topCount:null;delete c.overlapSum;results.push(c);
 }
}
const aggregate=results.reduce((a,r)=>{for(const k of ['pairs','insufficient','sameOrder','differentOrder','sameTop','topCount'])a[k]=(a[k]||0)+r[k];return a},{});
const out={method:'Pairwise common external candidate pool; for each role and budget, scores fixed and each pair excludes candidates belonging to either club. No forced diversity. 2026 role evidence, verified prices, 900 minutes, 18–29 years. Five supported leagues only; club profiles from ESPN; score is exploratory decision support, not a causal or prospective fit validation.',clubs:clubs.length,roles,budgets,aggregate,results};
fs.writeFileSync(new URL('../docs/club-pair-diversity-v85.json',import.meta.url),JSON.stringify(out,null,2)+'\n');
console.log(JSON.stringify({clubs:clubs.length,aggregate,cap3000000:results.filter(r=>r.cap===3000000)},null,2));
