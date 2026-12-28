import {repairData} from './role-repair-v144-data.mjs';
const key=r=>r.league+'|'+r.id;
const identities=new Map(repairData.cases.map(x=>[x.league+'|'+x.oldId,x]));
const positions=new Map(repairData.roles.map(x=>[key(x),x]));
const matches=(r,x)=>r&&r.season===2026&&r.current&&r.name===x.name&&r.clubIds?.length===1&&String(r.clubIds[0])===x.clubId&&x.sourceIds.every(s=>r.sourceIds?.includes(s))&&r.games===x.games&&r.minutes===x.minutes&&r.goals===x.goals;
export function repairIdentity(r,market,history){
 const x=identities.get(key(r));if(!x||!matches(r,x))return r;
 const ref={date:x.marketDate,value:x.marketValue,source:'Transfermarkt · perfil individual com identidade verificada',sourceUrl:x.tmUrl,transfermarktId:x.id,referenceYear:2026,carriedForward:!x.marketDate.startsWith('2026')};
 market[x.id]=ref;history[x.id]=[...(history[x.id]||[]).filter(a=>a.date!==ref.date),ref];
 // The old identifier is not silently inherited. Quarantine dependent source statistics.
 return {...r,id:x.id,canonicalTmId:x.id,transfermarktId:x.id,role:x.role,roleEvidence:'registered',roleSource:'FotMob · cadastro e recorte verificado',roleReference:'https://www.fotmob.com/players/'+x.candidate.player+'/',dateOfBirth:x.cbfDob,canonicalBirth:x.dob,birthEvidence:{cbf:x.cbfDob,transfermarkt:x.dob,cbfUrl:x.cbfUrl,tmUrl:x.tmUrl},age:x.age,assists:x.assists,shots:null,shotsOnTarget:null,espnAlternate:null,yellows:null,reds:null,cardSources:{yellows:null,reds:null},value:ref.value,valuationDate:ref.date,marketReference:ref,photo:x.photo,scores:null,estimate:null,fit:null,identityEvidence:x.identityEvidence,scope:'CBF 2026 + FotMob no mesmo recorte verificado'};
}
export function repairPosition(r){const x=positions.get(key(r));if(!x||!matches(r,x)||r.role||r.dateOfBirth&&r.dateOfBirth!==x.dob)return r;
 return {...r,role:x.role,macro:x.macro,dateOfBirth:r.dateOfBirth??x.dob,age:r.age??2026-Number(x.dob.slice(0,4)),roleEvidence:'registered',roleSource:'FotMob · cadastro e posição observada',roleReference:x.sourceUrl};}
export function repairRegistry(identities){if(!identities?.links)return;
 for(const x of repairData.cases){const sid=x.sourceIds[0].slice(4),old=identities.links[sid]||{};identities.links[sid]={tm:x.id,api:null,name:x.name,photo:x.photo,dateOfBirth:x.cbfDob,canonicalBirth:x.dob,identitySources:[x.cbfUrl,x.tmUrl,'https://www.fotmob.com/players/'+x.candidate.player+'/'],profilePosition:{role:x.role,macro:'D',type:'cadastro',year:2026,source:'FotMob e CBF'},historicalSeasons:[],historicalPositionOnly:false};if(identities.officialProfiles)identities.officialProfiles[sid]={cbf:sid,alias:x.name,dob:x.cbfDob,url:x.cbfUrl,dobConflict:x.cbfDob!==x.dob,canonicalBirth:x.dob};}}
export function installRepairScores(index,overlay){if(overlay?.version!=='V129')return;for(const [k,c] of [...repairData.cases.map(x=>[x.candidateKey,x.candidate]),...Object.entries(repairData.newScores)]){
 if(index.candidates[k]||overlay.candidates[k]||k!==c.phase.split('-')[0]+'|'+c.canonicalId+'|'+c.canonicalClubId||!c.identitySha256||!Number.isFinite(c.general)||c.minutes<600)continue;index.candidates[k]=c;overlay.candidates[k]=c;
 }}
export function mergeVerifiedProfiles(records,lg){for(const [k,list] of Object.entries(repairData.profiles)){if(!k.startsWith(lg+'|'))continue;const cur=records[k]||[];for(const r of list){const same=cur.filter(q=>String(q.providerId)===String(r.providerId)&&String(q.clubId)===String(r.clubId)&&(q.phase||lg)===r.phase);if(same.length===0){cur.push(r);continue}for(const q of same)if(q.minutes===r.minutes&&q.games===r.games)q.metrics={...r.metrics,...q.metrics};}records[k]=cur;}}
export function verifiedRepairProjection(r,year,ref){const x=repairData.cases.find(c=>c.id===String(r.id)&&c.league===r.league&&c.name===r.name&&c.sourceIds.every(s=>r.sourceIds?.includes(s)));if(+year!==2026||!x?.forecast||String(r.canonicalTmId)!==x.id||ref?.date!==x.marketDate||ref?.value!==x.marketValue)return null;return {...x.forecast,changePct:100*(x.forecast.forecastMedianEUR/x.marketValue-1)};}
export function identityCaseFor(id){return repairData.cases.find(x=>x.id===String(id))??null}
export function repairedBio(id,season){const x=identityCaseFor(id);if(!x||+season!==2026)return {};return {dateOfBirth:x.cbfDob,height:x.id==='994588'?173:171,foot:'right',nationality:'Brasil'};}
