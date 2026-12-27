import fs from 'node:fs';import assert from 'node:assert/strict';import{test}from'node:test';
const read=p=>JSON.parse(fs.readFileSync(new URL('../'+p,import.meta.url)));
test('historic match data preserves source scopes, date and actual exposure',()=>{
 const idx=read('dist/latam-data/index.json');
 for(const [lg,y,n,min,prices]of [['BOL1',2021,475,417,56],['COL1',2020,664,616,184],['ECU1',2021,611,521,86],['ECU1',2022,574,566,90]]){
  const c=idx.coverage.find(x=>x.league===lg&&x.year===y);assert.equal(c.rows,n);assert.equal(c.rankingValidated,false);assert(c.secondaryCoverage&&c.legacyCoverage);const a=read('dist/latam-data/'+c.file);assert.equal(a.filter(r=>r[3]!=null).length,min);assert.equal(a.filter(r=>r[13]!=null).length,prices);for(const r of a){if(r[3]!=null){assert(r[3]>=0&&r[3]<=90*r[4]);assert(r[4]<=r[9]&&r[9]<=r[10])}if(r[13]!=null)assert(r[14].startsWith(String(y)+'-'))}
 }
});
