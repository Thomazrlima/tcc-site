import assert from 'node:assert/strict';
import {parseBudget,formatBudget} from '../dist/budget-format.mjs';
for(const [s,n] of [['300 mil',300000],['300.000',300000],['300000',300000],['€ 300 mil',300000],['1,25 milhões',1250000],['1 milhão',1000000],['1.250.500',1250500],['0',0]]){assert.equal(parseBudget(s),n);assert.equal(parseBudget(formatBudget(n)),n)}
for(const s of ['abc','-100','1,2,3',''])assert.equal(parseBudget(s),null);
console.log('Budget parse / round-trip: OK');
