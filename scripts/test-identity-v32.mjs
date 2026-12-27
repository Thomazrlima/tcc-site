import assert from 'node:assert/strict';
import fs from 'node:fs';
const read=f=>JSON.parse(fs.readFileSync(new URL('../dist/'+f,import.meta.url),'utf8'));
const d=read('identity-2026.json'),p=read('latam-portraits.json'),l=read('lineup-positions-2026.json');
assert.equal(d.coverage.reduce((s,x)=>s+x.photoAvailable,0),1308);
assert.equal(d.coverage.reduce((s,x)=>s+x.total,0),1815);
assert.equal(Object.values(l.lineups).flatMap(x=>x.players).filter(x=>d.links[x.sourcePlayerId.slice(4)]?.photo).length,438);
assert.equal(d.v32Metrics.newDistinctHTTPPortraits,89);
assert.equal(new Set(p.apiIds).size,4589);
assert.equal(Object.keys(p.cbfPhotos).length,1457);
assert.ok(!p.apiIds.includes('0'));
assert.ok(p.metrics.every(x=>x.photos<=x.rows));
const i=read('latam-data/index.json');
for(const m of p.metrics){const c=i.coverage.find(x=>x.league===m.league&&x.year===m.year);const rows=read('latam-data/'+c.file);const n=rows.filter(r=>c.source==='CBF'?d.links[String(r[0])]?.photo||p.cbfPhotos[String(r[0])]:p.apiIds.includes(String(r[0]))).length;assert.equal(n,m.photos)}
console.log('V32 roster/identity metrics validated');
