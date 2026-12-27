import fs from 'node:fs';
import {filterByMarketYear} from '../dist/market-period.mjs';
import {calibrationIndex} from '../dist/league-calibration.mjs';
import {selectTeamStyle} from '../dist/club-fit.mjs';
import {rankCurrentContext} from '../dist/current-context-rank.mjs';
const get=n=>JSON.parse(fs.readFileSync(new URL('../dist/'+n+'.json',import.meta.url)));
const rows=get('current-players-2026').players,market=get('current-market-index').players;
for(const r of rows){if(r.marketReference&&(!market[r.id]||market[r.id].date<r.marketReference.date))market[r.id]=r.marketReference}
const styles={...get('team-style').profiles,...get('espn-team-style-2026').profiles},cal=calibrationIndex(rows,get('league-calibration').tcc);
const clubs=['8718','614','189'],names={'8718':'Sport','614':'Flamengo','189':'Boca Juniors'};
const seats=['Centre-Forward','Left Winger','Right Winger','Central Midfield','Defensive Midfield','Centre-Back','Goalkeeper'],budgets=[300000,1000000,3000000,10000000];
const out=[];
for(const role of seats)for(const budget of budgets){
 const pool=filterByMarketYear(rows.filter(r=>r.role===role&&r.minutes>=900&&r.age>=18&&r.age<=29&&!r.clubIds.some(x=>clubs.includes(String(x)))),2026,budget,market);
 const result={role,budget,pool:pool.length,clubs:{}};
 for(const c of clubs){
  const team=selectTeamStyle(styles,c,2026);if(!team){result.clubs[c]={name:names[c],available:false};continue}
  const rank=rankCurrentContext(pool.map(r=>({...r})),cal,[55,35,10],team,role,'clubfit');
  result.clubs[c]={name:names[c],available:true,complete:rank.filter(r=>Number.isFinite(r.contextValue)).length,focus:rank[0]?.currentContext??null,top:rank.slice(0,10).map(r=>({id:r.id,name:r.name,score:r.contextValue,value:r.marketReference.value}))};
 }
 const sport=result.clubs['8718'],fla=result.clubs['614'];
 result.differentOrder=sport.available&&fla.available&&sport.complete>1&&fla.complete>1? sport.top.filter(r=>r.score!=null).map(r=>r.id).join(',')!==fla.top.filter(r=>r.score!=null).map(r=>r.id).join(','):null;
 const x=new Set(sport.top?.map(r=>r.id)||[]),y=new Set(fla.top?.map(r=>r.id)||[]);result.jaccard=x.size&&y.size?[...x].filter(id=>y.has(id)).length/new Set([...x,...y]).size:null;
 out.push(result);
}
fs.writeFileSync(new URL('../docs/current-external-pool-v61.json',import.meta.url),JSON.stringify({method:'Actual current production ranking module; external common pool excludes all three destination clubs, same budget and cutoffs; current club style only, no historical fallback; no causal validation.',results:out},null,2)+'\n');
console.log(out.filter(r=>r.role==='Centre-Forward').map(r=>({budget:r.budget,pool:r.pool,diff:r.differentOrder,jaccard:r.jaccard,sport:r.clubs['8718'].top?.slice(0,3).map(x=>x.name),fla:r.clubs['614'].top?.slice(0,3).map(x=>x.name)})));console.log('tested',out.length,'different',out.filter(r=>r.differentOrder===true).length,'same',out.filter(r=>r.differentOrder===false).length,'unverifiable',out.filter(r=>r.differentOrder===null).length);
