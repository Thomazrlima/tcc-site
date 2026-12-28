export function seasonOnly(index,row,options={},data){
 if(options.role||options.mode&&options.mode!=='general'||row.season!==2026||row.fotmobTeamId||row.fotmobPhase||!Array.isArray(row.clubIds))return null
 const {league,season,id}=row,s=data[[league,season,id].join('|')]
 if(!s||s.league!==league||s.id!==String(id)||s.season!==season||row.minutes!==s.siteMinutes||row.games!==s.siteGames||s.minutes<600||!Number.isFinite(s.general)||s.general<0||s.general>100)return null
 if(row.fotmobId&&String(row.fotmobId)!==s.providerId)return null
 if(JSON.stringify(row.clubIds.map(String).sort())!==JSON.stringify(s.clubIds)||s.clubIds.some(c=>index.candidates[[league,id,c].join('|')]))return null
 return {score:s.general,neutralCorrection:s.neutralCorrection,minutes:s.minutes,games:s.games,role:null,seasonOnly:true,sourcePhase:league,verifiedPhase:league,source:'FotMob 2026 · geral da competição · '+s.games+' jogos · '+s.minutes+' min',provisional:s.provisional,comparison:null}
}
