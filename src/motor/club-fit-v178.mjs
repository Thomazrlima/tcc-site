// Exploratory recruitment prioritisation, NOT a prediction of tactical success.
// Same fixed planned metric weights within a club/role query. Unknowns yield bounds, never zero-imputed.
export const metricLabels={savePct:'Taxa de defesas',goals:'Gols /90',assists:'Assistências /90',starts:'Titularidade',conversion:'Conversão de chutes não bloqueados',shots:'Finalizações não bloqueadas /90',passes:'Passes tentados /90',passCompletion:'Acerto de passes',keyPasses:'Passes-chave /90',dribbles:'Dribles certos /90',dribbleSuccess:'Acerto de dribles',shotAccuracy:'Precisão das finalizações (%)',shotsOn:'Chutes no alvo /90',dribbleAttempts:'Dribles tentados /90',duels:'Duelos disputados /90',foulsDrawn:'Faltas sofridas /90',foulsCommitted:'Faltas cometidas /90',blocks:'Bloqueios /90',dribbledPast:'Dribles sofridos /90',duelsWon:'Duelos ganhos /90',duelSuccess:'Duelos ganhos (%)',tackles:'Desarmes /90',interceptions:'Interceptações /90'};
export function selectTeamStyle(profiles,club,season){
 const a=Object.values(profiles||{}).filter(p=>p.clubId===String(club)&&p.season===Number(season)).sort((a,b)=>b.matches-a.matches||a.league.localeCompare(b.league));
 return a.length===1?a[0]:null; // Never silently blend divisions.
}
export function clubWeights(p,role){
 if(!p)return null;
 const metrics=p.metrics,pc=k=>metrics[k]?.percentile;
 const need=['possession','shots','finishing','shotsAgainst','passAccuracy'].map(pc);
 if(!need.every(Number.isFinite))return null;
 const [pos,shot,conv,against,accuracy]=need.map(x=>x/100);
 const scarcity=1-shot, finishNeed=1-conv, control=(pos+accuracy)/2, pressure=(1-pos+against)/2;
 let w;
 if(role==='Goalkeeper'){w={savePct:42+35*against+12*(1-pos),passCompletion:25+25*control}}else if(role==='Centre-Forward'||role==='Second Striker'){
  w={conversion:18+27*scarcity+12*finishNeed,goals:16+10*finishNeed,shots:7+10*shot,shotAccuracy:6+7*finishNeed,assists:5,passCompletion:7+8*control,passes:3+5*control,duelSuccess:8+12*pressure,starts:8};
 }else if(/Winger|Left Midfield|Right Midfield/.test(role)){
  w={conversion:12+21*scarcity+9*finishNeed,goals:11+8*finishNeed,assists:11+9*scarcity,keyPasses:8+9*control,dribbles:6+8*scarcity,dribbleAttempts:3+4*scarcity,dribbleSuccess:3+4*scarcity,passCompletion:7+7*control,passes:4+8*control,duelSuccess:6+10*pressure,starts:6};
 }else if(/Attacking Midfield|Central Midfield/.test(role)){
  w={assists:13+13*scarcity,keyPasses:13+10*control,dribbleAttempts:3+6*scarcity,passes:10+13*control,passCompletion:12+12*control,duelSuccess:10+10*pressure,interceptions:6+10*pressure,goals:5+6*finishNeed,starts:7};
 }else if(/Defensive Midfield|Back/.test(role)){
  w={duelSuccess:16+14*pressure,tackles:12+16*pressure,interceptions:12+15*pressure,passCompletion:11+13*control,passes:8+12*control,duelsWon:8+8*pressure,starts:8};
 }else return null;
 const sum=Object.values(w).reduce((a,b)=>a+b,0);return Object.fromEntries(Object.entries(w).map(([k,v])=>[k,v/sum]));
}
export function playerClubFit(r,team,record,role=r?.role,calibration=undefined){
 const w=clubWeights(team,role);if(!r||!w||!r.valid)return null;
 const basic={assists:r.scores?.[0],goals:r.scores?.[1],starts:r.scores?.[2]};
 const rows=Object.entries(w).map(([key,weight])=>{const m=record?.metrics?.[key],cross=calibration!==undefined&&['goals','assists'].includes(key),p=cross?calibration?.points?.[key==='goals'?1:0]:basic[key]??m?.percentile;return {key,weight,basis:cross?'liga-calibrada':'liga-local',percentile:Number.isFinite(p)?p:null,value:cross?(calibration?.[key==='goals'?'g':'a']??null):m?.value??(key==='goals'&&r.minutes>0?r.goals*90/r.minutes:key==='assists'&&r.minutes>0?r.assists*90/r.minutes:key==='starts'&&r.games>0?r.starts/r.games*100:null),minutes:m?.minutes??r.minutes,denominator:m?.denominator,numerator:m?.numerator,peers:cross?calibration?.peerCount:m?.peers??r.peers}});
 const coverage=rows.reduce((a,x)=>a+(x.percentile==null?0:x.weight),0),lower=rows.reduce((a,x)=>a+(x.percentile==null?0:x.weight*x.percentile),0),upper=Math.min(100,lower+100*(1-coverage));
 // A scarce-chance forward needs confirmed conversion. For other roles require their main evidence.
 const essential=role==='Goalkeeper'?['savePct','passCompletion']:role==='Centre-Forward'||role==='Second Striker'||/Winger|Left Midfield|Right Midfield/.test(role)?['conversion']: /Defensive Midfield|Back/.test(role)?['duelSuccess','passCompletion']:['passes','passCompletion'];
 const sufficient=coverage>=.70&&essential.every(k=>rows.some(x=>x.key===k&&x.percentile!=null));
 return {rows,coverage,lower,upper,sufficient,clubId:team.clubId,league:team.league,season:team.season,role};
}
export function sortClubFit(a,b){
 const x=a.clubFit,y=b.clubFit;
 return Number(!!y?.sufficient)-Number(!!x?.sufficient)||((y?.lower??-1)-(x?.lower??-1))||((y?.coverage??-1)-(x?.coverage??-1))||(b.fit??-1)-(a.fit??-1)||(b.minutes??-1)-(a.minutes??-1);
}

// Preserve the record with strongest evidence for the requested club and role; never sum leagues.
export function distinctClubCandidates(rows){const seen=new Set();return rows.filter(r=>!seen.has(String(r.id))&&seen.add(String(r.id)))}
