// TCC's 2025 academic target remains frozen; only the application reference uses carry-forward.
import {asOfMarket,rowValuation,budgetReferenceEligible} from './asof-market.mjs';
export const marketBasis=year=>Number(year)===2026?'latest':Number(year)===2025?'historical':'unsupported';
export function marketRecord(row,year,index={},histories={}){
 const mode=marketBasis(year),id=String(row.id);
 if(mode==='unsupported')return null;
 // The original 2025 target remains in row.value. The market reference is separate.
 return asOfMarket(year,[index[id],row.marketReference,row.latestMarket,rowValuation(row),...(histories[id]||[])]);
}
export function filterByMarketYear(rows,year,budget,index={},histories={}){
 return rows.flatMap(r=>{const x=marketRecord(r,year,index,histories);return budgetReferenceEligible(x,year)&&Number.isFinite(budget)&&x.value<=budget?[{...r,latestBudget:Number(year)===2026?x:null,marketReference:x}]:[]});
}
