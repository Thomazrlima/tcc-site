import fs from 'node:fs';import assert from 'node:assert/strict';import {test} from 'node:test';
import {historicalValuation} from '../dist/historical-market.mjs';
const get=p=>JSON.parse(fs.readFileSync(new URL('../dist/'+p,import.meta.url)));
test('ten empty league-year views now have actual, scoped source observations',()=>{
 const walk=r=>r?[r,...walk(r.secondaryCoverage),...walk(r.legacyCoverage)]:[];const all=get('latam-data/index.json').coverage.flatMap(walk).filter(x=>x?.source==='ESPN+TM'&&x.file?.endsWith('-historical-partial.json'));const coverage=[...new Map(all.map(x=>[x.file,x])).values()];assert.equal(coverage.length,10);
 for(const c of coverage){const r=get('latam-data/'+c.file);assert.equal(c.rows,r.length);assert(r.length>0);assert(r.every(x=>x[19]&&(x[13]===null||x[14].startsWith(String(c.year)))));assert.equal(c.rankingValidated,false);assert.equal(c.marketObserved,r.filter(x=>x[13]!==null).length)}
});
