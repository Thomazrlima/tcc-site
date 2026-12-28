import * as base from './market-paired-v141.mjs';
import {marketRecord} from './market-period.mjs';
export {missingPriceIndex,applyNewPrice,projectionIndex} from './market-paired-v141.mjs';
const key=r=>r.league+'|'+r.id;
import candidateBatch from './market-paired-v142-data.mjs';
const additions=new Map(candidateBatch.map(x=>[key(x),x]));
function lookup(r){
 const x=additions.get(key(r));
 return x && r.season===2026 && x.club===r.club && x.name===r.name &&
 (!r.dateOfBirth||x.dob===r.dateOfBirth)&&(!r.canonicalTmId||String(r.canonicalTmId)===x.tmId)&&
 x.sourceIds.some(id=>r.sourceIds?.includes(id))&&x.clubIds.some(id=>r.clubIds?.includes(id))?x:null;
}
export function applyFreshMarket(r,idx,m,h){
 r=base.applyFreshMarket(r,idx,m,h);
 const x=lookup(r);if(!x)return r;
 const old=marketRecord(r,2026,m,h);
 if((old?.date??null)!==(x.old?.date??null)||(old?.value??null)!==(x.old?.value??null))return r;
 if(h[r.id]?.some(z=>z.date===x.date&&(z.conflict||z.value!==x.value)))return r;
 const ref={date:x.date,value:x.value,sourceUrl:x.sourceUrl,transfermarktId:x.tmId,source:'Transfermarkt · avaliação datada no perfil do atleta',referenceYear:2026,carriedForward:!x.date.startsWith('2026')};
 const history=[...(h[r.id]||[]),...(old?[old]:[]),ref];
 const v=marketRecord(r,2026,{[r.id]:ref},{[r.id]:history});
 if(!v||v.date!==x.date||v.value!==x.value)return r;
 h[r.id]=history;m[r.id]=ref;
 return {...r,marketReference:ref,canonicalTmId:x.tmId,dateOfBirth:x.dob,age:r.age??2026-Number(x.dob.slice(0,4)),role:r.role??x.role,roleEvidence:r.role?r.roleEvidence:'registered',roleSource:r.role?r.roleSource:x.sourceUrl,value:x.value,valuationDate:x.date,valuationSource:ref.source}
}
export function projectionFor(idx,r,y,ref){
 const p=base.projectionFor(idx,r,y,ref);if(p)return p;
 const x=lookup(r);
 if(+y!==2026||!x?.forecast||ref?.date!==x.date||ref.value!==x.value||String(r.canonicalTmId)!==x.tmId||!ref.sourceUrl?.includes('/spieler/'+x.tmId))return null;
 return {...x.forecast,changePct:100*(x.forecast.forecastMedianEUR/x.value-1)}
}
