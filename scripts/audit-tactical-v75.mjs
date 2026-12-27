import fs from 'node:fs';
import {buildTacticalIndex,tacticalFit} from '../dist/current-tactical-v74.mjs';
import {filterByMarketYear} from '../dist/market-period.mjs';
import {selectTeamStyle} from '../dist/club-fit.mjs';
const get=n=>JSON.parse(fs.readFileSync(new URL('../dist/'+n+'.json',import.meta.url)));
const latam=get('current-latam-tactical-2026'),rows=[...get('current-players-2026').players,...latam.players],verified={...get('espn-observations-2026-verified'),...latam.observations},market=get('current-market-index').players,styles=get('espn-team-style-2026').profiles;
for(const r of rows)if(r.marketReference&&(!market[r.id]||market[r.id].date<r.marketReference.date))market[r.id]=r.marketReference;
const ix=buildTacticalIndex(rows,verified,get('league-calibration').tcc),clubs=['8718','614','189'];
const roles=['Centre-Forward','Left Winger','Right Winger','Central Midfield','Defensive Midfield','Centre-Back','Left-Back','Right-Back','Goalkeeper'],results=[];
const top=(pool,t,z=1,inc=null)=>pool.map(r=>({id:r.id,name:r.name,fit:tacticalFit(r,t,ix,z,inc)})).filter(r=>r.fit?.sufficient).sort((a,b)=>b.fit.lower-a.fit.lower||String(a.id).localeCompare(String(b.id)));
const jaccard=(a,b)=>{const x=new Set(a.map(r=>r.id)),y=new Set(b.map(r=>r.id));return x.size&&y.size?[...x].filter(i=>y.has(i)).length/new Set([...x,...y]).size:null};
for(const role of roles)for(const budget of [300000,1000000,3000000,10000000]){
 const pool=filterByMarketYear(rows.filter(r=>r.role===role&&r.minutes>=900&&r.age>=18&&r.age<=29&&!r.clubIds.some(c=>clubs.includes(String(c)))),2026,budget,market),out={role,budget,pool:pool.length,clubs:{}};
 for(const id of clubs){const t=selectTeamStyle(styles,id,2026),inc=rows.filter(r=>r.role===role&&['observed','registered'].includes(r.roleEvidence)&&r.clubIds?.length===1&&r.clubIds[0]===id&&r.minutes>=900).sort((a,b)=>Number(b.roleEvidence==='observed')-Number(a.roleEvidence==='observed')||(b.starts??0)-(a.starts??0)||b.minutes-a.minutes)[0]??null,a=top(pool,t,1,inc),low=top(pool,t,.8,inc),high=top(pool,t,1.2,inc),bench=inc?tacticalFit(inc,t,ix,1,inc):null;out.clubs[id]={eligible:a.length,incumbent:inc?{id:inc.id,name:inc.name,role:inc.role,minutes:inc.minutes,starts:inc.starts,basis:'most starts among observed exact role first, then registered role; not a claim of preferred XI',roleEvidence:inc.roleEvidence,score:bench?.sufficient?bench.lower:null}:null,top:a.slice(0,5).map(r=>({id:r.id,name:r.name,score:r.fit.lower,upper:r.fit.upper,coverage:r.fit.coverage,upgrade:bench?.sufficient?r.fit.lower-bench.upper:null})),sensitivity:[jaccard(a.slice(0,5),low.slice(0,5)),jaccard(a.slice(0,5),high.slice(0,5))]};}
 out.overlap=jaccard(out.clubs['8718'].top,out.clubs['614'].top);out.sameOrder=out.clubs['8718'].top.length>1&&out.clubs['614'].top.length>1?out.clubs['8718'].top.map(r=>r.id).join(',')===out.clubs['614'].top.map(r=>r.id).join(','):null;
 results.push(out);
}
fs.writeFileSync(new URL('../docs/tactical-experiment-v75.json',import.meta.url),JSON.stringify({method:'Exploratory continuous axis-based tactical MCDM. Common external pool, calibrated Brazil A/B, Argentina, Peru, Chile; same budgets and ages; 900 min, verified ESPN own denominator, local role peer percentiles n>=15; league-adjusted production where supported; fixed unit base plus observed club need and verified incumbent weakness when available; incomplete metrics bounds, essential metrics, >=70% evidence. No claim of predictive superiority.',results},null,2)+'\n');
console.log(JSON.stringify(results.filter(r=>r.budget===3000000).map(r=>({role:r.role,pool:r.pool,sufficient:Object.fromEntries(Object.entries(r.clubs).map(([k,v])=>[k,v.eligible])),same:r.sameOrder,overlap:r.overlap})),null,2));
