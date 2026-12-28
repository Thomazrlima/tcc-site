import assert from 'node:assert/strict';
import {keeperCardSummary as f} from './new/keeper-card-v171.mjs';
import {keeperFm171 as data} from './new/keeper-fm-v171-data.mjs';
const d={games:8,minutes:720}, base={role:'Goalkeeper',current:true,season:2026,goals:0,assists:0};
const empty={...d,savesP90:null,savePct:null,savesTotal:null,scope:null,source:null};
let tests=0;
for(const p of Object.values(data)){
 const r={...base,id:p.id,league:p.league,clubIds:p.clubIds,games:p.games,minutes:p.minutes,...(p.proof==='exact-phase-primary'?{source:'current2026fotmob',fotmobId:p.providerId,fotmobTeamId:p.providerTeam,fotmobPhase:p.phase,fotmobProviderSeason:p.phaseLabel}:{})};
 const d2=p.proof==='verified-technical-counts'?{...d,fotmobAlternate:{playerId:p.providerId,teamId:p.providerTeam,clubId:p.clubId,phase:p.phase,minutes:p.minutes,games:p.games,providerSeason:p.phaseLabel}}:d;
 const c={roles:{GK:{}},canonicalId:p.id,player:p.providerId,team:p.providerTeam,canonicalClubId:p.clubId,phase:p.phase,verifiedPhase:p.verifiedPhase,latestPhase:p.latestPhase,minutes:p.minutes,games:p.proof&&p.proof!=='candidate-games'?null:p.games,identitySha256:p.identitySha256,detail:{values:{saves:p.savesP90}}};
 assert.deepEqual(f(r,d2,{},c),{games:p.games,minutes:p.minutes,savesP90:p.savesP90,savePct:p.savePct,savesTotal:null,scope:'FotMob · '+p.phaseLabel+(p.clubIds.length>1?' · múltiplos clubes':''),source:'FotMob'});tests++;
 for(const patch of [{player:'wrong'},{team:'wrong'},{canonicalId:'wrong'},{canonicalClubId:'wrong'},{phase:'wrong'},{verifiedPhase:'wrong'},{latestPhase:!p.latestPhase},{minutes:p.minutes+1},{games:p.games+1},{roles:{W:{}}},{identitySha256:'wrong'}]){
  assert.deepEqual(f(r,d2,{}, {...c,...patch}),empty);tests++;
 }
 for(const patch of [{clubIds:['wrong']},{id:'wrong'},{league:'wrong'}]){assert.deepEqual(f({...r,...patch},d2,{},c),empty);tests++}
 if(p.proof){assert.deepEqual(f(r,d2,{}, {...c,detail:{values:{saves:p.savesP90+1}}}),empty);tests++;if(p.proof==='verified-technical-counts'){assert.deepEqual(f(r,d,{},c),empty);tests++;}if(p.proof==='exact-phase-primary'){assert.deepEqual(f({...r,fotmobPhase:'wrong'},d2,{},c),empty);tests++;}}
 assert.equal(f({...r,role:'Centre-Forward'},d2,{},c),null);assert.equal(f({...r,season:2025},d2,{},c),null);tests+=2;
 const g={season:2026,valid:true,games:10,minutes:900,saves:37,savePct:75.51};
 assert.deepEqual(f({...r,keeper2026:g},d2,{},c),{games:10,minutes:900,savesP90:3.7,savePct:75.51,savesTotal:37,scope:'ESPN · 2026',source:'ESPN'});tests++;
}
const z={...base,id:'1',league:'BRA1',clubIds:['2']};
assert.deepEqual(f({...z,keeper2026:{valid:true,season:2026,games:1,minutes:19,saves:0,savePct:null}},d),{games:1,minutes:19,savesP90:0,savePct:null,savesTotal:0,scope:'ESPN · 2026',source:'ESPN'});tests++;
console.log(tests,'tests of exact source identity, phase, role, exposure and ESPN precedence passed');
