import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import {formations} from '../dist/formations.mjs';
import {chooseSchemeForObserved,placeObservedXI,recognizedFormation,macroCode} from '../dist/lineup-placement.mjs';
const round=f=>JSON.parse(fs.readFileSync(new URL('../dist/'+f,import.meta.url)));
const fine=round('lineups.json'),macro=round('lineups-macro-2025.json'),archive=round('clubs.json');
const base=fs.readFileSync(new URL('../dist/data.json',import.meta.url));
assert.equal(crypto.createHash('sha256').update(base).digest('hex'),'959cc3f68cf1122e7a364bfd71fb3c2ff8856474b561dda6fca42ae21f3e15b8');
assert.equal(Object.keys(fine.clubs).length,50);assert.equal(Object.keys(macro.clubs).length,55);assert.equal(Object.keys(macro.latestAlternatives).length,21);
assert.equal(recognizedFormation('4-3-3 Attacking'),'4-3-3');assert.equal(recognizedFormation('5-4-1'),'5-4-1');
const counts={clubs:0,fullCompatible:0,partial:0,macroUnknown:0,sourceOnly:0},verify=(r,mode)=>{
 assert.equal(r.players.length,11);assert.equal(new Set(r.players.map(p=>p.id)).size,11);
 const shape=chooseSchemeForObserved(r,mode,'4-2-3-1');assert.ok(formations[shape]);
 const x=placeObservedXI(r.players,shape,{mode});
 assert.equal(x.pairs.length+x.unplaced.length,11);
 assert.equal(new Set(x.pairs.map(p=>p.player.id)).size,x.pairs.length);
 for(const {slot,player} of x.pairs){assert.ok(slot.id);assert.ok(player.position||player.positionMacro);if(mode==='macro'){assert.ok(['G','D','M','F'].includes(player.positionMacro));if(slot.role==='Goalkeeper')assert.equal(player.positionMacro,'G')}}
 if(mode==='macro'){counts.macroUnknown+=r.players.filter(p=>!p.positionMacro).length;counts.sourceOnly+=r.players.filter(p=>p.tccLinked===false).length;for(const p of r.players.filter(p=>!p.tccLinked))assert.ok(String(p.id).startsWith('af:'));}
 counts.clubs++;counts.fullCompatible+=x.pairs.length===11?1:0;counts.partial+=x.pairs.length!==11?1:0;
};
for(const [mode,source] of [['fine',fine],['macro',macro]])for(const r of Object.values(source.clubs)){assert.ok(archive.clubs[r.clubId]);verify(r,mode)}
assert.equal(counts.clubs,105);assert.equal(counts.macroUnknown,14);assert.equal(counts.sourceOnly,153);
const altCounts=Object.values(macro.latestAlternatives);for(const r of altCounts){assert.equal(r.players.length,11);assert.ok(r.date>=macro.clubs[r.clubId].date);}
console.log('PASS 105 clubes observados; todas as atribuições verificadas;',counts, '; 21 alternativas observadas.');
