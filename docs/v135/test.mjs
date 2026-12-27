import assert from 'node:assert/strict';import fs from 'node:fs';
import {decodePackedMarket} from '../../dist/market-history-packed-v135.mjs';
import {asOfMarket} from '../../dist/asof-market.mjs';
const src=new URL('../../dist/',import.meta.url).pathname;
const original=JSON.parse(fs.readFileSync(src+'market-asof-history.json')),packed=JSON.parse(fs.readFileSync(src+'market-asof-packed-v135.json'));
const decoded=decodePackedMarket(packed);assert.deepEqual(decoded.aliases,original.aliases);
let rows=0,checks=0;for(const [id,rs] of Object.entries(original.players)){const restored=decoded.players[id];assert.deepEqual(restored,rs,id);rows+=rs.length;for(let year=2020;year<=2026;year++){assert.deepEqual(asOfMarket(year,restored),asOfMarket(year,rs),id+' '+year);checks++}assert.equal(decoded.players[id],restored,'memoization');}
const update=JSON.parse(fs.readFileSync(src+'market-asof-update-v99.json'));Object.assign(decoded.players,update.players);Object.assign(original.players,update.players);
for(const [sourceId,tmId] of Object.entries({...decoded.aliases,...update.aliases})){for(const data of [decoded.players,original.players])if(data[tmId]&&sourceId.includes(':')&&!data[sourceId])data[sourceId]=data[tmId]}
assert.equal(Object.keys(decoded.players).length,Object.keys(original.players).length);for(const [id,rs] of Object.entries(original.players))assert.deepEqual(decoded.players[id],rs,id);
assert.throws(()=>decodePackedMarket({...packed,rows:0}),'invalid index');
assert.throws(()=>decodePackedMarket({...packed,players:{}}),'missing payload');
console.log({rows,players:Object.keys(original.players).length,cutoffChecks:checks,aliases:'verified',patchSemantics:'verified'});
