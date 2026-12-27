import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {projectionIndex,projectionFor} from '../dist/research-projection-v98.mjs';
import {clubMembership,eligibleForClub} from '../dist/club-eligibility.mjs';
import {marketRecord} from '../dist/market-period.mjs';
const read=f=>JSON.parse(fs.readFileSync(new URL('../dist/'+f+'.json',import.meta.url)));
const prev=read('research-2027-h1-projections'),raw=read('research-2027-h1-projections-v98'),idx=projectionIndex(raw);
const rows=[...read('current-players-2026').players,...read('current-latam-tactical-2026').players];
const m=clubMembership(rows),h=read('market-asof-history'),hist={...h.players};for(const [a,b] of Object.entries(h.aliases||{}))hist[a]=h.players[b];
const market=read('current-market-index').players;
test('713 existing projections unchanged, 47 verified transferred athletes added',()=>{
 assert.equal(raw.n,760);
 assert.deepEqual(raw.players.slice(0,713),prev.players);
 assert.equal(new Set(raw.players.map(x=>x.id)).size,760);
 for(const x of raw.players.slice(713)){
  assert.equal(x.method,'V98-H1-market-transfer-exploratory');
  const stints=rows.filter(r=>String(r.id)===x.id); assert.equal(stints.length,2);
  for(const r of stints){const p=projectionFor(idx,r,2026,marketRecord(r,2026,market,hist));assert(p,x.id+' '+r.league);assert.equal(p.forecastMedianEUR,x.forecastMedianEUR);}
 }
});
test('Perotti retains one financial projection across league records; no projection in 2025',()=>{
 const perotti=rows.filter(r=>r.id==='432959');
 assert.equal(perotti.length,2);
 for(const r of perotti){const ref=marketRecord(r,2026,market,hist);assert.equal(ref.value,900000);assert.equal(projectionFor(idx,r,2026,ref).forecastMedianEUR,863000);assert.equal(projectionFor(idx,r,2025,ref),null);}
});
test('recruitment excludes all verified clubs of player in selected season, not global consultation',()=>{
 for(const r of rows){for(const c of m.get(String(r.id))||[]){assert.equal(eligibleForClub(r,c,m),false);}}
 const p=rows.find(r=>r.id==='432959');
 for(const club of ['8718','17776'])assert.equal(eligibleForClub(p,club,m),false);
 assert.equal(eligibleForClub(p,'other',m),true);
 assert.equal(eligibleForClub(p,null,m),true);
});
