import fs from 'node:fs';import assert from 'node:assert/strict';import {test} from 'node:test';import {calibrationIndex} from '../dist/league-calibration.mjs';
const load=f=>JSON.parse(fs.readFileSync(new URL('../dist/'+f+'.json',import.meta.url)));
const c=load('league-calibration-v99'),base=load('league-calibration'),d=load('data').players;
test('baseline preserved, Argentine assist near 1',()=>{assert.deepEqual(c.originalTcc,base.tcc);assert(c.tcc.assists.ARG.factor>.98&&c.tcc.assists.ARG.factor<1.02);assert.deepEqual(c.tcc.prior,base.tcc.prior);assert.deepEqual(c.cbf,base.cbf);assert(calibrationIndex(d,c.tcc).size>1000)});
test('all 12 estimates documented without inventing operational coefficients',()=>{assert.equal(Object.keys(c.extendedResearch.independentTM.metrics.goals.factors).length,12);for(const l of ['MEX1','COL1','ECU1','BOL1','URU1','BRA3','BRA4'])assert.equal(c.tcc.assists[l],undefined)});
