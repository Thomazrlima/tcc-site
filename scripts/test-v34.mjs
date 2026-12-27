import fs from 'node:fs';import assert from 'node:assert/strict';
const j=f=>JSON.parse(fs.readFileSync(new URL('../dist/'+f,import.meta.url),'utf8'));
const r=j('historical-rosters/8718.json'),d=j('identity-2026.json'),h=j('historical-position-fallback.json'),a=j('clubs.json').people;
assert.equal(Object.values(r).reduce((s,x)=>s+x.players.length,0),313);
for(const v of Object.values(r))for(const p of v.players){
 assert.ok(v.season===2026?p.positionMacro||d.links[String(p.sourceId).slice(4)]?.profilePosition:p.positionMacro||h[String(p.sourceId)]||p.tccLinked&&a[p.id]?.role2025,p.name);
 assert.ok(String(p.sourceId)!=='43331'&&String(p.sourceId)!=='79142'&&String(p.sourceId)!=='79271')
}
assert.equal(d.v34PositionMetrics.observed+d.v34PositionMetrics.profile,1380);
console.log('Sport: 313 registros, todos com evidência de setor; BRA1/BRA2 1380/1815');
