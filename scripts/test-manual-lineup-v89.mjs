import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {formations,macroOf} from '../dist/formations.mjs';
import {observedAssignmentMode,placeObservedXI} from '../dist/lineup-placement.mjs';
const read=f=>JSON.parse(fs.readFileSync(new URL('../dist/'+f,import.meta.url)));
const all=read('historical-roster-index.json').lineups, pos=read('lineup-positions-2026.json').lineups, macro={goleiro:'G',defensor:'D','meio-campista':'M',atacante:'F'};
function readXI(key){const x=pos[key],base=all[key],map=new Map(base.players.map(p=>[p.sourcePlayerId,p]));return {...x,verifiedPositions:true,players:x.players.map(e=>{const p=map.get(e.sourcePlayerId),s=formations[x.formation].find(q=>q.id===e.slot);return {...p,name:e.displayName,position:s.role,positionMacro:macro[macroOf(s.role)],observedSlot:e.slot}})}}
test('Sport observed 4-4-1-1 remains complete',()=>{const x=readXI('8718|2026|BRA2');assert.equal(observedAssignmentMode(x,x.formation),'observed');assert.equal(placeObservedXI(x.players,x.formation,{mode:'observed'}).pairs.length,11)});
test('Sport simulation 4-3-3 does not assign Barletta as defensive midfielder or claim observed formation',()=>{const x=readXI('8718|2026|BRA2'),mode=observedAssignmentMode(x,'4-3-3');assert.equal(mode,'fine');const a=placeObservedXI(x.players,'4-3-3',{mode});assert.equal(a.pairs.find(p=>p.slot.id==='PD')?.player.name,'Chrystian Barletta');assert(!a.pairs.some(p=>p.slot.id==='VOL'));assert.equal(a.pairs.find(p=>p.slot.id==='PE')?.player.name,'Carlos de Pena');assert.equal(a.pairs.find(p=>p.slot.id==='PE')?.player.position,'Left Midfield');assert(a.unplaced.some(p=>p.name==='Diego Hernández'));});
test('manual alternate for all 40 verified XIs uses fine role evidence',()=>{for(const k of Object.keys(pos)){const x=readXI(k);for(const f of Object.keys(formations)){const mode=observedAssignmentMode(x,f);assert.equal(mode,f===x.formation?'observed':'fine');const a=placeObservedXI(x.players,f,{mode});if(mode==='fine')assert(a.pairs.every(p=>p.quality>=65));assert.equal(a.pairs.length+a.unplaced.length,11)}}});
