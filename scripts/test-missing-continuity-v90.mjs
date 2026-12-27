import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {calibratedRates,calibrationIndex,adjustedOrder} from '../dist/league-calibration.mjs';
import {coherentDisplayRecord} from '../dist/current-observations.mjs';
const read=f=>JSON.parse(fs.readFileSync(new URL('../dist/'+f,import.meta.url)));
const row=read('current-players-2026.json').players.find(x=>x.id==='612340');const g=coherentDisplayRecord(row),cal=read('league-calibration.json').tcc;
test('Gustavo: ESPN explicit zero assists is observed, missing starts is not zero',()=>{assert.equal(row.assists,null);assert.equal(g.games,36);assert.equal(g.minutes,2664);assert.equal(g.goals,15);assert.equal(g.assists,0);assert.equal(g.starts,null);assert.equal(calibratedRates(g,cal)?.starts,null)});
test('no missing continuity percentile, but preserve goals and assists',()=>{const rows=[...read('current-players-2026.json').players,...read('current-latam-tactical-2026.json').players].map(coherentDisplayRecord);const i=calibrationIndex(rows,cal),p=i.get(g.league+'|'+g.id);assert(Number.isFinite(p.points[0]));assert(Number.isFinite(p.points[1]));assert.equal(p.points[2],null);assert.equal(adjustedOrder([g],i,[55,35,10])[0].calibrated,null);assert(Number.isFinite(adjustedOrder([g],i,[50,50,0])[0].calibrated.score));});
