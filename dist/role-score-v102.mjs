/** Explorable candidate model. Distinct role models and target team style; not validated hiring success.
 * New ESPN fields derived from exact-scope source observations. Missing is not zero.
 * Score = weighted conservative local-peer percentiles, optionally context gap penalty.
 */
import {coherentDisplayRecord,currentMicro} from './current-observations.mjs';
const fin=Number.isFinite,clip=x=>Math.max(0,Math.min(1,x)),avg=a=>a.length?a.reduce((s,v)=>s+v,0)/a.length:null;
export const opta={BRA1:84.6,ARG:83.4,MEX1:80.8,COL1:80.4,ECU1:80.3,CLPD:79,URU1:77.9,PER1:76.4,BOL1:75.7,BRA2:72.4,BRA3:63,BRA4:54};
export const groups={
 CF:{finish:[3,['conversion','shotAccuracy']],presence:[2,['goals90','shotsOn90','boxTouches']],create:[1.4,['assists90','shotAssists','through90']],contact:[1.4,['duelSuccess','headedGoals90']],link:[1.2,['passes90','nonLongAccuracy']]},
 SS:{finish:[2,['goals90','conversion','shotAccuracy']],create:[2.6,['assists90','shotAssists','through90']],progress:[1.8,['progressiveCarries','boxTouches']],contact:[.9,['duelSuccess','headedGoals90']],link:[1.7,['passes90','nonLongAccuracy']]},
 W:{finish:[1.8,['goals90','conversion','shotAccuracy']],create:[2.2,['assists90','shotAssists','through90']],progress:[2.2,['progressiveCarries','boxTouches']],cross:[1.5,['crossAccuracy','crosses']],link:[1.1,['nonLongAccuracy']],press:[1.2,['recoveries','duelSuccess']]},
 AM:{create:[3,['assists90','shotAssists','through90','bigChancesCreated']],progress:[2,['progressiveCarries','boxTouches']],link:[1.8,['passes90','nonLongAccuracy']],finish:[1.6,['goals90','shotAccuracy']],press:[1.1,['recoveries','duelSuccess']]},
 CM:{link:[2.5,['passes90','nonLongAccuracy']],create:[2,['assists90','shotAssists','through90']],switch:[1.4,['longAccuracy','longBalls90']],progress:[1.6,['progressiveCarries']],press:[2,['recoveries','duelSuccess','tackleAccuracy']]},
 DM:{press:[3,['recoveries','interceptions','duelSuccess','tackleAccuracy']],link:[2.2,['passes90','nonLongAccuracy']],switch:[2,['longAccuracy','longBalls90']],progress:[1.2,['progressiveCarries','through90']],boxDefense:[1.6,['blocks','clearances']]},
 CB:{boxDefense:[3,['interceptions','blocks','clearances']],press:[2.4,['duelSuccess','tackleAccuracy','recoveries']],switch:[1.8,['longAccuracy','longBalls90']],link:[1.8,['passes90','nonLongAccuracy']]},
 FB:{press:[2.4,['duelSuccess','tackleAccuracy','recoveries','interceptions']],cross:[2.2,['crossAccuracy','crosses','shotAssists']],progress:[1.9,['progressiveCarries','through90']],link:[1.7,['passes90','nonLongAccuracy']],switch:[.8,['longAccuracy']]},
 GK:{prevent:[6,['savePct']],keepBuild:[2.5,['passCompletion','longAccuracy']],keepActivity:[1.5,['claims90','smothers90']]}
};
const essentials={CF:['goals90','conversion'],SS:['goals90','shotAssists'],W:['shotAssists','progressiveCarries'],AM:['shotAssists','passCompletion'],CM:['passCompletion','recoveries'],DM:['duelSuccess','recoveries'],CB:['duelSuccess','clearances'],FB:['duelSuccess','passCompletion'],GK:['savePct','passCompletion']};
export function roleClass(r){switch(r){case 'Centre-Forward':return 'CF';case 'Second Striker':return 'SS';case 'Right Winger':case 'Left Winger':case 'Right Midfield':case 'Left Midfield':return 'W';case 'Attacking Midfield':return 'AM';case 'Central Midfield':return 'CM';case 'Defensive Midfield':return 'DM';case 'Centre-Back':return 'CB';case 'Left-Back':case 'Right-Back':return 'FB';case 'Goalkeeper':return 'GK';default:return null}}
const key=r=>r.league+'|'+r.id;
const ratio=(a,b,min=1)=>fin(a)&&fin(b)&&b>=min&&a>=0&&a<=b?100*a/b:null;
const rate=(a,k)=>fin(a[k])&&fin(a.minutes)&&a.minutes>0?90*a[k]/a.minutes:null;
const pct=(v,x)=>100*(v.filter(z=>z<x).length+.5*v.filter(z=>z===x).length)/v.length;
export function buildRoleIndex(rows,obs,extra={}){
 const raw=new Map(),peers=new Map();
 for(const r of rows){
  const d=coherentDisplayRecord(r),role=roleClass(r.role);if(!role||!d.valid||d.minutes<300||r.clubIds?.length!==1)continue;
  const k=r.clubIds[0]+'|2026|'+r.league+'|'+r.id;
  const e=extra[k],q=obs[k],a=d.displayScope?r.espnAlternate:q;
  // Same player/club/phase, same ESPN events/exposure. Never borrow different source's minutes.
  const same=e&&a&&e.minutes===a.minutes&&e.games===a.games&&e.espnId===String(a.espnId??q?.espnId)&&a.goals===d.goals&&a.assists===d.assists;
  const s=same?{...e.stats,minutes:e.minutes}:null;
  const micro=m=>currentMicro(r,m,obs);
  const v={goals90:fin(d.goals)?90*d.goals/d.minutes:null,assists90:fin(d.assists)?90*d.assists/d.minutes:null};
  if(s){Object.assign(v,{
   conversion:ratio(s.goals,s.shots,10),shotAccuracy:ratio(s.shotsOnTarget,s.shots,10),shotsOn90:rate(s,'shotsOnTarget'),
   passes90:rate(s,'passes'),passCompletion:ratio(s.accuratePasses,s.passes,50),nonLongAccuracy:ratio(s.accurateNonLongPasses,s.nonLongPasses,50),
   longAccuracy:ratio(s.accurateLongBalls,s.longBalls,15),longBalls90:rate(s,'longBalls'),through90:rate(s,'throughBalls'),
   duelSuccess:ratio(s.duelsWon,s.duels,20),tackleAccuracy:ratio(s.tacklesWon,s.tacklesAttempted,15),headedGoals90:rate(s,'headedGoals'),
   claims90:rate(s,'crossesCaught'),smothers90:rate(s,'smothers')});
   for(const [dst,src] of Object.entries({boxTouches:'touchesInOppBox',shotAssists:'shotAssists',bigChancesCreated:'bigChancesCreated',progressiveCarries:'progressiveCarries',recoveries:'recoveries',interceptions:'interceptions',blocks:'blocks',clearances:'clearances',crosses:'crosses'}))v[dst]=micro(src);
   v.crossAccuracy=a?.crosses>=10?micro('crossAccuracy'):null;
  }
  // Goalkeepers only, denominator reliability. Claims/smother volume remains explicitly an activity proxy, not true cross-stopping efficiency.
  if(role==='GK'){
   const g=r.keeper2026;
   v.savePct=g?.valid&&fin(g.saves)&&fin(g.goalsConceded)&&g.saves+g.goalsConceded>=30?ratio(g.saves,g.saves+g.goalsConceded,30):a&&fin(a.saves)&&fin(a.goalsConceded)&&a.saves+a.goalsConceded>=30?ratio(a.saves,a.saves+a.goalsConceded,30):null;
   if(!fin(v.passCompletion))v.passCompletion=g?.valid?ratio(g.accuratePasses,g.passes,50):null;
  }
  const keys=[r.league+'|'+role,r.league+'|'+r.macro],item={r,d,role,v,keys};raw.set(key(r),item);
  if(d.minutes>=900)for(const p of keys){if(!peers.has(p))peers.set(p,[]);peers.get(p).push(item)}
 }
 const allMetrics=[...new Set(Object.values(groups).flatMap(a=>Object.values(a).flatMap(x=>x[1])).concat('passCompletion'))];
 const ref=new Map([...peers].map(([k,rs])=>[k,Object.fromEntries(allMetrics.map(m=>[m,rs.map(x=>x.v[m]).filter(fin)]))]));
 for(const it of raw.values()){
  const scores={},min=it.role==='GK'?8:15;
  for(const m of allMetrics){const a=ref.get(it.keys[0])?.[m]||[],b=ref.get(it.keys[1])?.[m]||[],good=p=>p.length>=min&&Math.max(...p)>Math.min(...p),pool=good(a)?a:good(b)?b:null;
   if(fin(it.v[m])&&pool){const p=pct(pool,it.v[m]);scores[m]={value:it.v[m],p,peers:pool.length,basis:pool===a?'role':'macro'};}}
  it.scores=scores;
 }
 return {raw,rows,obs,extra};
}
export function needFor(team){
 const c=k=>fin(team?.metrics?.[k]?.percentile)?team.metrics[k].percentile/100:null;
 const poss=c('possession'),acc=c('passAccuracy'),shots=c('shots'),against=c('shotsAgainst'),finishing=c('finishing'),big=c('bigChances'),cross=c('crosses'),long=c('longBalls'),recover=c('recoveries'),duel=c('duelsWon');
 if([poss,acc,shots,against,finishing].some(v=>v==null))return null;
 const supply=avg([shots,big].filter(fin)),direct=avg([cross,long].filter(fin)),control=(poss+acc)/2,press=avg([1-poss,against,recover,duel].filter(fin));
 return {finish:(1-supply+1-finishing)/2,presence:supply,create:1-supply,contact:direct,link:control,progress:1-control,cross:cross,switch:long,press,boxDefense:(against+1-poss)/2,prevent:against,keepBuild:avg([control,long].filter(fin)),keepActivity:direct}
}
export function scoreRole(item,team,inc=null,{lambda=2,leagueLambda=.5,minCoverage=.7,minimumMinutes=900}={}){
 if(!item||!team||item.d.minutes<minimumMinutes||!opta[item.r.league]||!opta[team.league])return null;
 const profile=groups[item.role],needs=needFor(team);if(!profile||!needs)return null;
 const entries=Object.entries(profile).map(([axis,[base,ms]])=>{
  const observed=ms.map(m=>inc?.scores?.[m]?.p).filter(fin),deficit=observed.length>=Math.ceil(ms.length*.7)?Math.max(0,(50-avg(observed))/50):null;
  return {axis,base,metrics:ms,need:needs[axis],incDeficit:deficit,weight:base*(1+lambda*(needs[axis]??0))*(1+lambda/2*(deficit??0))};
 });
 const total=entries.reduce((s,x)=>s+x.weight,0);let coverage=0,lower=0;
 const details=[];for(const x of entries)for(const m of x.metrics){const w=x.weight/total/x.metrics.length,p=item.scores[m]?.p;coverage+=fin(p)?w:0;
 // Exposure shrinkage in 450–899 minute pilot; standard score at >=900. Data uncertainty does not become a fabricated zero.
 const pAdj=fin(p)&&item.d.minutes<900?50+(p-50)*(item.d.minutes/900):p;
 if(fin(pAdj))lower+=w*pAdj;details.push({metric:m,axis:x.axis,weight:w,p:pAdj,raw:item.scores[m]?.value??null,peerCount:item.scores[m]?.peers??null});}
 const factor=Math.min(1,opta[item.r.league]/opta[team.league])**leagueLambda;
 const sufficient=coverage>=minCoverage&&essentials[item.role].every(m=>fin(item.scores[m]?.p));
 return {sufficient,score:sufficient?lower*factor:null,lower:lower*factor,coverage,unadjusted:lower,upper:Math.min(100,lower+100*(1-coverage))*factor,leagueFactor:factor,axes:entries.map(x=>({...x,weight:x.weight/total})),details,role:item.role};
}

