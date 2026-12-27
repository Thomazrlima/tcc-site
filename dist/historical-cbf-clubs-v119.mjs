import {loadCbfMetadata,applyCbfMetadata} from './cbf-metadata-v119.mjs';
// Club library only. Keep observational CBF seasons separate from the board and rankings.
// Reuses the frozen V116 compressed list data; no duplicate roster payload.
import {asOfMarket} from './asof-market.mjs';
const catalogUrl='./historical-cbf-clubs-v117.json', macroCodes={goleiro:'G',defensor:'D','meio-campista':'M',atacante:'F'}, groupNames={G:'Goleiro',D:'Defesa',M:'Meio-campo',F:'Ataque'};
const validLeagues=new Set(['BRA3','BRA4']);
const isHistoricalYear=y=>Number.isInteger(Number(y))&&Number(y)>=2020&&Number(y)<=2025;
export const emptyCbfClubCatalog=()=>({schemaVersion:1,clubs:{},rosters:{}});
let catalogPromise=null;
const files=new Map();
async function packed(path) {
  const res=await fetch(path);if(!res.ok)throw Error('Catálogo CBF indisponível');
  const bytes=new Uint8Array(await res.arrayBuffer());
  const text=bytes[0]===31&&bytes[1]===139?await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text():new TextDecoder().decode(bytes);
  return JSON.parse(text);
}
export function loadHistoricalCbfCatalog(){
  if(!catalogPromise)catalogPromise=fetch(catalogUrl).then(r=>{if(!r.ok)throw Error('Catálogo CBF indisponível');return r.json()}).then(x=>{
    if(x.schemaVersion!==1||!x.clubs||!x.rosters)throw Error('Catálogo CBF inválido');return x;
  }).catch(e=>{catalogPromise=null;throw e});
  return catalogPromise;
}
export function historicalCbfMeta(catalog,club,year){
  if(!isHistoricalYear(year))return null;
  const found=[...validLeagues].map(l=>catalog?.rosters?.[[String(club),Number(year),l].join('|')]).filter(Boolean);
  return found.length===1?found[0]:null;
}
export function historicalCbfClubIds(catalog,year,league){
  if(!isHistoricalYear(year)||!validLeagues.has(league))return [];
  return Object.values(catalog?.rosters||{}).filter(r=>r.season===Number(year)&&r.league===league).map(r=>r.clubId);
}
export function buildCbfRoster(meta,rows,{isTccLinked=()=>false,displayName=(r)=>r.name}={}){
  if(!meta?.historicalCbf||!validLeagues.has(meta.league)||!isHistoricalYear(meta.season))throw Error('Recorte CBF inválido');
  if(!Array.isArray(rows))throw Error('Arquivo CBF inválido');
  const matches=rows.filter(r=>r.club===meta.sourceName);
  if(matches.length!==meta.relatedCount)throw Error('Quantidade de atletas CBF diverge do manifesto');
  const seen=new Set();
  const players=matches.map(r=>{
    const sid=String(r.sourceId),rawId=String(r.id);
    if(r.season!==meta.season||r.league!==meta.league||r.source!=='CBF'||r.sourceFile!==meta.sourceFile||!/^cbf:\d+$/.test(sid)||seen.has(sid)||r.score!==null||!r.descriptiveOnly)throw Error('Identidade ou recorte divergente: '+sid);
    seen.add(sid);
    const identity=!!r.identityVerified&&/^\d+$/.test(rawId),quarantined=!identity&&rawId!==sid,id=identity?rawId:sid;
    const macro=macroCodes[r.macro]||null,role=r.role||null;
    const market=quarantined?null:asOfMarket(meta.season,[r.marketReference]);
    const originalName=r.sourceName||r.name,name=String(displayName({...r,id,identityVerified:identity})||r.name);
    return {id,sourceId:sid,sourcePlayerId:sid,canonicalTmId:identity?id:null,name,displayName:name,originalName,season:r.season,league:r.league,club:meta.sourceName,
      positionMacro:macro,macro:r.macro||null,positionGroup:groupNames[macro]||'Posição não confirmada',
      profilePosition:role?{role,type:'histórico',macro,year:r.season,source:'Recorte histórico verificado V116, não escalação confirmada'}:null,
      games:r.games,starts:r.starts,minutes:r.minutes,goals:r.goals,assists:r.assists,photo:quarantined?null:r.photo||null,source:'CBF',sourceScope:meta.sourceScope,
      profileBirth:quarantined?null:r.dateOfBirth||null,tccLinked:identity&&isTccLinked(id),identitySource:identity?'ID canônico verificado em V116':null,
      latestMarket:market,marketReferenceAsOf:market,sourceFile:r.sourceFile,sourceOrdinal:r.sourceOrdinal,observationKey:r.observationKey,historicalCbf:true,identityVerified:identity,identityQuarantined:quarantined,
      valid:Boolean((r.games||0)>0&&macro)};
  });
  return {...meta,players,linkedCount:players.filter(x=>x.tccLinked).length,identityCount:players.filter(x=>x.identityVerified).length,photoCount:players.filter(x=>x.photo).length,marketCount:players.filter(x=>x.latestMarket).length};
}
export async function loadHistoricalCbfRoster(meta,options={}){
  if(!meta?.historicalCbf||!validLeagues.has(meta.league)||!isHistoricalYear(meta.season))throw Error('Recorte CBF inválido');
  const fname=meta.league+'-'+meta.season+'.json.gz';
  if(fname!==meta.overlayFile)throw Error('Ponteiro de arquivo CBF divergente');
  if(!files.has(fname))files.set(fname,packed('./historical-overlays/list/'+fname).catch(e=>{files.delete(fname);throw e}));
  const [j,registry]=await Promise.all([files.get(fname),loadCbfMetadata()]);
  // Apply verified canonical display name first; official historical alias supplements only unresolved names.
  const rows=(j.players||[]).map(r=>{const old=r.name,n=options.displayName?.(r)||old;const q=n!==old?{...r,name:n,sourceName:old,displayNameEvidence:'Identidade canônica previamente comprovada'}:r;const x=applyCbfMetadata(q,registry);return x;});
  return buildCbfRoster(meta,rows,{...options,displayName:r=>r.name});
}
