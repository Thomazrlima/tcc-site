import assert from 'node:assert/strict';
import {keeperCardSummary as f} from './new/keeper-card-v170.mjs';
const row={id:'1',role:'Goalkeeper',current:true,season:2026,league:'BRA1',clubIds:['2'],games:10,minutes:901,goals:0,assists:0};
const d={games:10,minutes:901};
const g={season:2026,valid:true,games:10,minutes:900,saves:37,savePct:75.51};
assert.deepEqual(f({...row,keeper2026:g},d),{games:10,minutes:900,saves:37,savePct:75.51,scope:'ESPN · 2026'});
assert.deepEqual(f(row,d),{...d,saves:null,savePct:null,scope:null});
for(const patch of [{valid:false},{season:2025},{games:0},{minutes:0},{saves:null,savePct:null},{saves:-1,savePct:110}])assert.deepEqual(f({...row,keeper2026:{...g,...patch}},d),{...d,saves:null,savePct:null,scope:null});
assert.deepEqual(f({...row,keeper2026:{...g,saves:0,savePct:0}},d),{games:10,minutes:900,saves:0,savePct:0,scope:'ESPN · 2026'});
assert.equal(f({...row,role:'Centre-Forward',keeper2026:g},d),null);assert.equal(f({...row,season:2025,keeper2026:g},d),null);
const q={valid:true,season:2026,games:10,minutes:900,goals:0,saves:37,goalsConceded:12};
assert.deepEqual(f(row,d,{'2|2026|BRA1|1':q}),{games:10,minutes:900,saves:37,savePct:37/49*100,scope:'ESPN · 2026'});
for(const p of [{season:2025},{games:11},{goals:1},{valid:false}])assert.deepEqual(f(row,d,{'2|2026|BRA1|1':{...q,...p}}),{...d,saves:null,savePct:null,scope:null});
assert.deepEqual(f({...row,clubIds:['2','3']},d,{'2|2026|BRA1|1':q}),{...d,saves:null,savePct:null,scope:null});
console.log('16 keeper evidence/role/scope/zero/null tests passed')
