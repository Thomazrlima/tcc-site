import fs from 'node:fs';import assert from 'node:assert/strict';import {test} from 'node:test';import {currentMicro} from '../dist/current-observations.mjs';import {career2026} from '../dist/career-series.mjs';
const rows=JSON.parse(fs.readFileSync(new URL('../dist/current-players-2026.json',import.meta.url))).players;
test('2026 goalkeeper observations preserve league and ESPN denominator',()=>{
 const available=rows.filter(r=>r.keeper2026?.valid);assert.equal(available.length,68);for(const r of available){const g=r.keeper2026;assert(r.macro==='goleiro'&&g.league===r.league&&g.season===2026);assert(g.minutes>0&&g.minutes<=130*g.games);if(g.savePct!==null)assert(Math.abs(g.savePct-100*g.saves/(g.saves+g.goalsConceded))<1e-9);}
 const muriel=available.find(x=>x.id==='27349');assert(muriel);assert.deepEqual([muriel.keeper2026.saves,muriel.keeper2026.goalsConceded,muriel.keeper2026.cleanSheets],[110,42,9]);assert.equal(currentMicro(muriel,'savesTotal'),110);assert.equal(career2026([], [muriel])[0].keeper2026.saves,110)
});
