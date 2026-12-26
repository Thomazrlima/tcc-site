import assert from 'node:assert/strict';
import fs from 'node:fs';
import {formations,macroOf} from '../dist/formations.mjs';
import {chooseSchemeForObserved,placeObservedXI} from '../dist/lineup-placement.mjs';
const read=f=>JSON.parse(fs.readFileSync(new URL('../dist/'+f,import.meta.url)));
const all=read('historical-roster-index.json').lineups, pos=read('lineup-positions-2026.json').lineups, macro={goleiro:'G',defensor:'D','meio-campista':'M',atacante:'F'};
assert.equal(Object.keys(pos).length,40);let n=0;
for(const [key,x] of Object.entries(pos)){const base=all[key];assert.equal(base.gameId,x.gameId);assert.equal(base.date,x.date);const map=new Map(base.players.map(p=>[p.sourcePlayerId,p]));const players=x.players.map(e=>{const p=map.get(e.sourcePlayerId),s=formations[x.formation].find(q=>q.id===e.slot);assert(p&&s);return {...p,name:e.displayName,position:s.role,positionMacro:macro[macroOf(s.role)],observedSlot:e.slot}});const form=chooseSchemeForObserved({formation:x.formation,players},'observed','4-2-3-1');assert.equal(form,x.formation);const a=placeObservedXI(players,form,{mode:'observed'});assert.equal(a.pairs.length,11,key);assert.equal(new Set(a.pairs.map(p=>p.player.id)).size,11,key);a.pairs.forEach(p=>assert.equal(p.slot.id,p.player.observedSlot,key));n+=a.pairs.length}
assert.equal(n,440);const sport=pos['8718|2026|BRA2'];assert.equal(sport.formation,'4-4-1-1');assert.equal(sport.players.find(p=>p.slot==='GOL').displayName,'Thiago Couto');assert.equal(sport.players.find(p=>p.slot==='CA').displayName,'Perotti');console.log('PASS 40/40 XIs completos; 440 posições no esquema observado; Sport 4-4-1-1.');
