import {gateHistoricalList,gateCompetitionRows,gateHistoricalRoster,loadGatedProfileObservations} from './identity-gate-v118.mjs';
import {loadCbfMetadata,applyCbfMetadata} from './cbf-metadata-v119.mjs';
// Integration proposal: async files are lazy by selected league/year. No performance or score mutation.
import {asOfMarket} from './asof-market.mjs';
import {loadWholeHistoricalList,loadPreferredHistoricalList,loadPreferredHistoricalProfile,mergePreferredHistoricalProfile} from './historical-source-preference-v155.mjs';
import {loadAufIdentityReconciliation,reconcileAufObservation,mergeAufProfileReferences} from './auf-identity-reconciliation-v117.mjs';
const ROOT='./historical-overlays';
const cache=new Map();
async function readPacked(path){let last;for(let i=0;i<2;i++){try{const r=await fetch(ROOT+'/'+path+'.gz',{cache:i?'reload':'default'});if(!r.ok)throw Error('Historical overlay indisponível: '+path);const bytes=new Uint8Array(await r.arrayBuffer());const raw=bytes[0]===31&&bytes[1]===139?await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text():new TextDecoder().decode(bytes);return JSON.parse(raw)}catch(e){last=e;if(!i)await new Promise(r=>setTimeout(r,800))}}throw last}
async function lazy(path){if(!cache.has(path))cache.set(path,readPacked(path).catch(e=>{cache.delete(path);throw e}));return cache.get(path)}
export function applyRosterOverlay(r,patches) {
 const key=[r.clubId,r.season,r.league].join('|');
 const relevant=new Map(patches.filter(p=>p.key===key).map(p=>[String(p.sourceId)+'|'+String(p.expectedId),p.changes]));
 const year=Number(r.season);
 const players=r.players.map(x=>{
  const c=relevant.get(String(x.sourceId)+'|'+String(x.id));if(!c)return x;
  // Keep original ID and performance. Identity link is supplementary, used for historic profile lookup.
  const y={...x};
  if(c.canonicalTmId&&!c.identityCollision){y.canonicalTmId=String(c.canonicalTmId);y.identityEvidenceRef=c.identityEvidenceRef;}
  if(!y.profileBirth&&c.profileBirth)y.profileBirth=c.profileBirth;
  if(!y.photo&&c.photo){y.photo=c.photo;y.photoSource=c.photoSource;}
  if(c.marketReferenceConflict)y.marketReferenceAsOf={date:y.latestMarket?.date,conflict:true};
  else if(c.marketReferenceAsOf){const m=asOfMarket(year,[y.latestMarket,c.marketReferenceAsOf]);if(m)y.marketReferenceAsOf=m;}
  return y;
 });return {...r,players};
}
export async function loadRosterOverlay(r){
 if(Number(r.season)>=2026)return r;
 let out=r;try{const p=await lazy('rosters/'+r.league+'-'+r.season+'.json');out=applyRosterOverlay(r,p.patches||[]);}
 catch(e){console.warn(e);}
 return out.matchDerived||out.players?.some(p=>p.espnHistoricalMatchEvidence||['espn:217148','espn:301280','espn:102091'].includes(String(p.sourceId)))?gateHistoricalRoster(out):out; // keep original source readable, log noncritical overlay unavailable
}
export function applyCompetitionOverlay(rows,file,year,patches){
 const map=new Map(patches.filter(p=>p.file===file).map(p=>[p.ordinal,p]));
 return rows.map((r,i)=>{
  const p=map.get(i);if(!p)return r;
  if(String(r[0])!==p.expectedSourceId||r[2]!==p.expectedClub)return r;
  const c=p.changes,q=r.slice();while(q.length<21)q.push(null);
  if(!q[12]&&c.photo)q[12]=c.photo;
  if(!q[16]&&c.canonicalTmId)q[16]=c.canonicalTmId;
  if(!q[18]&&c.dateOfBirth)q[18]=c.dateOfBirth;
  if(!q[8]&&c.macro)q[8]=c.macro;
  if(c.marketReferenceConflict){q[13]=null;q[14]=null;q[20]={conflict:true,scope:'Divergência de fonte na data publicada'};}
  else if(c.marketReferenceAsOf){const m=asOfMarket(year,[{...(q[20]||{}),value:q[13],date:q[14]},c.marketReferenceAsOf]);if(m){q[13]=m.value;q[14]=m.date;q[20]=m;}}
  return q;
 });
}
export async function loadCompetitionOverlay(rows,file,league,year){
 if(Number(year)>=2026)return rows;
 let out=rows;try {const p=await lazy('competition/'+league+'-'+year+'.json');out=applyCompetitionOverlay(rows,file,year,p.patches||[]);if(['BRA3','BRA4'].includes(league)&&file===league+'-'+year+'.json'){const registry=await loadCbfMetadata();out=out.map(r=>{const e=registry[String(r[0])];if(!e||r[18]&&r[18]!==e.dob)return r;const name=e.name;const q=r.slice();q[1]=name;q[18]=r[18]||e.dob;q[21]={...(q[21]||{}),cbfMetadata:{sourceName:r[1],sourceUrl:e.cbfSource,sourceYear:e.sourceYear}};return q;});}}catch(e){console.warn(e);};return gateCompetitionRows(out,file);
}
let displayNamePromise;
export async function displayNameRegistry(){return displayNamePromise??=fetch('./historical-display-names-v117.json').then(r=>{if(!r.ok)throw Error('Nomes históricos indisponíveis');return r.json()}).then(r=>r.players||{}).catch(e=>{console.warn(e);displayNamePromise=null;return {}})}
export function safeHistoricalIdentity(r){const i=String(r.id),sid=String(r.sourceId||'');if(r.identityVerified===false&&/^\d+$/.test(i)&&sid&&sid!=='tm:'+i&&/^(?:cbf|espn|af|auf):/.test(sid))return {...r,id:sid,sourceOriginalId:i,marketReference:null,value:null,valuationDate:null,photo:null,dateOfBirth:null,age:null,identityVerified:false};return r;}
export function applyDisplayName(r,names){r=safeHistoricalIdentity(r);const n=r.identityVerified&&names[String(r.id)];if(!n||!n.displayName||n.dateOfBirth&&r.dateOfBirth&&n.dateOfBirth!==r.dateOfBirth)return r;return r.name===n.displayName?r:{...r,sourceName:r.name,name:n.displayName,displayNameEvidence:n.source};}
const extra=new Set(['BRA3','BRA4','COL1','ECU1','MEX1','BOL1','URU1']);
const matchText=(s,q)=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().includes(q);
export function filterHistoricalSupplement(rows,query,year){
 const search=(query.search||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
 const roleMacro=query.roleMacro||null;
 let out=rows.filter(r=>r.season===Number(year)&&extra.has(r.league)&&query.leagues.includes(r.league)&&(!search||matchText(r.name,search)||matchText(r.sourceName,search))&&(!roleMacro||r.macro===roleMacro)&&(!query.excludeClub||(r.clubIds.length>0&&!r.clubIds.map(String).includes(String(query.excludeClub))))&&Number.isFinite(r.minutes)&&r.minutes>=query.minutes&&Number.isFinite(r.age)&&r.age>=query.minAge&&r.age<=query.maxAge);
 // For actual budget filter, an unknown price cannot be treated as free.
 if(Number.isFinite(query.budget))out=out.filter(r=>{const v=asOfMarket(year,[r.marketReference]);return v&&v.value<=query.budget;});
 // Keep club-specific observations separate. Deduplicate identical observation key only, not legitimate transfers.
 const seen=new Set();
 return out.filter(r=>!seen.has(r.observationKey)&&seen.add(r.observationKey)).map(r=>({...r,score:null,fotmobScore:null,descriptiveOnly:true,scoreUnavailable:'Recorte histórico descritivo'}));
}
export async function loadHistoricalSupplement(query,year){
 if(Number(year)<2020||Number(year)>2025)return [];
 const leagues=[...new Set(query.leagues)].filter(l=>extra.has(l));
 const [settled,names,auf,cbf]=await Promise.all([Promise.allSettled(leagues.map(l=>loadWholeHistoricalList(l,year,()=>lazy('list/'+l+'-'+year+'.json')))),displayNameRegistry(),leagues.includes('URU1')?loadAufIdentityReconciliation().catch(e=>{console.warn(e);return null}):null,leagues.some(l=>l==='BRA3'||l==='BRA4')?loadCbfMetadata():{}]);
 const lists=settled.filter(x=>x.status==='fulfilled').map(x=>x.value);const gated=await gateHistoricalList(lists.flatMap(x=>x.players||[]));const rows=filterHistoricalSupplement(gated.map(r=>applyCbfMetadata(applyDisplayName(reconcileAufObservation(r,auf),names),cbf)),query,year);rows.unavailableLeagues=leagues.filter((_,i)=>settled[i].status==='rejected'||settled[i].value?.sourceFallback);return rows;
}
function bucket(id){let h=2166136261;for(const c of new TextEncoder().encode(id)){h=Math.imul(h^c,16777619)>>>0;}return (h%16).toString(16);}
export async function historicalSupplementHistory(row){
 const id=String(row.id);
 // Unlinked AUF/source-only ID is club/year-local; only return clicked observation.
 if(!(row.identityVerified&&/^\d+$/.test(id))&&!/^(?:cbf|espn|af|espn-observation|espn-roster):/.test(id))return [row];
 const [base,auf]=await Promise.all([lazy('profiles/'+bucket(id)+'.json').then(x=>x.players?.[id]||[]).catch(()=>[]),loadAufIdentityReconciliation().catch(()=>null)]);const refs=mergeAufProfileReferences(id,base,auf);
 const groups=[...new Set(refs.map(r=>r.league+'-'+r.year))];
 const lists=new Map(await Promise.all(groups.map(async k=>[k,await lazy('list/'+k+'.json')])));
 const out=refs.flatMap(r=>{const a=lists.get(r.league+'-'+r.year)?.players?.[r.idx];return a&&String(a.id)===id&&a.sourceFile===r.sourceFile&&a.sourceOrdinal===r.sourceOrdinal&&a.club===r.club?[a]:[];});
 const [names,pref,more]=await Promise.all([displayNameRegistry(),loadPreferredHistoricalProfile(id).catch(e=>{console.warn(e);return []}),loadGatedProfileObservations(id,{loadOriginal:(l,y)=>lazy('list/'+l+'-'+y+'.json'),loadPreferred:(l,y)=>loadPreferredHistoricalList(l,y,{allowAlternative:true})})]);
 const [gBase,gPref]=await Promise.all([gateHistoricalList(out),gateHistoricalList(pref)]);const baseSafe=gBase.filter(r=>String(r.id)===id);const prefSafe=[...gPref,...more].filter(r=>String(r.id)===id);
 const merged=mergePreferredHistoricalProfile(baseSafe,prefSafe,row);const check=await gateHistoricalList(merged);const seen=new Set();const list=check.filter(r=>String(r.id)===id&&!seen.has(r.sourceFile+'|'+r.sourceOrdinal)&&seen.add(r.sourceFile+'|'+r.sourceOrdinal));const cbf=list.some(r=>r.source==='CBF'&&['BRA3','BRA4'].includes(r.league))?await loadCbfMetadata():{};return list.map(r=>applyCbfMetadata(applyDisplayName(reconcileAufObservation(r,auf),names),cbf));
}
