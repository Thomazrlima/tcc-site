/** Descending projected change in market appraisal (not realized transfer profit). */
export function rankProjectedProfit(rows,projection,reference){
 return rows.map((row,i)=>{const p=projection(row,reference(row));const d=p&&Number.isFinite(p.forecastMedianEUR)&&Number.isFinite(p.priorMarketEUR)?p.forecastMedianEUR-p.priorMarketEUR:null;return {row,i,d};}).sort((a,b)=>a.d===null?(b.d===null?a.i-b.i:1):b.d===null?-1:b.d-a.d||a.i-b.i).map(x=>x.row);
}
