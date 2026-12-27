import {test} from 'node:test';
import assert from 'node:assert/strict';
import {projectedDifference} from '../dist/market-difference.mjs';
test('difference is forecast minus dated observed value, with correct sign',()=>{
 assert.equal(projectedDifference({forecastMedianEUR:2152000,priorMarketEUR:2200000}),-48000);
 assert.equal(projectedDifference({forecastMedianEUR:850000,priorMarketEUR:800000}),50000);
 assert.equal(projectedDifference({forecastMedianEUR:300000,priorMarketEUR:300000}),0);
});
test('no invented difference for absent or invalid values',()=>{
 for (const p of [null,{}, {forecastMedianEUR:100000,priorMarketEUR:0},{forecastMedianEUR:NaN,priorMarketEUR:100000}])assert.equal(projectedDifference(p),null);
});
