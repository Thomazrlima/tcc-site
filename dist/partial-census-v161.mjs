import {profiles} from './partial-census-v161-data.mjs';
export function mergePartial161(records,lg){
 if(!['BRA1','BRA2'].includes(lg))return;
 for(const [k,rows]of Object.entries(profiles)){
  if(!k.startsWith(lg+'|'))continue;const old=records[k]||[];
  for(const x of rows){
   if(x.phase!==lg||!x.exactExposure||x.games<=0||x.minutes<300)continue;
   const match=old.filter(q=>String(q.providerId)===String(x.providerId)&&String(q.clubId)===String(x.clubId)&&(q.phase||lg)===x.phase);
   if(match.length>1)continue;
   if(match.length===1){const q=match[0];if(q.minutes!==x.minutes||q.games!==x.games)continue;const extras=Object.fromEntries(Object.entries(x.metrics).filter(([k,v])=>q.metrics?.[k]==null&&Number.isFinite(v.v)&&v.v>=0));if(Object.keys(extras).length){const original=Object.keys(q.metrics||{}).length;q.metrics={...q.metrics,...extras};q.partialCensus161=true;q.originalMetricCount161=original;}continue;}
   // Refuse competing identities for the same club/phase.
   if(old.some(q=>String(q.clubId)===String(x.clubId)&&(q.phase||lg)===x.phase))continue;
   old.push({...x,partialCensus161:true,originalMetricCount161:0});
  }
  records[k]=old;
 }
}
