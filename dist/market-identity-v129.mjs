import {asOfMarket,rowValuation} from './asof-market.mjs';
export function marketRelinkIndex(data){
 const out=new Map(),ids=new Set();if(data?.version!=='V129'||!data.patches)return out;
 for(const [key,p] of Object.entries(data.patches)){
  const ref=p.marketReference;if(key!==p.league+'|'+p.id+'|'+p.clubId||! /^(espn|cbf):\d+$/.test(p.id)||!/^\d+$/.test(p.canonicalTmId)||ids.has(p.id)||!/^\d{4}-\d{2}-\d{2}$/.test(p.dob)||!(ref?.value>0)||!/^2026-\d{2}-\d{2}$/.test(ref.date)||ref.date>'2026-12-27'||String(ref.transfermarktId)!==p.canonicalTmId)continue;
  try{const u=new URL(ref.sourceUrl);if(u.protocol!=='https:'||!/^([a-z0-9-]+\.)*transfermarkt\.(com|com\.br|co|de|co\.uk|pt|es|com\.ar|com\.mx|mx)$/.test(u.hostname)||u.pathname.match(/(?:^|\/)spieler\/(\d+)(?:\/|$)/)?.[1]!==p.canonicalTmId)continue;}catch{continue}
  ids.add(p.id);out.set(key,p);
 }
 return out;
}
export function applyMarketRelink(row,index,currentMarket,history){
 if(!row||row.clubIds?.length!==1)return row;const p=index.get(row.league+'|'+row.id+'|'+row.clubIds[0]);if(!p||!(row.sourceIds||[]).includes(p.id)||row.dateOfBirth&&row.dateOfBirth!==p.dob||row.canonicalTmId&&String(row.canonicalTmId)!==p.canonicalTmId||row.transfermarktId&&String(row.transfermarktId)!==p.canonicalTmId||row.valuationConflict||history[row.id]?.some(x=>x.conflict))return row;
 const ref=p.marketReference,old=asOfMarket(2026,[currentMarket[row.id],row.marketReference,rowValuation(row),...(history[row.id]||[])]);
 if(old&&(old.date!==ref.date||old.value!==ref.value))return row;
 // Same known price can acquire an independently attested canonical market identity; never change a price already observed.
 currentMarket[row.id]=ref;if(!(history[row.id]||[]).some(x=>x.date===ref.date&&x.value===ref.value&&x.sourceUrl===ref.sourceUrl))history[row.id]=[...(history[row.id]||[]),ref];
 const age=2026-Number(p.dob.slice(0,4))-(p.dob.slice(5)>'12-27'?1:0);
 return {...row,canonicalTmId:p.canonicalTmId,dateOfBirth:row.dateOfBirth||p.dob,age:Number.isFinite(row.age)?row.age:age,marketReference:ref,value:ref.value,valuationDate:ref.date,marketIdentitySource:p.source};
}
