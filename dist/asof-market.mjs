// Reference valuation for counselling/scouting, not a replacement of the academic target.
// An evaluation is a dated observation, not a transfer fee or a newly imputed price.
export const MARKET_DATA_CUTOFF='2026-12-27';
export function marketCutoff(year){
 const y=Number(year);
 return Number.isInteger(y)&&y>=2020&&y<=2026?(y===2026?MARKET_DATA_CUTOFF:y+'-12-31'):null;
}
export function asOfMarket(year,observations=[]){
 const cutoff=marketCutoff(year);if(!cutoff)return null;
 const valid=observations.filter(x=>x&&(x.conflict===true||Number.isFinite(x.value)&&x.value>0)&&/^\d{4}-\d\d-\d\d$/.test(x.date||'')&&x.date<=cutoff).sort((a,b)=>b.date.localeCompare(a.date));
 if(!valid.length)return null;
 const newest=valid[0].date,peer=valid.filter(x=>x.date===newest);
 // A conflict at the newest date is unresolved, not permission to use an arbitrary source.
 if(peer.some(x=>x.conflict)||new Set(peer.map(x=>x.value)).size!==1)return null;
 const best=peer.find(x=>x.sourceUrl)||peer.find(x=>x.source)||peer[0];
 return {...best,referenceYear:Number(year),carriedForward:!newest.startsWith(String(year)+'-')};
}
export function rowValuation(row){
 return {value:row?.value,date:row?.valuationDate,source:row?.valuationSource,conflict:row?.valuationConflict};
}
export function budgetReferenceEligible(v,year){return !!v&&Number(v.date.slice(0,4))>=Number(year)-1;}
export function marketReferenceLabel(v){
 return !v?'Sem avaliação registrada':v.carriedForward?'Última avaliação · '+v.date.slice(0,4):'Avaliação de '+v.date.slice(0,4);
}
