import fs from 'node:fs';import assert from 'node:assert/strict';import{test}from'node:test';
const read=p=>JSON.parse(fs.readFileSync(new URL('../'+p,import.meta.url)));
test('AUF 2026 source stays separate from ESPN roster and score',()=>{
 const idx=read('dist/latam-data/index.json'),c=idx.coverage.find(x=>x.league==='URU1'&&x.year===2026);
 assert.equal(c.source,'AUF');assert.equal(c.rankingValidated,false);assert.equal(c.secondaryFile,'URU1-2026-espn-observado.json');
 const rows=read('dist/latam-data/'+c.file),e=read('dist/latam-data/'+c.secondaryFile);
 assert.equal(rows.length,754);assert.equal(new Set(rows.map(r=>r[2])).size,16);assert.equal(e.length,483);
 assert.equal(rows.filter(r=>r[4]>0).length,680);
 assert(rows.every(r=>Number.isFinite(r[3])&&r[3]>=0&&r[3]<=130*r[4]&&r[7]===null&&(!r[13]||r[14]?.startsWith('2026'))));
 assert.equal(new Set(rows.map(r=>r[2]+'|'+r[0])).size,rows.length);
 const clubs=read('dist/current-club-catalog-2026.json');assert.equal(Object.values(clubs.clubs).filter(x=>x.league==='URU1'&&x.source==='AUF').length,16);
});
