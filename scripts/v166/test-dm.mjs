import assert from 'node:assert/strict';
import {data166 as data} from './new/dm-equivalence-v166-data.mjs';
import {applyDM166,dmIndex166,dmBridgeOnly166} from './new/dm-equivalence-v166.mjs';
const idx={candidates:{}};let neg=0,ok=[];
for(const q of Object.values(data.records)){
 const r={id:q.id,league:q.league,name:q.name,role:q.role,clubIds:[q.clubId],sourceIds:q.sourceIds,dateOfBirth:q.dob,season:2026,current:true,games:q.siteGames,minutes:q.siteMinutes,goals:q.siteGoals,assists:q.providerAssists,yellows:q.stats.yellows,reds:q.stats.reds};
 for(const alt of [undefined,q.stats]){
  const x=applyDM166({...r,espnAlternate:alt});
  assert.equal(x.dmVerified166,true);assert.equal(x.minutes,q.siteMinutes);assert.equal(x.games,q.siteGames);assert.equal(x.goals,q.siteGoals);assert.equal(x.assists,q.providerAssists);
  const f=dmBridgeOnly166(idx,x,{mode:'general'});assert.ok(f);assert.ok(Math.abs(f.score-q.general)<1e-9);assert.equal(f.role,'DM');assert.equal(f.bridgeValues.length,6);assert.equal(f.comparison,null);assert.equal(dmBridgeOnly166(idx,x,{mode:'club',role:'DM'}),null);assert.equal(Object.keys(dmIndex166([x])).length,1);
  for(const v of [{id:'bad'},{league:'BRA1'},{season:2025},{current:false},{name:'bad'},{role:'Central Midfield'},{clubIds:['bad']},{sourceIds:['bad']},{dateOfBirth:'1900-01-01'},{minutes:q.siteMinutes+1},{games:q.siteGames+1},{goals:q.siteGoals+1},{assists:q.providerAssists+1},{shots:999},{yellows:999},{espnAlternate:{...q.stats,minutes:q.providerMinutes+1}},{espnAlternate:{...q.stats,total:1,passes:999}}]){
   const z={...r,...v};assert.equal(applyDM166(z),z);neg++;
  }
  for(const v of [{dmVerified166:false},{id:'bad'},{league:'BRA1'},{season:2025},{current:false},{role:'Central Midfield'},{clubIds:['bad']},{sourceIds:['bad']},{dateOfBirth:null},{espnAlternate:{...q.stats,goals:q.providerGoals+1}},{minutes:q.siteMinutes+1}]){
   assert.equal(dmBridgeOnly166(idx,{...x,...v},{mode:'general'}),null);neg++;
  }
  assert.equal(dmBridgeOnly166({candidates:{[q.league+'|'+q.id+'|'+q.clubId]:{}}},x,{mode:'general'}),null);neg++;
 }
 ok.push([q.name,q.general]);
}
console.log({ok,negative:neg,contextGenerated:false});
