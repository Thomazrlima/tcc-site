// Experimental domain-balanced ranking; not active in deployed application.
// Non-overlapping metrics per domain; complete-domain requirement and sensitivity.
// Each candidate's local percentiles are comparable only in same league/role/season.
import fs from 'node:fs';
import {playerClubFit,sortClubFit,selectTeamStyle} from '../dist/club-fit.mjs';
import {calibrationIndex} from '../dist/league-calibration.mjs';
const get=name=>JSON.parse(fs.readFileSync(new URL('../dist/'+name+'.json',import.meta.url)));
const players=get('data').players,styles=get('team-style').profiles,stats=get('player-style').records,calibration=calibrationIndex(players,get('league-calibration').tcc);
const domains={
 'Centre-Forward':{production:['goals'],efficiency:['conversion'],association:['passCompletion'],physical:['duelSuccess']},
 'Left Winger':{production:['goals','assists'],creation:['keyPasses'],progression:['dribbleSuccess'],retention:['passCompletion']},
 'Central Midfield':{creation:['keyPasses','assists'],retention:['passCompletion'],distribution:['passes'],defense:['interceptions']},
 'Defensive Midfield':{defense:['tackles','interceptions'],duels:['duelSuccess'],distribution:['passes'],retention:['passCompletion']},
 'Centre-Back':{defense:['tackles','interceptions'],duels:['duelSuccess'],distribution:['passCompletion']}
};
const drivers={production:(p,s)=>1-s,efficiency:(p,s)=>1-s,association:(p,s)=>p,physical:(p,s,a)=>a,creation:(p,s)=>1-s,progression:(p,s)=>1-p,retention:p=>p,distribution:p=>p,defense:(p,s,a)=>a,duels:(p,s,a)=>a};
const pct=(r,k)=>k==='goals'?r.scores?.[1]:k==='assists'?r.scores?.[0]:stats[r.league+'|'+r.id]?.metrics?.[k]?.percentile;
function experimental(r,team,role,beta=0){
 const defs=domains[role],m=team.metrics,ps=[m.possession?.percentile,m.shots?.percentile,m.shotsAgainst?.percentile];
 if(!defs||ps.some(x=>!Number.isFinite(x)))return null;
 const w=Object.entries(defs).map(([k,keys])=>{const v=keys.map(x=>pct(r,x)),complete=v.every(Number.isFinite),raw=1+beta*(2*drivers[k](...ps.map(x=>x/100))-1);return {domain:k,keys,complete,value:complete?v.reduce((a,b)=>a+b,0)/v.length:null,raw}});
 const sum=w.reduce((a,b)=>a+b.raw,0);for(const x of w)x.weight=x.raw/sum;
 const coverage=w.filter(x=>x.complete).reduce((a,b)=>a+b.weight,0),complete=w.every(x=>x.complete);
 return {score:complete?w.reduce((a,b)=>a+b.value*b.weight,0):null,coverage,complete,weights:w.map(({domain,weight})=>({domain,weight}))};
}
const id=['8718','614','189'],roles=['Centre-Forward','Left Winger','Central Midfield','Defensive Midfield','Centre-Back'],out=[];
const candidates=(team,role)=>players.filter(r=>r.valid&&r.league===team.league&&r.role===role&&r.minutes>=900&&r.age>=18&&r.age<=35&&!(r.clubIds||[]).includes(team.clubId)&&r.value>0);
const jacc=(a,b)=>{const aa=new Set(a),bb=new Set(b);return b.length||a.length?[...aa].filter(x=>bb.has(x)).length/new Set([...aa,...bb]).size:null};
for(const club of id){const team=selectTeamStyle(styles,club,2025);if(!team)continue;for(const role of roles){const pool=candidates(team,role),base=pool.map(r=>({r,x:experimental(r,team,role,0)})).filter(x=>x.x?.complete).sort((a,b)=>b.x.score-a.x.score),top=base.slice(0,10).map(x=>x.r.id),old=pool.map(r=>({...r,clubFit:playerClubFit(r,team,stats[r.league+'|'+r.id],role,calibration.get(r.league+'|'+r.id)??null)})).filter(r=>r.clubFit?.sufficient).sort(sortClubFit),otop=old.slice(0,10).map(r=>r.id);
const variations=[.25,.5].map(beta=>{const q=pool.map(r=>({r,x:experimental(r,team,role,beta)})).filter(x=>x.x?.complete).sort((a,b)=>b.x.score-a.x.score);return {beta,weights:q[0]?.x.weights,complete:q.length,top10:q.slice(0,10).map(z=>({id:z.r.id,name:z.r.name,score:z.x.score})),jaccard:jacc(top,q.slice(0,10).map(z=>z.r.id))}});
out.push({club,league:team.league,role,eligible:pool.length,oldSufficient:old.length,domainComplete:base.length,oldAgreement:jacc(top,otop),oldTop10:old.slice(0,10).map(r=>({id:r.id,name:r.name,lower:r.clubFit.lower,upper:r.clubFit.upper,coverage:r.clubFit.coverage})),teamProfile:Object.fromEntries(['possession','shots','shotsAgainst','passAccuracy'].map(k=>[k,team.metrics[k]?.percentile])),baselineTop10:base.slice(0,10).map(z=>({id:z.r.id,name:z.r.name,score:z.x.score})),variations})}}
fs.writeFileSync(new URL('../docs/audit-score-domains-2025.json',import.meta.url),JSON.stringify({scope:'Reprodução exploratória 2025, dentro da liga; não valida desfecho esportivo. Beta é sensibilidade, não peso recomendado. Exige todos os domínios observados.',out},null,2)+'\n');
console.table(out.map(x=>({club:x.club,role:x.role,eligible:x.eligible,old:x.oldSufficient,complete:x.domainComplete,oldAgreement:x.oldAgreement,beta25:x.variations[0].jaccard,beta50:x.variations[1].jaccard})))
