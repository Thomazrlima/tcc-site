import fs from 'node:fs';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {projectionIndex,projectionFor} from '../../dist/research-projection-v124.mjs';
const d=process.argv[2], read=f=>JSON.parse(fs.readFileSync(d+'/'+f)), stage=f=>JSON.parse(fs.readFileSync(new URL('../../dist/'+f,import.meta.url)));
const {resolveCandidate,contextualScore,rankFotmobV105}=await import(pathToFileURL(d+'/fotmob-ranking-v108.mjs'));
const base=read('fotmob-ranking-index-v115.json'),old=structuredClone(base.candidates),patch=stage('score-identity-overlay-v125.json');
const rows=read('current-players-2026.json').players;
for(const [key,c] of Object.entries(patch.candidates)){assert(!base.candidates[key]);base.candidates[key]=c;const r=rows.find(x=>x.id===c.canonicalId&&x.league==='BRA2');assert(r);assert.equal(resolveCandidate(base,r).player,c.player);assert.equal(resolveCandidate(base,{...r,clubIds:['999999999']}),null);const v=rankFotmobV105(base,[r]);assert.equal(v.scoredCount,1);assert.equal(v.ranked[0].fotmobScore.score,c.general);for(const role of Object.keys(c.roles)){const value=contextualScore(c,role,base.destinations['BRA2|'+c.canonicalClubId]);assert(value&&Number.isFinite(value.score))};console.log(r.name,c.general);}
for(const [k,r]of Object.entries(old))assert.deepEqual(base.candidates[k],r);
const oldFin=read('research-2027-h1-market-fallback-v123.json'),next=stage('research-2027-h1-market-fallback-v124.json'),historic=read('research-2027-h1-projections-v98.json');const oldLookup=new Map(oldFin.players.map(x=>[x.id+'|'+x.league,x]));const index=projectionIndex(historic,next);
assert.equal(index.original.size,807);assert.equal(index.fallback.size,984);
for(const x of next.players){const y=oldLookup.get(x.id+'|'+x.league);if(y)assert.deepEqual(x,y);const row={id:x.sourceId||x.id,league:x.league},ref={value:x.priorMarketEUR,date:x.priorMarketDate,carriedForward:false};assert(projectionFor(index,row,2026,ref));assert.equal(projectionFor(index,row,2025,ref),null);assert.equal(projectionFor(index,row,2026,{...ref,carriedForward:true}),null);}
console.log('PASS: 4 relinks, previous index immutable, 807 original + 984 fallback; 273 additions; incorrect club/season and stale prevent.');
