import {marketRecord} from './market-period.mjs';
const cutoff='2026-12-27',key=(r)=>String(r.id)+'|'+r.league;
function tm(url){try{const u=new URL(url);return u.protocol==='https:'&&/^([a-z0-9-]+\.)*transfermarkt\.(com|co|us|com\.br|de|co\.uk|pt|es|com\.ar|com\.mx|mx)$/.test(u.hostname)?u.pathname.match(/(?:^|\/)spieler\/(\d+)(?:\/|$)/)?.[1]??null:null}catch{return null}}
// Explicit source record must match complete athlete + DOB and existing old anchor before enrichment.
export function marketProfileIndex(p){const m=new Map(),seen=new Set(),dups=new Set();if(p?.version!=='verified-market-profile-v130'||!Array.isArray(p.rows))return m;
 for(const x of p.rows){if(!x||!/^\d{4}-\d\d-\d\d$/.test(x.dob)||!Number.isFinite(Date.parse(x.dob))||new Date(x.dob).toISOString().slice(0,10)!==x.dob||!/^2026-\d\d-\d\d$/.test(x.newDate)||!Number.isFinite(Date.parse(x.newDate))||new Date(x.newDate).toISOString().slice(0,10)!==x.newDate||x.newDate>cutoff||!Number.isFinite(x.oldValue)||!Number.isFinite(x.newValue)||x.oldValue<=0||x.newValue<=0||!x.expectedName||tm(x.newSourceUrl)!==x.tmId||!x.id||x.oldDate>x.newDate||x.refresh&&(!x.oldDate.startsWith('2025-')||x.oldDate>=x.newDate)||!x.refresh&&(x.oldDate!==x.newDate||x.oldValue!==x.newValue))continue;
  if(seen.has(x.tmId))dups.add(x.tmId);seen.add(x.tmId);m.set(key(x),x);}
 for(const [k,x]of m)if(dups.has(x.tmId))m.delete(k);return m;
}
export function applyVerifiedMarketProfile(r,m,market,hist){const x=m.get(key(r));if(!x||!r.current&&r.season!==2026||r.name!==x.expectedName||r.dateOfBirth&&r.dateOfBirth!==x.dob||r.canonicalTmId&&String(r.canonicalTmId)!==x.tmId||r.transfermarktId&&String(r.transfermarktId)!==x.tmId||r.valuationConflict)return r;
 const a=marketRecord(r,2026,market,hist);if(!a||a.date!==x.oldDate||a.value!==x.oldValue)return r;
 const refTm=tm(a.sourceUrl);if(refTm&&refTm!==x.tmId||a.transfermarktId&&String(a.transfermarktId)!==x.tmId)return r;
 const yearAge=2026-Number(x.dob.slice(0,4)),age=yearAge-(x.dob.slice(5)>'12-27'?1:0);if(age<15||age>48||Number.isFinite(r.age)&&Math.abs(r.age-age)>1)return r;
 const patch={...r,age:Number.isFinite(r.age)?r.age:age,dateOfBirth:r.dateOfBirth||x.dob,canonicalTmId:x.tmId};
 if(!x.refresh)return patch;
 const v={value:x.newValue,date:x.newDate,source:'Transfermarkt · avaliação datada no perfil do atleta',sourceUrl:x.newSourceUrl,transfermarktId:x.tmId,referenceYear:2026,carriedForward:false,identityEvidence:'ID, nome e nascimento verificados; preço e data de atualização publicados juntos'};
 const old=hist[r.id]??[];if(old.some(z=>z.date===v.date&&(z.conflict||z.value!==v.value)))return r;
 const preserved=old.some(z=>z.date===a.date&&z.value===a.value)?old:[...old,a];
 hist[r.id]=preserved.some(z=>z.date===v.date&&z.value===v.value)?preserved:[...preserved,v];market[r.id]=v;
 return {...patch,value:v.value,valuationDate:v.date,valuationSource:v.source,marketReference:v};
}
