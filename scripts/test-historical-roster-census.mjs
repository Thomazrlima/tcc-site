import fs from 'node:fs';import assert from 'node:assert/strict';import {test} from 'node:test';
const get=p=>JSON.parse(fs.readFileSync(new URL('../dist/'+p,import.meta.url)));
test('added historical recortes resolve to real scoped rosters and dates',()=>{
 const idx=get('historical-roster-index.json');let n=0,rows=0,prices=0;const cache=new Map(),keys=new Set();
 for(const [k,m]of Object.entries(idx.rosters)){const uk=m.clubId+'|'+m.season;assert(!keys.has(uk));keys.add(uk);if(!m.observationalOnly)continue;n++;
  if(!cache.has(m.clubId))cache.set(m.clubId,get('historical-rosters/'+m.clubId+'.json'));const r=cache.get(m.clubId)[k];assert(r&&r.players.length===m.relatedCount);assert(r.sourceScope);assert.equal(new Set(r.players.map(x=>String(x.id))).size,r.players.length);assert(r.players.every(x=>x.season===m.season&&x.league===m.league&&(!x.latestMarket||x.latestMarket.date.startsWith(String(m.season)))));rows+=r.players.length;prices+=r.players.filter(x=>x.latestMarket).length;
 }
 assert.equal(n,563);assert.equal(Object.keys(idx.espnClubLogos).length,51);console.log('Historical additions',n,'athlete club rows',rows,'dated prices',prices)
});
