import {test} from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import {historicalMarketRows} from '../dist/historical-market-list.mjs';
const b=JSON.parse(fs.readFileSync(new URL('../dist/biographies.json',import.meta.url))).players;
const query={leagues:['BRA1','BRA2','ARG','CLPD','PER1'],budget:3000000,minAge:15,maxAge:50,minutes:0,search:''};
for(const year of [2020,2021,2022,2023,2024])test('historical consultation '+year,()=>{const rs=historicalMarketRows(b,{},year,query);assert(rs.length>0);assert(rs.every(r=>r.season===year&&r.marketReference.date.startsWith(String(year)+'-')&&r.marketReference.value<=query.budget));assert(rs.every(r=>r.role===null));});
test('Leonardo Gil 2020 uses observed price and no projected score',()=>{const rs=historicalMarketRows(b,{},2020,{...query,search:'Leonardo Gil'});assert(rs.some(r=>r.marketReference.value===2700000&&r.marketReference.date==='2020-09-11'));assert(rs.every(r=>!r.estimate));});
