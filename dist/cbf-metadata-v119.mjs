// Exact CBF permanent id only; no automatic role/score, no speculative TM crosswalk.
let registryPromise;
export async function loadCbfMetadata(){return registryPromise??=fetch('./cbf-metadata-v119.json').then(r=>{if(!r.ok)throw Error('Cadastro CBF complementar indisponível');return r.json()}).then(r=>{if(r.schemaVersion!==1||!r.players)throw Error('Cadastro CBF incompatível');return r.players}).catch(e=>{registryPromise=null;console.warn(e);return {}})}
function ageAt(d,y){if(!/^\d{4}-\d\d-\d\d$/.test(d))return null;const date=new Date(d+'T00:00:00Z');if(Number.isNaN(date.getTime()))return null;const cutoff=y===2026?'2026-12-27':String(y)+'-12-31';return y-date.getUTCFullYear()-(d.slice(5)>cutoff.slice(5)?1:0);}
export function applyCbfMetadata(row,registry){
 const s=String(row?.sourceId||row?.identitySourceId||'');
 if(!/^cbf:\d+$/.test(s)||!['CBF','current2026cbf'].includes(row.source)||!['BRA3','BRA4'].includes(row.league)||row.identityQuarantined||row.sourceOriginalId||row.identityVerified===false&&/^\d+$/.test(String(row.id)))return row;
 const e=registry[s.slice(4)]; if(!e||row.dateOfBirth&&row.dateOfBirth!==e.dob)return row;
 const r={...row,cbfMetadataSource:e.cbfSource,cbfMetadataYear:e.sourceYear,cbfOfficialAlias:e.name,cbfOfficialFullName:e.fullName};
 if(!r.displayNameEvidence&&e.name&&e.name!==r.name){r.sourceName=r.sourceName||r.name;r.name=e.name;r.displayNameEvidence='Cadastro oficial CBF · '+e.sourceYear;}
 if(!r.dateOfBirth){const a=ageAt(e.dob,Number(r.season));if(Number.isFinite(a)&&a>=14&&a<=75){r.dateOfBirth=e.dob;r.birthEvidence='Cadastro oficial CBF, ID permanente';r.age=a;}}
 // Financial and canonical links were audited but no new evidence-backed values were found.
 // No prices, identities or sporting roles are modified by this overlay.
 return r;
}
