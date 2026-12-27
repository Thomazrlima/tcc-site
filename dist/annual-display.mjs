import {verifiedTechnicalCounts} from './technical-counts.mjs';
// Read-model only; pass these four fields together. Never merge starts or other fields across sources.
export function annualFotMobSummary(raw,candidate,payload,policy){
 const x=verifiedTechnicalCounts(raw,candidate,payload),alt=x?.fotmobAlternate;if(!alt||!['BRA1','BRA2'].includes(raw.league)||raw.season!==2026||raw.source!=='current2026'||raw.clubIds?.length!==1||alt.phase!==raw.league||alt.providerSeason!=='2026')return null;
 const k=[raw.league,raw.id,candidate.canonicalClubId].join('|'),s=policy?.classifications?.[k];if(!s||s.mode!=='annualFotMobDisplay'||s.cbfClubCount!==1||s.fotmobClubCount!==1||s.league!==raw.league||s.id!==String(raw.id)||s.clubId!==String(raw.clubIds[0])||s.fotmobId!==alt.playerId||s.fotmobTeamId!==alt.teamId||!s.cbfId||!Array.isArray(raw.sourceIds)||!raw.sourceIds.includes(s.cbfId)||raw.sourceIds.filter(v=>String(v).startsWith('cbf:')).length!==1)return null;
 if([alt.games,alt.minutes,alt.goals,alt.assists].some(v=>!Number.isInteger(v)||v<0))return null;
 return {sourceLabel:'FotMob · 2026',games:alt.games,minutes:alt.minutes,goals:alt.goals,assists:alt.assists};
}
