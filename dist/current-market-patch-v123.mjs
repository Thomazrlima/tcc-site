import {asOfMarket} from './asof-market.mjs';
export function marketPatchIndex(payload){
 const m=new Map(),dup=new Set();
 if(payload?.status!=='candidate_verified_sources')return m;
 for(const p of payload.rows||[]){
  if(!/^(cbf|espn):\d+$/.test(p.id)||!/^\d+$/.test(p.tmId)||!/^\d{4}-\d{2}-\d{2}$/.test(p.dob)||!/^\d{4}-\d{2}-\d{2}$/.test(p.date)||p.date>'2026-12-27'||!(Number.isFinite(p.value)&&p.value>0)||!Array.isArray(p.sources)||p.sources.length<2||!p.evidence)continue;
  const key=p.id+'|'+p.league;if(m.has(key)){dup.add(key);continue}m.set(key,p)
 }
 for(const k of dup)m.delete(k);return m
}
export function applyMarketPatch(row,index,currentMarket,history){
 const p=index.get(String(row.id)+'|'+row.league);
 if(!p||row.club!==p.club||row.name!==p.name||!(row.sourceIds||[]).includes(p.id)||row.dateOfBirth&&row.dateOfBirth!==p.dob||row.canonicalTmId&&String(row.canonicalTmId)!==p.tmId)return row;
 const existing=asOfMarket(2026,[row.marketReference,currentMarket[row.id],...(history[row.id]||[])]);
 if(existing||row.valuationConflict||history[row.id]?.some(v=>v.conflict))return row;
 const ref={value:p.value,date:p.date,source:'Transfermarkt · '+(p.date.startsWith('2026')?'perfil datado':'snapshot histórico datado'),sourceUrl:p.sources.find(x=>x.startsWith('https://www.transfermarkt.com.br/'))||null,referenceYear:2026,carriedForward:!p.date.startsWith('2026'),identityEvidence:p.evidence};
 // Append only attested as-of observations for source ID; never overwrite a canonical history or change sporting record/score ID.
 history[row.id]=[...(history[row.id]||[]),ref];currentMarket[row.id]=ref;
 const age=2026-Number(p.dob.slice(0,4))-(p.dob.slice(5)>'12-27'?1:0);
 return {...row,canonicalTmId:p.tmId,dateOfBirth:row.dateOfBirth||p.dob,age:Number.isFinite(row.age)?row.age:age,marketReference:ref,value:ref.value,valuationDate:ref.date,valuationSource:ref.source,marketIdentityEvidence:p.evidence,marketIdentitySources:p.sources};
}
