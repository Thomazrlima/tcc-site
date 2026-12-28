import {records} from './new/espn-residual-v160-data.mjs';
import {applyESPN160,displayESPN160,repairESPNRoster160} from './new/espn-residual-v160.mjs';
import {coherentDisplayRecord,currentMicro} from './new/current-observations.mjs';
import assert from 'node:assert/strict';
let checks=0,neg=0,roster=0,metric=0;
for(const x of Object.values(records)){
 const r={league:x.league,id:x.id,name:x.name,clubIds:[x.clubId],sourceIds:x.sourceIds,dateOfBirth:x.dob,season:2026,current:true,games:x.siteGames,minutes:x.siteMinutes,goals:x.siteGoals,assists:null,yellows:null,reds:null};
 const row=applyESPN160(r),shown=displayESPN160(row,coherentDisplayRecord(row));
 assert.equal(row.minutes,r.minutes);assert.equal(row.goals,r.goals);assert.equal(row.assists,null);
 assert.equal(shown.minutes,x.stats.minutes);assert.equal(shown.games,x.stats.games);assert.equal(shown.goals,x.stats.goals);assert.equal(shown.assists,x.stats.assists);assert.equal(shown.shots,x.stats.shots);assert.equal(shown.shotsOnTarget,x.stats.shotsOnTarget);assert.equal(shown.yellows,x.stats.yellows);assert.equal(shown.reds,x.stats.reds);assert.equal(shown.displayScope,'ESPN · 2026');
 for(const delta of [{season:2025},{league:'BRA3'},{id:'bad'},{games:r.games+1},{minutes:r.minutes+1},{goals:99},{clubIds:['bad']},{sourceIds:['bad']},{dateOfBirth:'1980-01-01'},{assists:9},{name:'bad'}, {espnAlternate:{season:2026}}]){const a={...r,...delta};assert.strictEqual(applyESPN160(a),a);neg++;}
 const p={sourceId:x.sourceIds[0],games:x.siteGames,minutes:x.siteMinutes,goals:x.siteGoals,assists:null,yellows:null,reds:null,shots:null,shotsOnTarget:null,profileBirth:x.dob},c={league:x.league,clubId:x.clubId,season:2026};
 const a=repairESPNRoster160(p,c);assert.equal(a.minutes,p.minutes);if(x.differingExposure)assert.strictEqual(a,p);else{assert.equal(a.assists,x.stats.assists);assert.equal(a.goals,p.goals);roster++;}
 for(const z of [{games:p.games+1},{minutes:p.minutes+1},{profileBirth:'1990-01-01'},{identityQuarantined:true},{sourceId:'bad'}]){let t={...p,...z};assert.strictEqual(repairESPNRoster160(t,c),t);neg++}
 if(x.stats.passes>0){assert.ok(Math.abs(currentMicro(row,'passes')-x.stats.passes*90/x.stats.minutes)<1e-9);metric++;}
 if(x.stats.duels>0){assert.ok(Math.abs(currentMicro(row,'duelSuccess')-x.stats.duelsWon*100/x.stats.duels)<1e-9);metric++;}
 if(x.stats.shots>0){assert.ok(Math.abs(currentMicro(row,'conversion')-x.stats.goals*100/x.stats.shots)<1e-9);metric++;}
 checks++;
}
console.log({positive:checks,negative:neg,roster,advancedMetricChecks:metric});
