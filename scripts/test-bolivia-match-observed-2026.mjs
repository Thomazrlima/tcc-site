import fs from 'node:fs';import assert from 'node:assert/strict';import{test}from'node:test';
const read=p=>JSON.parse(fs.readFileSync(new URL('../'+p,import.meta.url)));
test('Bolivia 2026 match scope has actual minutes but no annual claim',()=>{
 const idx=read('dist/latam-data/index.json'), c=idx.coverage.find(x=>x.league==='BOL1'&&x.year===2026);
 assert.equal(c.file,'BOL1-2026-espn-partidas.json');assert.equal(c.rankingValidated,false);
 const rows=read('dist/latam-data/'+c.file);assert.equal(rows.length,721);assert.equal(new Set(rows.map(r=>r[2])).size,16);
 assert.equal(rows.filter(r=>r[3]!=null).length,498);assert.equal(rows.filter(r=>r[7]!=null).length,286);
 for(const r of rows){assert(Number.isInteger(r[9])&&r[9]>=20&&r[9]<=24&&r[10]===30);if(r[3]!=null){assert(r[4]>0);assert(r[3]>=0&&r[3]<=90*r[4]);assert(r[4]<=r[9]);}if(r[13]!=null)assert(r[14].startsWith('2026-'))}
 const d=read('docs/bolivia-match-observation-v69.json');assert.equal(d.totalFixtures,240);assert.equal(d.matchAudit.valid,176);assert.equal(d.teamStyleValidMatches,141);
});
