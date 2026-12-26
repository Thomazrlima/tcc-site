import assert from 'node:assert/strict';
import fs from 'node:fs';
import {priceFitFrontier} from '../dist/value-frontier.mjs';
const row=(id,value,lower,sufficient=true,estimate=value)=>({id,value,estimate,clubFit:{lower,sufficient}});
const a=row('a',200,80),b=row('b',300,70),c=row('c',100,60),d=row('d',50,90,false),e=row('e',200,80);
assert.deepEqual(priceFitFrontier([a,b,c,d,e]).filter(x=>x.frontier).map(x=>x.id),['a','e','c']);
assert.deepEqual(priceFitFrontier([a,b,c,d,e].map(x=>({...x,estimate:999999-x.value}))).filter(x=>x.frontier).map(x=>x.id),['a','e','c']);
assert.equal(priceFitFrontier([{...a,latestBudget:{value:500}},b])[0].frontier,true);
const base=new URL('../dist/latam-data/',import.meta.url), idx=JSON.parse(fs.readFileSync(new URL('index.json',base)));
let total=0;
for(const c of idx.coverage){if(!c.file)continue;const rows=JSON.parse(fs.readFileSync(new URL(c.file,base)));assert.equal(rows.length,c.rows);assert(rows.every(r=>(r[3]>0||(r[3]===0&&r[11]>0))&&r[4]>=r[5]&&(r[6]===null||r[6]>=0)&&(r[7]===null||r[7]>=0)));total+=rows.length;}
assert.equal(total,27761);assert.equal(idx.coverage.filter(c=>c.rows).length,32);
assert(idx.coverage.filter(c=>['BRA3','BRA4'].includes(c.league)).every(c=>c.observed/c.fixtures>.95));
console.log('Pareto: dominance, tie, exclusion, estimate invariance, current budget. LATAM: 27,761 rows, 32 league-year slices.');
