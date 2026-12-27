import {projectionIndex as previousIndex,projectionFor as previousFor} from './research-projection-v128.mjs';
const pairs={
 'espn:233613':['418857','BOL1'],'espn:229179':['353087','BOL1'],'espn:252581':['370091','BOL1'],
 'espn:243287':['494219','ARG','7097'],'espn:264844':['470390','ARG','288'],'espn:407376':['1241453','ARG','1286'],
 'espn:135017':['304866','COL1','espnclub:COL1:4928'],'espn:229596':['414774','COL1','espnclub:COL1:4928'],'espn:283052':['632266','COL1','espnclub:COL1:9761'],
 'espn:269177':['560312','MEX1','espnclub:MEX1:223'],'cbf:391068':['539203','BRA1','3876'],'cbf:298550':['349144','BRA2','37474']};
const BOL='H1-2027-held-out-BOL-regional',RED='H1-2027-reduced-market-age-partial-pooling',REDLEAGUES=new Set(['ARG','BRA1','BRA2','BRA3','CLPD','COL1','ECU1','MEX1','PER1','URU1']);
function sourceId(url){try{const u=new URL(url);if(u.protocol!=='https:'||!/^([a-z0-9-]+\.)*transfermarkt\.(com|co|com\.br|de|co\.uk|pt|es|com\.ar|com\.mx|mx)$/.test(u.hostname))return null;return u.pathname.match(/(?:^|\/)spieler\/(\d+)(?:\/|$)/)?.[1]??null}catch{return null}}
export function extensionIndex(data){
 const m=new Map(),ids=new Set(),dups=new Set();if(data?.status!=='research_only_not_operational'||data.variant!=='V129-validated-market-extensions'||!Array.isArray(data.players)||data.n!==data.players.length)return m;
 for(const x of data.players){
  if(!x||!(x.method===BOL&&x.league==='BOL1'||x.method===RED&&REDLEAGUES.has(x.league))||x.originYear!==2026||x.targetCutoff!=='2027-06-30'||x.isMulti!==false||!Number.isInteger(x.age)||x.age<15||x.age>48||!/^\d+$/.test(x.tmId)||sourceId(x.sourceUrl)!==x.tmId||
   !/^2026-\d\d-\d\d$/.test(x.priorMarketDate)||x.priorMarketDate>'2026-12-27'||!Number.isFinite(Date.parse(x.priorMarketDate))||new Date(x.priorMarketDate).toISOString().slice(0,10)!==x.priorMarketDate||
   ![x.priorMarketEUR,x.lower90EUR,x.forecastMedianEUR,x.upper90EUR].every(v=>Number.isFinite(v)&&v>0)||x.lower90EUR>x.forecastMedianEUR||x.forecastMedianEUR>x.upper90EUR)continue;
  const alias=pairs[x.id];if(x.id!==x.tmId&&(!alias||alias[0]!==x.tmId||alias[1]!==x.league||alias[2]&&alias[2]!==x.clubId))continue;
  if(ids.has(x.tmId))dups.add(x.tmId);ids.add(x.tmId);m.set(x.id+'|'+x.league,x);
 }
 for(const [k,x]of m)if(dups.has(x.tmId))m.delete(k);return m;
}
export function projectionIndex(old,market,...extras){const added=extras.filter(x=>x?.variant==='V129-validated-market-extensions'),idx=previousIndex(old,market,...extras.filter(x=>x?.variant!=='V129-validated-market-extensions'));idx.extension=added.length===1?extensionIndex(added[0]):new Map();const used=new Set([...idx.original.values(),...idx.fallback.values(),...idx.reduced.values()].map(x=>String(x.tmId||x.id)));for(const [k,x]of idx.extension)if(used.has(x.tmId))idx.extension.delete(k);return idx;}
export function projectionFor(idx,row,year,ref){const prior=previousFor(idx,row,year,ref);if(prior)return prior;
 if(Number(year)!==2026||!ref||ref.carriedForward||!idx.extension)return null;const x=idx.extension.get(String(row?.id)+'|'+row?.league);if(!x||ref.date!==x.priorMarketDate||ref.value!==x.priorMarketEUR||ref.sourceUrl&&sourceId(ref.sourceUrl)!==x.tmId||row.transfermarktId&&String(row.transfermarktId)!==x.tmId||row.canonicalTmId&&String(row.canonicalTmId)!==x.tmId||ref.transfermarktId&&String(ref.transfermarktId)!==x.tmId||x.clubId&&row.clubIds?.length&&!row.clubIds.map(String).includes(x.clubId))return null;
 return {...x,changePct:100*(x.forecastMedianEUR/x.priorMarketEUR-1)};
}
