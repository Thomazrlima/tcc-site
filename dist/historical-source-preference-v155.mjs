// Whole-source descriptive switch only. No score or numerator/denominator merge.
const ROOT='./historical-preferred-v119', preferred=new Set(['COL1-2024','MEX1-2021','MEX1-2023']), alternative=new Set(['COL1-2025']);
const cache=new Map();
async function readPacked(path){let last;for(let i=0;i<2;i++){try{const r=await fetch(ROOT+'/'+path+'.json.gz',{cache:i?'reload':'default'});if(!r.ok)throw Error('Fonte histórica complementar indisponível: '+path);const data=new Uint8Array(await r.arrayBuffer());const text=data[0]===31&&data[1]===139?await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).text():new TextDecoder().decode(data);const x=JSON.parse(text);return x}catch(e){last=e;if(!i)await new Promise(resolve=>setTimeout(resolve,800))}}throw last}
async function lazy(path){if(!cache.has(path))cache.set(path,readPacked(path).catch(e=>{cache.delete(path);throw e}));return cache.get(path)}
export function isPreferredHistoricalSource(league,year){return preferred.has(league+'-'+Number(year));}
export function sourceKey(league,year){return league+'-'+Number(year);}
export async function loadPreferredHistoricalList(league,year,{allowAlternative=false}={}){
 const k=sourceKey(league,year);if(!preferred.has(k)&&!(allowAlternative&&alternative.has(k)))return null;
 const data=await lazy(k);if(data.league!==league||data.season!==Number(year)||data.source!=='ESPN'||!Array.isArray(data.players))throw Error('Escopo histórico complementar incompatível');
 if(data.players.some(r=>r.league!==league||r.season!==Number(year)||r.source!=='ESPN'||r.score!==null||!r.descriptiveOnly||!r.observationKey?.startsWith('ESPN-V118|')))throw Error('Recorte histórico complementar inválido');
 return data;
}
export async function loadWholeHistoricalList(league,year,loadOriginal){
 if(sourceKey(league,year)==='COL1-2025'){
  const [espn,api]=await Promise.allSettled([loadPreferredHistoricalList(league,year,{allowAlternative:true}),loadOriginal()]);
  const uncovered=new Set(['Millonarios','Once Caldas']);
  if(espn.status==='rejected'){
   if(api.status==='rejected')throw espn.reason;
   return {...api.value,sourceFallback:true,players:api.value.players.map(r=>({...r,sourceFallback:true,scope:(r.scope||'API histórico')+'; fonte ESPN indisponível'}))};
  }
  const observed=espn.value;
  // These exact two API club labels are the only complementary scope. Never aggregate cross-source stats.
  const remaining=api.status==='fulfilled'?api.value.players.filter(r=>uncovered.has(r.club)).map(r=>({...r,scope:(r.scope||'API histórico')+'; clube não coberto pelo recorte ESPN',sourcePreference:'clubScopeFallback'})):[];
  return {...observed,sourceFallback:api.status==='rejected',decision:'wholeClubScopeESPN18API2',scope:observed.scope+'; Millonarios e Once Caldas: API histórico, recortes separados',players:[...observed.players,...remaining]};
 }
 if(!isPreferredHistoricalSource(league,year))return loadOriginal();
 try{return await loadPreferredHistoricalList(league,year)}catch(e){console.warn('ESPN histórico complementar não carregou; fallback explícito API',e);const data=await loadOriginal();return {...data,sourceFallback:true,players:(data.players||[]).map(r=>({...r,scope:(r.scope||'API histórico')+'; alternativa API (fonte preferencial indisponível)',sourceFallback:true}))}}
}
function bucket(id){let h=2166136261;for(const c of new TextEncoder().encode(id)){h=Math.imul(h^c,16777619)>>>0;}return(h%16).toString(16)}
export async function loadPreferredHistoricalProfile(id){
 id=String(id);if(!(/^\d+$/.test(id)||/^espn:\d+$/.test(id)))return [];
 const idx=await lazy('profiles/'+bucket(id));const refs=idx.players?.[id]||[];
 const keys=[...new Set(refs.map(r=>sourceKey(r.league,r.year)))];
 const lists=new Map(await Promise.all(keys.map(async k=>[k,await lazy(k)])));
 return refs.flatMap(r=>{const a=lists.get(sourceKey(r.league,r.year))?.players?.[r.idx];return a&&String(a.id)===id&&String(r.id)===id&&a.sourceFile===r.sourceFile&&a.sourceOrdinal===r.sourceOrdinal&&a.club===r.club&&a.observationKey?.startsWith('ESPN-V118|')&&a.descriptiveOnly&&a.score===null?[a]:[];});
}
export function mergePreferredHistoricalProfile(base,preferredRows,clicked){
 const preferredKey=r=>[String(r.id),r.league,r.season,...(r.clubIds||[]).map(String)].join('|');
 const pref=new Set(preferredRows.filter(r=>r.clubIds?.length===1).map(preferredKey));
 const old=base.filter(r=>!isPreferredHistoricalSource(r.league,r.season)||!r.clubIds?.length||!pref.has(preferredKey(r))).map(r=>(isPreferredHistoricalSource(r.league,r.season)||sourceKey(r.league,r.season)==='COL1-2025'&&!['Millonarios','Once Caldas'].includes(r.club))?{...r,scope:(r.scope||'API histórico')+'; fonte alternativa, não somar'}:r);
 const seen=new Set();return [...preferredRows,...old,...(clicked?.observationKey?[clicked]:[])].filter(r=>!seen.has(r.observationKey)&&seen.add(r.observationKey)).sort((a,b)=>b.season-a.season||String(a.league).localeCompare(String(b.league))||String(a.club).localeCompare(String(b.club)));
}
