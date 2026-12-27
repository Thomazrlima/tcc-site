/** Reduced-input H1 forecast. V98 and V124 take priority. No inferred market observations. */
import {projectionIndex as previousIndex,projectionFor as previousFor} from './research-projection-v124.mjs';
const supported=new Set(['ARG','BRA1','BRA2','BRA3','CLPD','COL1','ECU1','MEX1','PER1','URU1']);
const tmId=u=>{try{const x=new URL(u);if(x.protocol!=='https:'||!/^([a-z0-9-]+\.)*transfermarkt\.(com|com\.br|co|de|co\.uk|pt|es|com\.ar|com\.mx)$/i.test(x.hostname))return null;return x.pathname.match(/(?:^|\/)spieler\/(\d+)(?:\/|$)/)?.[1]??null;}catch{return null}};
export function reducedIndex(...payloads){
 const map=new Map(),duplicates=new Set(),ids=new Map();
 for(const data of payloads){
  if(data?.status!=='research_only_not_operational'||!Array.isArray(data.players)||data.n!==data.players.length)continue;
  for(const x of data.players){
   if(!x||x.method!=='H1-2027-reduced-market-age-partial-pooling'||x.isMulti!==false||x.originYear!==2026||x.targetCutoff!=='2027-06-30'||!supported.has(x.league)||!/^\d+$/.test(x.id)||x.id!==x.tmId||tmId(x.sourceUrl)!==x.id||!Number.isInteger(x.age)||x.age<15||x.age>48)continue;
   if(!/^2026-\d{2}-\d{2}$/.test(x.priorMarketDate)||x.priorMarketDate>'2026-12-27'||!Number.isFinite(Date.parse(x.priorMarketDate))||new Date(x.priorMarketDate).toISOString().slice(0,10)!==x.priorMarketDate)continue;
   if(![x.priorMarketEUR,x.forecastMedianEUR,x.lower90EUR,x.upper90EUR].every(v=>Number.isFinite(v)&&v>0)||x.lower90EUR>x.forecastMedianEUR||x.forecastMedianEUR>x.upper90EUR)continue;
   const k=x.id+'|'+x.league;if(ids.has(x.id))duplicates.add(x.id);ids.set(x.id,k);map.set(k,x);
  }
 }
 for(const [k,x] of map)if(duplicates.has(x.id))map.delete(k);
 return map;
}
export function projectionIndex(v98,v124,...reduced){const idx=previousIndex(v98,v124);idx.reduced=reducedIndex(...reduced);
 const prior=new Set([...idx.original.values(),...idx.fallback.values()].map(x=>String(x.id)));for(const [k,x]of idx.reduced)if(prior.has(x.id))idx.reduced.delete(k);return idx;}
export function projectionFor(idx,row,year,ref){
 const prior=previousFor(idx,row,year,ref);if(prior)return prior;
 if(Number(year)!==2026||!ref||ref.carriedForward||row?.id==null||!idx.reduced)return null;
 const id=String(row.id),x=idx.reduced.get(id+'|'+row.league);if(!x||ref.date!==x.priorMarketDate||ref.value!==x.priorMarketEUR)return null;
 const refId=tmId(ref.sourceUrl);if(ref.sourceUrl&&refId!==id||row.canonicalTmId&&String(row.canonicalTmId)!==id||row.transfermarktId&&String(row.transfermarktId)!==id)return null;
 return {...x,changePct:100*(x.forecastMedianEUR/x.priorMarketEUR-1)};
}
