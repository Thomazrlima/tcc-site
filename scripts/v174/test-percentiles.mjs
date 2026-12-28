import assert from 'node:assert/strict';import fs from 'node:fs';
import {selectPercentiles,percentileBand,renderPercentileReadout} from './new/percentile-readout-v174.mjs';
const cases=JSON.parse(fs.readFileSync('../halftime-casecards-v171/actual-runtime.json'));
let n=0;
assert.equal(percentileBand(0),'low');assert.equal(percentileBand(100/3),'low');assert.equal(percentileBand(100/3+.001),'mid');assert.equal(percentileBand(200/3-.001),'mid');assert.equal(percentileBand(200/3),'high');assert.equal(percentileBand(100),'high');for(const v of [null,undefined,NaN,Infinity,-1,101,'99'])assert.equal(percentileBand(v),null);n+=13;
for(const r of cases){const c=r.candidate;if(!c)continue;for(const role of Object.keys(c.roles||{})){
 const s=selectPercentiles(c,role);if(!s)continue;const m=[...s.featured,...s.remaining];assert.equal(new Set(m.map(x=>x.key)).size,m.length);assert.equal(s.featured.length,Math.min(4,m.length));assert.equal(s.count,m.length);
 for(const k of m){assert.equal(k.percentile,c.detail.roles[role][k.key]);assert.equal(k.value,c.detail.values[k.key]);assert.equal(k.band,percentileBand(k.percentile));n+=3}
 assert(renderPercentileReadout(c,role,x=>x).includes('Indicadores da função'));n+=4
}}
const m=cases.find(x=>x.id==='1184570').candidate,k=cases.find(x=>x.id==='653348').candidate;
assert.deepEqual(selectPercentiles(m,'CF').featured.map(x=>[x.key,x.band]),[['goals','high'],['xg','high'],['xa','low'],['passes','low']]);
assert.deepEqual(selectPercentiles(k,'FB').featured.map(x=>[x.key,x.band]),[['xa','high'],['interceptions','low'],['longPasses','mid'],['chances','mid']]);n+=2;
for(const c of [null,{}, {...k,minutes:0},{...k,phase:null},{...k,roles:{}},{...k,detail:{values:{xa:null},roles:{FB:{xa:100}}}},{...k,detail:{values:{xa:1},roles:{FB:{xa:101}}}}]){assert.equal(selectPercentiles(c,'FB'),null);assert.equal(renderPercentileReadout(c,'FB',x=>x),'');n+=2}
assert.equal(selectPercentiles(k,'CF'),null);n++;
const html=renderPercentileReadout({...k,phase:'BRA1'},'FB',()=>'<script>bad</script>');assert(!html.includes('<script>'));n++;
console.log(n+' assertions pass');
