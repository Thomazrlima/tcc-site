import assert from 'node:assert/strict';
import {evidence as q} from './new/iago-equivalence-v162-data.mjs';
import {applyIago162,iagoBridgeOnly,mergeIago162} from './new/iago-equivalence-v162.mjs';
import {coherentDisplayRecord} from './new/current-observations.mjs';
import {displayESPN160} from './new/espn-residual-v160.mjs';
const r={id:q.id,league:q.league,name:q.nameExpected,role:q.registeredRole,clubIds:[q.clubId],sourceIds:q.sourceIds,minutes:q.siteMinutes,games:q.siteGames,goals:q.siteGoals,assists:null,season:2026,current:true};
const raw=applyIago162(r),idx={candidates:{}},shown=displayESPN160(raw,coherentDisplayRecord(raw));
assert.equal(raw.goals,2);assert.equal(raw.minutes,1030);assert.equal(raw.assists,null);assert.equal(shown.goals,3);assert.equal(shown.minutes,1036);assert.equal(shown.assists,3);
for(const row of [raw,shown]){const v=iagoBridgeOnly(idx,row,{mode:'general'});assert.ok(v);assert.ok(Math.abs(v.score-q.general)<1e-6);assert.ok(v.partialEquivOnly);assert.equal(v.comparison,null);assert.equal(iagoBridgeOnly(idx,row,{mode:'club',role:'PE'}),null);}
let negatives=0;for(const d of [{name:'wrong'},{id:'other'},{season:2025},{clubIds:['wrong']},{sourceIds:['wrong']},{dateOfBirth:'1990-01-01'},{games:14},{minutes:1029},{goals:3},{role:'Centre-Forward'},{assists:1},{current:false},{espnAlternate:{valid:true}}]){const p={...r,...d};assert.strictEqual(applyIago162(p),p);negatives++;}
for(const d of [{name:'wrong'},{id:'other'},{season:2025},{clubIds:['wrong']},{sourceIds:['wrong']},{dateOfBirth:'1990-01-01'},{games:14},{minutes:1029},{goals:3},{role:'Centre-Forward'},{current:false},{espnAlternate:{valid:true}}]){assert.equal(iagoBridgeOnly(idx,{...raw,...d},{mode:'general'}),null);negatives++;}
assert.equal(iagoBridgeOnly({candidates:{[q.league+'|'+q.id+'|'+q.clubId]:{}}},raw,{mode:'general'}),null);negatives++;
const t={};mergeIago162(t,'BRA2');mergeIago162(t,'BRA2');assert.equal(t['BRA2|900196'].length,1);assert.equal(Object.keys(t['BRA2|900196'][0].metrics).length,9);
console.log({score:q.general,negative:negatives,profileMetrics:9,contextGenerated:false});
