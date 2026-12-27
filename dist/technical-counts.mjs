// Must be called *after* resolveCandidate with its exact canonical score key.
// Display-only. Do not persist returned values into official raw data or feed score/financial recalculation.
const count=v=>Number.isInteger(v)&&v>=0;
export function verifiedTechnicalCounts(raw,candidate,artifact){
 if(!raw?.current||raw.season!==2026||!candidate||!Array.isArray(raw.clubIds)||!raw.clubIds.map(String).includes(String(candidate.canonicalClubId))||String(raw.id)!==String(candidate.canonicalId))return null;
 const key=[raw.league,raw.id,candidate.canonicalClubId].join('|'),p=artifact?.patches?.[key];
 if(!p||p.id!==String(raw.id)||p.league!==raw.league||p.clubId!==String(candidate.canonicalClubId)||p.fotmobPhase!==candidate.phase||p.fotmobPhase.split('-')[0]!==raw.league||p.fotmobId!==String(candidate.player)||p.fotmobTeamId!==String(candidate.team)||p.minutes!==candidate.minutes||raw.source!==p.originalSource||raw.games!==p.originalGames||raw.minutes!==p.originalMinutes||!Number.isInteger(p.games)||p.games<1||!Number.isInteger(p.minutes)||p.minutes<1)return null;
 if(raw.fotmobPhase&&raw.fotmobPhase!==p.fotmobPhase||raw.fotmobId&&String(raw.fotmobId)!==p.fotmobId||raw.fotmobTeamId&&String(raw.fotmobTeamId)!==p.fotmobTeamId||raw.fotmobProviderSeason&&raw.fotmobProviderSeason!==p.providerSeason)return null;
 for(const f of ['goals','assists'])if(p[f]!=null&&(!count(p[f])||!Array.isArray(p.evidence?.[f])||!p.evidence[f].length||!p.evidence[f].every(e=>artifact.sourceManifest?.[e]?.sha256&&artifact.sourceManifest?.[e]?.url?.startsWith('https://')&&artifact.sourceManifest[e].sourceSeason===p.providerSeason)))return null;
 if(!count(p.goals)&&!count(p.assists))return null;
 if(p.mode==='fillExactFotMob'){
   if(raw.source!=='current2026fotmob'||raw.clubIds.length!==1||raw.fotmobPhase!==p.fotmobPhase||String(raw.fotmobId)!==p.fotmobId||String(raw.fotmobTeamId)!==p.fotmobTeamId||raw.fotmobProviderSeason!==p.providerSeason||raw.games!==p.games||raw.minutes!==p.minutes)return null;
   if(['goals','assists'].some(f=>raw[f]!=null&&p[f]!=null&&raw[f]!==p[f]))return null;
   const fill={};for(const f of p.missingInDisplay)if(['goals','assists'].includes(f)&&raw[f]==null&&count(p[f]))fill[f]=p[f];return Object.keys(fill).length?{mode:p.mode,fill,fotmobAlternate:null}:null;
 }
 if(p.mode!=='separateFotMob')return null;
 return {mode:p.mode,fill:null,fotmobAlternate:{provider:'FotMob',season:2026,providerSeason:p.providerSeason,phase:p.fotmobPhase,playerId:p.fotmobId,teamId:p.fotmobTeamId,clubId:p.clubId,club:candidate.club,games:p.games,minutes:p.minutes,goals:p.goals,assists:p.assists,evidence:p.evidence}};
}
