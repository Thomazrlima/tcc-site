// Exploratory, not deployed scoring: use only coherent current ESPN or matched CBF observations.
// No tune on 2026. Test the existing documented clubWeights model with richer current data,
 // compare external common pool under fixed budget/position filters.
import fs from 'node:fs';
import {coherentDisplayRecord,currentMicro} from '../dist/current-observations.mjs';
import {filterByMarketYear} from '../dist/market-period.mjs';
import {calibrationIndex} from '../dist/league-calibration.mjs';
import {selectTeamStyle,playerClubFit,sortClubFit,distinctClubCandidates} from '../dist/club-fit.mjs';
const get=n=>JSON.parse(fs.readFileSync(new URL('../dist/'+n+'.json',import.meta.url)));
const original=get('current-players-2026').players,verified=get('espn-observations-2026-verified'),market=get('current-market-index').players,styles={...get('team-style').profiles,...get('espn-team-style-2026').profiles};
const rows=original.map(r=>({...coherentDisplayRecord(r),scores:null,fit:null}));
for(const r of rows)if(r.marketReference&&(!market[r.id]||market[r.id].date<r.marketReference.date))market[r.id]=r.marketReference;
const keys=['conversion','shots','shotsOn','shotAccuracy','passes','passCompletion','keyPasses','dribbleAttempts','dribbles','dribbleSuccess','duels','duelsWon','duelSuccess','foulsDrawn','tackles','interceptions','blocks','foulsCommitted','saves','savePct'];
const peers=new Map();
for(const r of rows){let group=r.league+'|'+r.macro;if(!r.macro||r.minutes<900)continue;let vals={goals:Number.isFinite(r.goals)?90*r.goals/r.minutes:null,assists:Number.isFinite(r.assists)?90*r.assists/r.minutes:null,starts:Number.isFinite(r.starts)&&r.games>0?r.starts/r.games:null};for(const k of keys)vals[k]=currentMicro(r,k,verified);r.rawMetrics=vals;(peers.get(group)??peers.set(group,[]).get(group)).push(r);}
const records=new Map();
for(const [k,group]of peers)for(const r of group){const m={};for(const key of Object.keys(r.rawMetrics)){const v=r.rawMetrics[key],values=group.map(a=>a.rawMetrics[key]).filter(Number.isFinite);if(Number.isFinite(v)&&values.length>=15)m[key]={value:v,percentile:100*(values.filter(x=>x<v).length+.5*values.filter(x=>x===v).length)/values.length,peers:values.length}}
 r.scores=['assists','goals','starts'].map(k=>m[k]?.percentile??null);records.set(r.league+'|'+r.id,{metrics:m});}
const cal=calibrationIndex(rows,get('league-calibration').tcc);
const clubs=['8718','614','189'],q=['Centre-Forward','Left Winger','Right Winger','Central Midfield','Defensive Midfield','Centre-Back','Goalkeeper'];const reports=[];
for(const role of q)for(const budget of [300000,1000000,3000000,10000000]){
 const pool=filterByMarketYear(rows.filter(r=>r.role===role&&r.minutes>=900&&r.age>=18&&r.age<=29&&!r.clubIds.some(c=>clubs.includes(String(c)))),2026,budget,market),contexts={};
 for(const c of clubs){const t=selectTeamStyle(styles,c,2026);if(!t){contexts[c]={missingTeam:true};continue}const all=distinctClubCandidates(pool.map(r=>({...r,clubFit:playerClubFit(r,t,records.get(r.league+'|'+r.id),role,cal.get(r.league+'|'+r.id)??null)})).sort(sortClubFit));contexts[c]={sufficient:all.filter(r=>r.clubFit?.sufficient).length,top:all.slice(0,10).map(r=>({id:r.id,name:r.name,coverage:r.clubFit?.coverage??0,lower:r.clubFit?.lower??null,upper:r.clubFit?.upper??null,sufficient:r.clubFit?.sufficient??false}))}}
 reports.push({role,budget,pool:pool.length,contexts});
}
fs.writeFileSync(new URL('../docs/micro-context-experiment-v63.json',import.meta.url),JSON.stringify({method:'Exploratory current context; existing clubWeights, coherent observations, within-league macro peer percentiles (>=15), intervals for missing metrics, external pool same in all three contexts; no model promotion or tuning from this test.',reports},null,2)+'\n');
for(const r of reports.filter(r=>r.role==='Centre-Forward'))console.log(r.budget,r.pool,Object.entries(r.contexts).map(([k,v])=>[k,v.sufficient,v.top?.slice(0,3).map(x=>[x.name,Math.round(x.coverage*100),x.sufficient])]));
