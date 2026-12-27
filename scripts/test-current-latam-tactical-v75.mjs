import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {currentMicro,coherentDisplayRecord} from '../dist/current-observations.mjs';
import {buildTacticalIndex,rankTacticalCandidates} from '../dist/current-tactical-v74.mjs';
import {calibrationIndex} from '../dist/league-calibration.mjs';
import {filterByMarketYear} from '../dist/market-period.mjs';
const read=n=>JSON.parse(fs.readFileSync(new URL('../dist/'+n+'.json',import.meta.url)));
const base=read('current-players-2026').players,extra=read('current-latam-tactical-2026'),rows=[...base,...extra.players],verified={...read('espn-observations-2026-verified'),...extra.observations},cal=read('league-calibration').tcc;
test('LATAM eligibility: verified unique player, club, current exposure and matching Core scope',()=>{
 assert(extra.players.length>=300);assert.equal(new Set(extra.players.map(r=>r.id)).size,extra.players.length);
 const br=new Set(base.map(r=>r.id));
 for(const r of extra.players){assert(!br.has(r.id));assert(['ARG','CLPD','PER1'].includes(r.league));assert(r.minutes>=900);assert.equal(r.season,2026);assert.equal(r.roleEvidence,'registered');assert(r.role&&r.dateOfBirth&&r.clubIds.length===1);assert(r.sourceIds[0].startsWith('espn:'));
 const v=extra.observations[r.clubIds[0]+'|2026|'+r.league+'|'+r.id];assert(v);assert.deepEqual([v.games,v.minutes,v.goals,v.assists],[r.games,r.minutes,r.goals,r.assists]);
 assert.equal(v.sourceUrls.length,r.league==='CLPD'?1:2);if(r.marketReference)assert(r.marketReference.date.startsWith('2026'));
 }
});
test('verified micro rates and current budget use correct scope, no cross-season price',()=>{
 const p=extra.players.find(r=>Number.isFinite(extra.observations[r.clubIds[0]+'|2026|'+r.league+'|'+r.id].passes));assert(p);const q=extra.observations[p.clubIds[0]+'|2026|'+p.league+'|'+p.id];assert.equal(currentMicro(p,'passes',verified),90*q.passes/q.minutes);
 const market=read('current-market-index').players;for(const r of rows)if(r.marketReference&&(!market[r.id]||market[r.id].date<r.marketReference.date))market[r.id]=r.marketReference;
 const pool=filterByMarketYear(rows.filter(r=>r.role==='Centre-Forward'&&r.minutes>=900&&r.age>=18&&r.age<=29),2026,3000000,market);
 assert(pool.some(r=>r.league==='ARG'));assert(pool.every(r=>r.marketReference.value<=3000000&&r.marketReference.date.startsWith('2026')));
 const index=buildTacticalIndex(rows,verified,cal);const team=Object.values(read('espn-team-style-2026').profiles).find(p=>p.clubId==='8718');const ranked=rankTacticalCandidates(pool,team,index);assert(ranked.some(r=>r.league==='ARG'&&r.tacticalFit?.sufficient));
});
test('coherent alternate is eligible for production only if same source denominator',()=>{
 const x=base.find(r=>r.espnAlternate&&r.assists===null&&r.espnAlternate.minutes>=900&&r.espnAlternate.starts!=null);assert(x);const d=coherentDisplayRecord(x);assert.equal(d.minutes,x.espnAlternate.minutes);assert.equal(d.assists,x.espnAlternate.assists);
 const ix=calibrationIndex(rows.map(coherentDisplayRecord),cal);assert(ix.size>0);
});
test('current supplementary biometry has explicit provenance, no invalid units or missing identity',()=>{
 const b=read('current-biometry-2026').players;assert(Object.keys(b).length>=3000);
 for(const p of Object.values(b)){assert(p.dateOfBirth);assert(Array.isArray(p.sources)&&p.sources.length&&p.sources.every(s=>s.startsWith('https://site.api.espn.com/')));if(p.height!=null)assert(p.height>=137&&p.height<=229);if(p.weight!=null)assert(p.weight>=40&&p.weight<=137);}
});
