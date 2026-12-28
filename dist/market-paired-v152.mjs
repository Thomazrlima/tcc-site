import * as base from './market-paired-v149.mjs';
import {marketRecord} from './market-period.mjs';
import {financeCases} from './finance-recovery-v152-data.mjs';
export {projectionIndex,missingPriceIndex,applyNewPrice} from './market-paired-v149.mjs';
const key=r=>r.league+'|'+r.id;
const by=new Map(financeCases.map(x=>[key(x),x]));
function sameCore(r,x){return r.season===2026&&r.current&&String(r.id)===x.id&&r.league===x.league&&r.club===x.club&&(!r.age||r.age===x.age)&&r.games===x.games&&r.minutes===x.minutes&&r.goals===x.goals&&r.clubIds?.length===1&&x.clubIds.every(k=>r.clubIds.includes(k))&&x.sourceIds.every(k=>r.sourceIds?.includes(k))&&(!r.dateOfBirth||r.dateOfBirth===x.dob)&&(!r.canonicalTmId||String(r.canonicalTmId)===x.tmId)}
export function applyFreshMarket(r,idx,m,h){
 r=base.applyFreshMarket(r,idx,m,h);const x=by.get(key(r));if(!x||r.name!==x.name||!sameCore(r,x))return r;
 const old=marketRecord(r,2026,m,h);
 if((old?.date??null)!==(x.old?.date??null)||(old?.value??null)!==(x.old?.value??null)||h[r.id]?.some(z=>z.date===x.date&&(z.conflict||z.value!==x.value)))return r;
 const ref=old?{...old,transfermarktId:x.tmId,identityEvidence:x.evidence}:{date:x.date,value:x.value,sourceUrl:x.sourceUrl,transfermarktId:x.tmId,source:'Transfermarkt · avaliação datada e identidade corroborada',referenceYear:2026,carriedForward:false,identityEvidence:x.evidence};
 const history=[...(h[r.id]||[]).filter(v=>v.date!==ref.date),ref];const confirmed=marketRecord(r,2026,{[r.id]:ref},{[r.id]:history});
 if(confirmed?.date!==x.date||confirmed?.value!==x.value)return r;h[r.id]=history;m[r.id]=ref;
 const birthEvidence=x.providerDob&&x.providerDob!==x.dob?{...(r.birthEvidence||{}),cbf:x.dob,transfermarkt:x.providerDob,sourceConflict:true,cbfUrl:'https://www.cbf.com.br/futebol-brasileiro/atletas/campeonato-brasileiro/serie-a/2026/896299',tmUrl:x.sourceUrl}:r.birthEvidence;
 return {...r,canonicalTmId:x.tmId,dateOfBirth:r.dateOfBirth||x.dob,age:r.age||x.age,birthEvidence,financeVerifiedV152:true,marketReference:ref,value:ref.value,valuationDate:ref.date,valuationSource:ref.source};
}
export function projectionFor(idx,r,y,ref){
 const p=base.projectionFor(idx,r,y,ref);if(p)return p;const x=by.get(key(r));
 if(+y!==2026||!x?.forecast||!sameCore(r,x)||String(r.canonicalTmId)!==x.tmId||r.financeVerifiedV152!==true||ref?.date!==x.date||ref.value!==x.value)return null;
 return {...x.forecast,changePct:100*(x.forecast.forecastMedianEUR/x.value-1)};
}
