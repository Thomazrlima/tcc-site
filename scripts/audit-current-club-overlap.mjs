import fs from 'node:fs';
import {filterByMarketYear} from '../dist/market-period.mjs';
import {calibrationIndex,adjustedOrder} from '../dist/league-calibration.mjs';
import {selectTeamStyle} from '../dist/club-fit.mjs';
const get=n=>JSON.parse(fs.readFileSync(new URL('../dist/'+n+'.json',import.meta.url)));
const rows=get('current-players-2026').players,index=get('current-market-index').players;
for(const r of rows)if(r.marketReference){const m=index[r.id];if(!m||m.date<r.marketReference.date)index[r.id]=r.marketReference}
const profiles={...get('team-style').profiles,...get('espn-team-style-2026').profiles},cal=calibrationIndex(rows,get('league-calibration').tcc);
const usable=r=>r.goals!=null&&r.assists!=null&&r.shots>=10;
const out=[];
for (const role of ['Centre-Forward','Left Winger','Right Winger','Attacking Midfield'])for(const cap of [300000,1000000,3000000,5000000,10000000,30000000]) {
 const pool=adjustedOrder(filterByMarketYear(rows.filter(r=>r.role===role&&r.minutes>=900&&r.age>=18&&r.age<=29),2026,cap,index),cal,[55,35,10]);
 const eligible=pool.filter(usable);
 const context=(id)=>{const t=selectTeamStyle(profiles,id,2026)||selectTeamStyle(profiles,id,2025);const scarcity=t.metrics.bigChances?.percentile??t.metrics.shots?.percentile;const focus=scarcity<50?'conversion':'production';const r=eligible.map(p=>({id:p.id,name:p.name,metric:focus==='conversion'?p.goals/p.shots:90*(p.goals+p.assists)/p.minutes,goals:p.goals,assists:p.assists,shots:p.shots,minutes:p.minutes,score:p.calibrated?.score??null})).sort((a,b)=>b.metric-a.metric||(b.score??-1)-(a.score??-1)||b.minutes-a.minutes);return {club:id,year:t.season,focus,top:r.slice(0,5)}};
 const sport=context('8718'),flamengo=context('614'),boca=context('189');
 const a=sport.top.map(x=>x.id),b=flamengo.top.map(x=>x.id);
 out.push({role,cap,pool:pool.length,eligible:eligible.length,intersection:a.filter(x=>b.includes(x)).length,jaccard:a.length+b.length? a.filter(x=>b.includes(x)).length/new Set([...a,...b]).size:null,sameOrder:JSON.stringify(a)===JSON.stringify(b),sport,flamengo,boca});
}
fs.writeFileSync(new URL('../docs/current-club-overlap-v51.json',import.meta.url),JSON.stringify({method:'Common complete-evidence cohort; same budget/age/minutes, clubs differentiated by observed primary requirement. No price leakage and no forced divergence. Descriptive ranking only, not predictive validation.',results:out},null,2)+'\n');
console.table(out.map(({role,cap,pool,eligible,jaccard,sameOrder})=>({role,cap,pool,eligible,jaccard,sameOrder})));
