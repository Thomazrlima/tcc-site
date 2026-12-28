import assert from 'node:assert/strict';
import {evidence as q} from './new/rodinei-equivalence-v165-data.mjs';
import {applyRodinei165,rodineiBridgeOnly,mergeRodinei165,rodineiIndex165} from './new/rodinei-equivalence-v165.mjs';
import {coherentDisplayRecord} from './new/current-observations.mjs';
import {displayESPN160} from './new/espn-residual-v160.mjs';
const r={id:q.id,league:q.league,name:q.nameExpected,role:q.registeredRole,clubIds:[q.clubId],sourceIds:q.sourceIds,minutes:q.siteMinutes,games:q.siteGames,goals:q.siteGoals,assists:null,season:2026,current:true};
const raw=applyRodinei165(r),idx={candidates:{}},shown=displayESPN160(raw,coherentDisplayRecord(raw));
assert.equal(raw.goals,0);assert.equal(raw.minutes,1088);assert.equal(raw.assists,null);assert.equal(shown.goals,0);assert.equal(shown.minutes,1049);assert.equal(shown.assists,1);
for(const row of [raw,shown]){const v=rodineiBridgeOnly(idx,row,{mode:'general'});assert.ok(v);assert.ok(Math.abs(v.score-q.general)<1e-6);assert.ok(v.bridgeOnly);assert.equal(v.comparison,null);assert.equal(rodineiBridgeOnly(idx,row,{mode:'club',role:'LD'}),null);}
let negatives=0;for(const d of [{name:'wrong'},{id:'other'},{season:2025},{clubIds:['wrong']},{sourceIds:['wrong']},{dateOfBirth:'1990-01-01'},{games:14},{minutes:1029},{goals:3},{role:'Centre-Forward'},{assists:9},{current:false},{espnAlternate:{valid:true}}]){const p={...r,...d};assert.strictEqual(applyRodinei165(p),p);negatives++;}
for(const d of [{name:'wrong'},{id:'other'},{season:2025},{clubIds:['wrong']},{sourceIds:['wrong']},{dateOfBirth:'1990-01-01'},{games:14},{minutes:1029},{goals:3},{role:'Centre-Forward'},{current:false},{espnAlternate:{valid:true}}]){assert.equal(rodineiBridgeOnly(idx,{...raw,...d},{mode:'general'}),null);negatives++;}
const known=applyRodinei165({...r,assists:1,shots:7,shotsOnTarget:1,yellows:2,reds:0});assert.equal(known.assists,1);assert.equal(coherentDisplayRecord(known).minutes,1088);assert.equal(rodineiIndex165([known])['221|2026|BRA1|185966'].minutes,1049);assert.equal(rodineiBridgeOnly(idx,known,{mode:'general'}).score,q.general);
assert.equal(rodineiBridgeOnly({candidates:{[q.league+'|'+q.id+'|'+q.clubId]:{}}},raw,{mode:'general'}),null);negatives++;
const t={};mergeRodinei165(t,'BRA1');mergeRodinei165(t,'BRA1');assert.equal(t['BRA1|185966'].length,1);
console.log({score:q.general,negative:negatives,profileMetrics:Object.keys(t['BRA1|185966'][0].metrics).length,contextGenerated:false});
