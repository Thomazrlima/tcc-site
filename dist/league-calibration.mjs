// Translation on smoothed observed rates, not a universal quality or monetary coefficient.
export const ageBand=a=>!Number.isFinite(a)?null:a<=24?'15–24':a<=29?'25–29':a<=34?'30–34':'35+';
const pct=(vals,x)=>100*(vals.filter(v=>v<x).length+.5*vals.filter(v=>v===x).length)/vals.length;
export function calibratedRates(r,cal){
 const prior=cal?.prior?.[r.macro],g=cal?.goals?.[r.league]?.factor,a=cal?.assists?.[r.league]?.factor;
 if(!(r.valid&&r.minutes>=900&&r.days>=0&&r.days<=180&&prior&&Number.isFinite(g)&&Number.isFinite(a)&&Number.isFinite(r.goals)&&Number.isFinite(r.assists)))return null;
 return {g:90*(r.goals+5*prior.g)/(r.minutes+450)*g,a:90*(r.assists+5*prior.a)/(r.minutes+450)*a,starts:Number.isFinite(r.starts)&&Number.isFinite(r.games)&&r.games>0?r.starts/r.games:null,goalFactor:g,assistFactor:a,age:ageBand(r.age)}
}
export function calibrationIndex(rows,cal){
 const items=rows.map(r=>({r,m:calibratedRates(r,cal)})).filter(x=>x.m), groups=new Map(),ageGroups=new Map();
 for(const x of items){const k=x.r.macro,ak=k+'|'+x.m.age; if(!groups.has(k))groups.set(k,[]);groups.get(k).push(x.m);if(x.m.age){if(!ageGroups.has(ak))ageGroups.set(ak,[]);ageGroups.get(ak).push(x.m)}}
 const scores=new Map();
 for(const {r,m} of items){const group=groups.get(r.macro),age=ageGroups.get(r.macro+'|'+m.age)||[];
  if(group.length<30)continue;
  const starts=group.map(x=>x.starts).filter(Number.isFinite),points=[pct(group.map(x=>x.a),m.a),pct(group.map(x=>x.g),m.g),Number.isFinite(m.starts)&&starts.length>=30?pct(starts,m.starts):null];
  const ageGoal=age.length>=30?pct(age.map(x=>x.g),m.g):null;
  scores.set(r.league+'|'+r.id,{...m,points,peerCount:group.length,ageGroup:m.age,ageCount:age.length,ageGoal});
 }
 return scores;
}
export function adjustedOrder(rows,index,weights){const sum=weights.reduce((a,b)=>a+b,0);return rows.map(r=>{const e=index.get(r.league+'|'+r.id);return {...r,calibrated:e&&sum>0&&weights.every((w,i)=>w===0||Number.isFinite(e.points[i]))?{...e,score:weights.reduce((a,b,i)=>a+(b===0?0:b*e.points[i]),0)/sum}:null}}).sort((a,b)=>(b.calibrated?.score??-1)-(a.calibrated?.score??-1)||b.minutes-a.minutes)}
