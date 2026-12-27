import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {coherentDisplayRecord,currentMicro} from '../dist/current-observations.mjs';
const data=JSON.parse(fs.readFileSync(new URL('../dist/current-players-2026.json',import.meta.url))).players;
test('ESPN alternate display always uses its own games minutes goals assists together',()=>{
 let n=0;for(const r of data){const d=coherentDisplayRecord(r);if(!d.displayScope)continue;n++;assert.deepEqual([d.games,d.minutes,d.goals,d.assists],[r.espnAlternate.games,r.espnAlternate.minutes,r.espnAlternate.goals,r.espnAlternate.assists]);assert.equal(d.cbfPrimary.minutes,r.minutes);assert.equal(r.assists,null)}assert(n>=100)
});
test('current microstats never rely on prior-year records and use coherent denominators',()=>{
 const r=data.find(r=>r.espnAlternate&&r.assists===null&&r.espnAlternate.shots>0);assert(r);assert.equal(currentMicro(r,'conversion'),100*r.espnAlternate.goals/r.espnAlternate.shots);assert.equal(currentMicro(r,'shots'),90*r.espnAlternate.shots/r.espnAlternate.minutes);
 assert.equal(currentMicro({current:true,clubIds:['1'],id:'missing',league:'BRA2'},'passes',{}),null);assert.equal(currentMicro({current:false},'passes',{}),null);
});
