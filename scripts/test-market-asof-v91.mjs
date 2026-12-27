import {test} from 'node:test';
import assert from 'node:assert/strict';
import {asOfMarket,marketReferenceLabel} from '../dist/asof-market.mjs';
import {filterByMarketYear,marketRecord} from '../dist/market-period.mjs';
test('last recorded price carries forward with original date and source, never future',()=>{
 const obs=[{date:'2025-10-10',value:250000,source:'Transfermarkt'},{date:'2027-01-02',value:1},{date:'2026-12-31',value:2}];
 const v=asOfMarket(2026,obs);assert.equal(v.value,250000);assert.equal(v.date,'2025-10-10');assert.equal(v.carriedForward,true);assert.match(marketReferenceLabel(v),/2025/);
 assert.equal(asOfMarket(2024,obs),null);
});
test('new valuation replaces old without writing a fictional price or time',()=>{
 const obs=[{date:'2025-10-10',value:200000},{date:'2026-05-01',value:400000}];
 assert.equal(asOfMarket(2025,obs).value,200000);assert.equal(asOfMarket(2026,obs).value,400000);
 assert.equal(filterByMarketYear([{id:'a'}],2026,300000,{}, {a:obs}).length,0);
});
test('same-day conflict excluded and no zero imputation',()=>{
 assert.equal(asOfMarket(2026,[{date:'2025-01-01',value:100},{date:'2026-01-01',value:200},{date:'2026-01-01',value:300}]),null);
 assert.equal(asOfMarket(2026,[{date:'2026-01-01',value:0}]),null);
 assert.equal(asOfMarket(2026,[{date:'2026-01-01',value:200,conflict:true}]),null);
 assert.equal(asOfMarket(2026,[{date:'2025-01-01',value:100},{date:'2026-01-01',value:null,conflict:true}]),null);
});
test('2025 original TCC target is preserved separately from application latest reference',()=>{
 const r={id:'a',value:175000,valuationDate:'2025-09-01',estimate:300000};
 assert.equal(marketRecord(r,2025,{}, {a:[{date:'2025-12-01',value:125000}]}).value,125000);
 assert.equal(r.value,175000);
 assert.equal(r.estimate,300000);
});
test('valor muito antigo permanece consultável, mas não comprova elegibilidade financeira de 2026',()=>{
 const histories={a:[{date:'2024-06-01',value:100000}]},r={id:'a'};
 assert.equal(marketRecord(r,2026,{},histories).value,100000);
 assert.equal(filterByMarketYear([r],2026,300000,{},histories).length,0);
});
