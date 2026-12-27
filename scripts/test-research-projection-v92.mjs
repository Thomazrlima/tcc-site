import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {projectionIndex,projectionFor} from '../dist/research-projection.mjs';
import {marketRecord,filterByMarketYear} from '../dist/market-period.mjs';
const read=f=>JSON.parse(fs.readFileSync(new URL('../dist/'+f+'.json',import.meta.url)));
const raw=read('research-2027-h1-projections'),index=projectionIndex(raw),market=read('current-market-index').players,hist=read('market-asof-history').players,rows=[...read('current-players-2026').players,...read('current-latam-tactical-2026').players];
test('all 713 forecasts map to unique verified 2026 anchor and exact league',()=>{
 assert.equal(raw.n,713);assert.equal(index.size,713);
 const eligible=rows.filter(r=>projectionFor(index,r,2026,marketRecord(r,2026,market,hist)));
 assert.equal(eligible.length,713);assert.equal(new Set(eligible.map(r=>String(r.id))).size,713);
});
test('never display future forecast for past season, mismatched league or stale anchor',()=>{
 const x=raw.players[0],r={id:x.id,league:x.league},ref={date:x.priorMarketDate,value:x.priorMarketEUR};
 assert(projectionFor(index,r,2026,ref));assert.equal(projectionFor(index,r,2025,ref),null);
 assert.equal(projectionFor(index,r,2026,{...ref,date:'2025-12-01',carriedForward:true}),null);
 assert.equal(projectionFor(index,r,2026,{...ref,value:ref.value+1}),null);
 assert.equal(projectionFor(index,{...r,league:'BRA4'},2026,ref),null);
});
test('projection never changes price ceiling or candidate eligibility',()=>{
 const budgets=[100000,300000,1000000,3000000];
 for(const budget of budgets){
   const baseline=filterByMarketYear(rows,2026,budget,market,hist);
   const decorated=baseline.map(r=>({...r,researchProjection:projectionFor(index,r,2026,r.marketReference)}));
   assert(decorated.every(r=>r.marketReference.value<=budget));
   assert.deepEqual(decorated.map(r=>r.id),baseline.map(r=>r.id));
 }
});
test('conflicting duplicate or malformed forecast is suppressed',()=>{
 const x=raw.players[0];assert.equal(projectionIndex({...raw,players:[x,x]}).size,0);
 assert.equal(projectionIndex({...raw,players:[{...x,lower90EUR:x.forecastMedianEUR+1}]}).size,0);
});
