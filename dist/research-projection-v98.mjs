// Experimental next-appraisal forecasts are separate from the sporting score and budget.
// Only show an estimate for the exact dated anchor and unique origin league used in training inputs.
export function projectionIndex(payload) {
 if(payload?.status!=='research_only_not_operational')return new Map();
 const index=new Map(),duplicate=new Set();
 for(const x of payload.players||[]){
  if(x.originYear!==2026||x.targetCutoff!=='2027-06-30'||!['V91-H1-exploratory','V98-H1-market-transfer-exploratory'].includes(x.method)||!['BRA1','BRA2','ARG','CLPD','PER1'].includes(x.league)||
    !/^\d+$/.test(String(x.id))||!/^2026-\d\d-\d\d$/.test(x.priorMarketDate)||x.priorMarketDate>'2026-12-27'||
    ![x.priorMarketEUR,x.forecastMedianEUR,x.lower90EUR,x.upper90EUR].every(v=>Number.isFinite(v)&&v>0)||x.lower90EUR>x.forecastMedianEUR||x.forecastMedianEUR>x.upper90EUR)continue;
  const supported=x.method==='V98-H1-market-transfer-exploratory'&&Array.isArray(x.leagues)&&x.leagues.includes(x.league)&&x.leagues.length>=2&&x.leagues.every(l=>['BRA1','BRA2','ARG','CLPD','PER1'].includes(l))?[...new Set(x.leagues)]:[x.league];
  for(const league of supported){const key=String(x.id)+'|'+league;if(index.has(key)){duplicate.add(key);continue}index.set(key,x);}
 }
 for(const k of duplicate)index.delete(k);
 return index;
}
export function projectionFor(index,row,year,reference){
 if(Number(year)!==2026||!reference||reference.carriedForward)return null;
 const x=index.get(String(row?.id)+'|'+row?.league);
 if(!x||x.priorMarketDate!==reference.date||x.priorMarketEUR!==reference.value)return null;
 return {...x,changePct:100*(x.forecastMedianEUR/x.priorMarketEUR-1)};
}
