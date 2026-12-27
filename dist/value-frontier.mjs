// Pareto frontier: conservative club-fit score vs the observed valuation.
// Not a price predictor, not a discount estimate, and not a claim about transfer fees.
export function priceFitFrontier(rows) {
 const known=rows.filter(r=>r.clubFit?.sufficient&&Number.isFinite(r.clubFit.lower)&&Number.isFinite(r.marketReference?.value??r.latestBudget?.value??r.value)&&(r.marketReference?.value??r.latestBudget?.value??r.value)>0);
 const price=r=>r.marketReference?.value??r.latestBudget?.value??r.value;
 const front=new Set(known.filter(a=>!known.some(b=>b!==a&&price(b)<=price(a)&&b.clubFit.lower>=a.clubFit.lower&&(price(b)<price(a)||b.clubFit.lower>a.clubFit.lower))));
 return rows.map(r=>({...r,frontier:front.has(r)})).sort((a,b)=>Number(b.frontier)-Number(a.frontier)||Number(!!b.clubFit?.sufficient)-Number(!!a.clubFit?.sufficient)||(b.clubFit?.lower??-1)-(a.clubFit?.lower??-1)||price(a)-price(b));
}
