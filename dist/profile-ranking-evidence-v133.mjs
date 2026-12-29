// Source-coherent fallback: render verified FotMob input metrics, never score or percentiles.
// Keep the source phase and exposure distinct from annual/other-club observations.
const mapping={goals:'goals_p90',assists:'assists_p90',xg:'xg_p90',xa:'xa_p90',shotsOn:'shots_on_target_p90',passes:'accurate_passes_p90',longPasses:'accurate_long_balls_p90',lineBreak:'line_breaking_passes_p90',chances:'chances_created_p90',bigChances:'big_chances_created_p90',dribble:'dribbles_won_p90',boxTouches:'opposition_box_touches_p90',tackles:'tackles_p90',interceptions:'interceptions_p90',recoveries:'recoveries_p90',clearances:'clearances_p90',finalThirdRecoveries:'final_third_recoveries_p90',saves:'saves_p90',goalsPrevented:'goals_prevented_p90',claims:'high_claims_p90',sweeper:'sweeper_actions_p90',savePct:'save_pct'};
const priorVerified=new Set(['source player ID, exact DOB, normalized name, current profile team ID equals ranked team ID; canonical unique club alias and DOB','Profile ID, name, DOB and primary club exact','Exact ID/name/DOB plus career history club-season-tournament and appearances equal to ranking. Current primaryTeam differs; only ranking accepted.']);
export function rankingTechnicalRecords(id,h,profiles,ranking,rows=[]){
 const key=h.league+'|'+String(id),clubs=[...new Set((h.clubs||h.clubIds||[]).map(String))];
 if(h.season!==2026||!clubs.length)return profiles;
 const existing=(profiles[key]||[]).slice();
 for(const clubId of clubs){
  const c=ranking?.candidates?.[key+'|'+clubId];
  if(!c||String(c.canonicalId)!==String(id)||String(c.canonicalClubId)!==clubId||typeof c.player!=='string'||!/^[1-9]\d*$/.test(c.player)||(!c.identitySha256&&!priorVerified.has(c.evidence))||c.phase!==c.verifiedPhase||c.phase.split('-')[0]!==h.league||!(c.minutes>0))continue;
  const corroborated=rows.filter(r=>String(r.id)===String(id)&&r.league===h.league&&r.season===2026&&r.clubIds?.map(String).includes(clubId)&&r.fotmobPhase===c.phase&&String(r.fotmobId)===c.player&&(!r.fotmobTeamId||String(r.fotmobTeamId)===String(c.team))&&r.minutes===c.minutes);
  const same=existing.find(r=>String(r.clubId)===clubId&&String(r.providerId)===c.player&&r.phase===c.phase&&r.minutes===c.minutes);
  const metrics={};
  for(const [src,dst] of Object.entries(mapping))if(Number.isFinite(c.detail?.values?.[src]))metrics[dst]={v:c.detail.values[src],unit:src==='savePct'?'%':'/90'};
  if(!Object.keys(metrics).length)continue;
  if(same){const i=existing.indexOf(same);existing[i]={...same,metrics:{...metrics,...same.metrics}};continue}
  const games=corroborated.length===1?corroborated[0].games:h.fotmobPhase===c.phase&&h.minutes===c.minutes&&clubs.length===1?h.games:null;
  const phaseLabel=corroborated.length===1?corroborated[0].fotmobProviderSeason:null;
  existing.push({providerId:c.player,clubId,phase:c.phase,phaseLabel:phaseLabel||('2026 · '+c.phase),minutes:c.minutes,games:Number.isFinite(games)?games:null,link:'https://www.fotmob.com/players/'+c.player,metrics,exactExposure:true,fromRankingEvidence:true});
 }
 return existing.length?{[key]:existing}:profiles;
}
