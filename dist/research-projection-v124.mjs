// Research-only market-history fallback, separate from the sporting score and price filter.
// V98 exact supported predictions retain priority.
import {projectionIndex as v98Index,projectionFor as v98For} from './research-projection-v98.mjs';
const supported=new Set(['ARG','BRA1','BRA2','CLPD','MEX1','PER1','COL1','URU1']);
export function fallbackIndex(payload){
 if(payload?.status!=='research_only_not_operational')return new Map();
 const m=new Map(),duplicates=new Set(),ids=new Set();
 for(const r of payload.players||[]){
  if(r.method!=='V122-H1-market-only-exploratory'||!supported.has(r.league)||r.originYear!==2026||r.targetCutoff!=='2027-06-30'||!/^\d+$/.test(String(r.id))||!/^2026-\d\d-\d\d$/.test(r.priorMarketDate)||r.priorMarketDate>'2026-12-27'||
    ![r.priorMarketEUR,r.forecastMedianEUR,r.lower90EUR,r.upper90EUR].every(n=>Number.isFinite(n)&&n>0)||r.lower90EUR>r.forecastMedianEUR||r.forecastMedianEUR>r.upper90EUR||r.evidence!=='exact current provider ID/DOB and TM DOB; exact last dated market anchor')continue;
  const id=String(r.id);const source=r.sourceId;
  if(source!==undefined&&(!/^cbf:\d+$/.test(source)||r.league!=='BRA2'||!['375025|cbf:338506','977463|cbf:540989'].includes(id+'|'+source)))continue;
  const key=(source||id)+'|'+r.league;
  if(ids.has(id)){duplicates.add(id);continue;}ids.add(id);m.set(key,r);
 }
 for(const [k,x] of m)if(duplicates.has(String(x.id)))m.delete(k);
 return m;
}
export function projectionIndex(oldPayload,newPayload){
 const original=v98Index(oldPayload),fallback=fallbackIndex(newPayload),existingIds=new Set([...original.values()].map(r=>String(r.id)));
 for(const [k,r] of fallback)if(existingIds.has(String(r.id)))fallback.delete(k);
 return {original,fallback};
}
export function projectionFor(index,row,year,reference){
 const original=v98For(index.original,row,year,reference);
 if(original)return original;
 if(Number(year)!==2026||!reference||reference.carriedForward)return null;
 const x=index.fallback.get(String(row?.id)+'|'+row?.league);
 if(!x||x.priorMarketDate!==reference.date||x.priorMarketEUR!==reference.value)return null;
 return {...x,changePct:100*(x.forecastMedianEUR/x.priorMarketEUR-1)};
}
