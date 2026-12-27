import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {marketRecord} from '../dist/market-period.mjs';
import {projectionIndex,projectionFor} from '../dist/research-projection.mjs';
const load=f=>JSON.parse(fs.readFileSync(new URL('../dist/'+f+'.json',import.meta.url)));
const x=load('market-asof-history'),history={...x.players};
for(const [id,tm] of Object.entries(x.aliases||{})){assert(id.includes(':'));assert(x.players[tm]);history[id]=x.players[tm];}
const raw=load('current-market-index').players;const rows=[...load('current-players-2026').players,...load('current-latam-tactical-2026').players];
test('canonical alias links give CBF price without changing identity or pretending 2025 is 2026',()=>{
 const helton=rows.find(r=>r.sourceIds?.includes('cbf:303187'));assert(helton);const v=marketRecord(helton,2026,raw,history);
 assert.equal(v.value,200000);assert.equal(v.date,'2026-05-19');
 const tadeu=rows.find(r=>r.sourceIds?.includes('cbf:308316'));assert(tadeu);assert.equal(marketRecord(tadeu,2026,raw,history).value,900000);
});
test('all financial views use positive actual dates; 2025–26 coverage reconciles',()=>{
 for(const [file,n,p] of [['BRA1-2026',773,691],['BRA2-2026',797,526],['URU1-2026-auf-observado',680,343],['COL1-2026-espn-observado',462,307],['ECU1-2026-espn-observado',447,297]]){
  const a=load('latam-data/'+file).filter(r=>r[4]>0);assert.equal(a.length,n);assert.equal(a.filter(r=>r[13]>0&&r[14]>='2025-01-01'&&r[14]<='2026-12-27').length,p);
 }
});
test('research projections only remain if dated anchor still matches, no new forecast for aliases',()=>{
 const pi=projectionIndex(load('research-2027-h1-projections'));
 assert.equal(pi.size,713);
 for(const r of rows){const ref=marketRecord(r,2026,raw,history),p=projectionFor(pi,r,2026,ref);if(p){assert.equal(p.priorMarketEUR,ref.value);assert.equal(p.priorMarketDate,ref.date)}}
});
