import fs from 'node:fs';import assert from 'node:assert/strict';import {test} from 'node:test';
const get=p=>JSON.parse(fs.readFileSync(new URL('../dist/'+p,import.meta.url)));
const index=get('latam-data/index.json'),club=get('current-club-catalog-2026.json');
for(const lg of ['ARG','PER1'])test(lg+' regular totals never replace roster phase data',()=>{
 const c=index.coverage.find(r=>r.league===lg&&r.year===2026);assert(c.regularPhaseTotals);assert.notEqual(c.file,c.clubFile);
 const r=get('latam-data/'+c.file),original=get('latam-data/'+c.clubFile);assert.equal(r.length,original.length);assert(r.every((x,i)=>x[0]===original[i][0]&&x[2]===original[i][2]));
 const complete=r.filter(x=>x[19]==='regular_league_complete'),missing=r.filter(x=>x[19]==='regular_league_missing');assert.equal(complete.length,c.minutesObserved);assert(missing.every(x=>x.slice(3,8).every(y=>y===null)));
 assert(Object.values(club.clubs).filter(x=>x.league===lg).every(x=>x.file===c.clubFile));
 assert(complete.every(x=>Number.isFinite(x[3])&&Number.isFinite(x[4])&&x[3]<=130*x[4]));assert.equal(complete.length,lg==='ARG'?470:373);
});
