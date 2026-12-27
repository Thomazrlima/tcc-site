import fs from 'node:fs';import assert from 'node:assert/strict';import{test}from'node:test';
const read=p=>JSON.parse(fs.readFileSync(new URL('../'+p,import.meta.url)));
test('historical LATAM market views preserve API/ESPN source scopes',()=>{
 const idx=read('dist/latam-data/index.json'),views=idx.coverage.flatMap(c=>[c,c.secondaryCoverage].filter(x=>x?.file?.endsWith('-espn-tm-elencos.json')));
 assert.equal(views.length,24);let n=0,v=0;for(const c of views){const rs=read('dist/latam-data/'+c.file);assert.equal(rs.length,c.rows);assert.equal(c.rankingValidated,false);assert(rs.every(r=>!r[13]||r[14]?.startsWith(String(c.year)+'-')));n+=rs.length;v+=rs.filter(r=>r[13]!=null).length}
 assert.equal(n,11300);assert.equal(v,4446);
});
