// Only a frozen observation allowlist from the prior AUF historical audit can
// restore identityVerified. Never infer a link from date difference or name.
const path='./auf-identity-reconciliation-v117.json';
let promise=null;
export async function loadAufIdentityReconciliation(){
 if(!promise)promise=fetch(path).then(r=>{if(!r.ok)throw Error('Conciliação AUF indisponível');return r.json()}).then(x=>{
  if(x.schemaVersion!==1||Object.keys(x.allowlist||{}).length!==511||Object.keys(x.profileReferences||{}).length!==153)throw Error('Manifesto AUF inválido');return x;
 }).catch(e=>{promise=null;throw e});
 return promise;
}
export function matchesAufEvidence(row,e){
 return !!row&&!!e&&row.identityVerified===false&&row.source==='AUF'&&row.league==='URU1'&&e.league==='URU1'&&row.sourceId===e.sourceId&&String(row.id)===e.id&&e.sourceId==='tm:'+e.id
 &&row.observationKey===e.observationKey&&row.season===e.year&&row.sourceFile===e.sourceFile&&row.sourceOrdinal===e.sourceOrdinal&&row.club===e.club&&row.dateOfBirth===e.dobAUF
 &&typeof e.identityEvidence==='string'&&!!e.identityEvidence&&typeof e.sourceUrl==='string'&&e.sourceUrl.startsWith('https://www.auf.org.uy/')&&/^\d{4}-\d{2}-\d{2}$/.test(e.dobTM);
}
export function reconcileAufObservation(row,reconciliation){
 const e=reconciliation?.allowlist?.[row?.observationKey];
 if(!matchesAufEvidence(row,e))return row;
 return {...row,identityVerified:true,identityReconciled:true,identityEvidence:e.identityEvidence,identityEvidenceUrl:e.sourceUrl,dateOfBirthAUF:e.dobAUF,dateOfBirthTM:e.dobTM,identityDOBNote:'Datas AUF e TM preservadas; identidade corroborada anteriormente em registro documental.'};
}
// Existing index references are preserved; do not alter raw source rows.
export function mergeAufProfileReferences(id,base=[],reconciliation){
 const seen=new Set(),out=[];
 for(const r of [...base,...(reconciliation?.profileReferences?.[String(id)]||[])]){
   const k=[r.league,r.year,r.idx,r.sourceFile,r.sourceOrdinal,r.club].join('|');
   if(!seen.has(k)){seen.add(k);out.push(r)}
 }
 return out;
}