export const SCORE_PARAMETERS={lambda:2,leagueLambda:.5,minCoverage:.7,minimumMinutes:300};
export function scoreForClub(index,r,team,incumbent=null,parameters=SCORE_PARAMETERS){
 const item=index?.raw?.get(key(r)); const inc=incumbent&&key(incumbent)!==key(r)?index.raw.get(key(incumbent)):null;const result=scoreRole(item,team,inc,parameters);
 if(!result)return null;return {...result,clubId:team.clubId,season:team.season,rows:result.details.map(x=>({...x,basis:'local_role'})),incumbent:inc?{id:inc.r.id,role:inc.r.role}:null};
}
export function generalScore(index,r,teams,incumbentFor,params=SCORE_PARAMETERS){
 const byLeague=new Map();for(const t of teams){if(t.season!==2026)continue;const f=scoreForClub(index,r,t,incumbentFor?.(t,r.role),params);if(!f?.sufficient)continue;if(!byLeague.has(t.league))byLeague.set(t.league,[]);byLeague.get(t.league).push(f);}
 if(byLeague.size<2)return null;const a=[...byLeague].map(([league,rs])=>({league,clubs:rs.length,score:avg(rs.map(x=>x.score)),coverage:avg(rs.map(x=>x.coverage))}));return {score:avg(a.map(x=>x.score)),coverage:avg(a.map(x=>x.coverage)),clubs:a.reduce((s,x)=>s+x.clubs,0),leagues:a,role:roleClass(r.role)};
}
