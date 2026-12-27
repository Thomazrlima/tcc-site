// Price reference follows selected club season, never a stale preference.
export const marketBasis=year=>Number(year)===2026?'latest':Number(year)===2025?'historical':'unsupported';
export function marketRecord(row,year,index={}){
 const mode=marketBasis(year);
 const x=mode==='latest'?index[String(row.id)]:mode==='historical'?{value:row.value,date:row.valuationDate}:null;
 return x&&Number.isFinite(x.value)&&x.value>0&&String(x.date||'').startsWith(String(year))?x:null;
}
export function filterByMarketYear(rows,year,budget,index={}){
 return rows.flatMap(r=>{const x=marketRecord(r,year,index);return x&&Number.isFinite(budget)&&x.value<=budget?[{...r,latestBudget:Number(year)===2026?x:null,marketReference:x}]:[]});
}
