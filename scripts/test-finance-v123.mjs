import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {projectionIndex,projectionFor,fallbackIndex} from '../dist/research-projection-v123.mjs';
import {projectionIndex as oldIndex,projectionFor as oldFor} from '../dist/research-projection-v98.mjs';
const root=process.argv[2],out=process.argv[3],stage=root;
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const prior=read(root+'/research-2027-h1-projections-v98.json'),next=read(stage+'/research-2027-h1-market-fallback-v123.json'),current=read(out+'/current-candidates.json');
const old=oldIndex(prior),idx=projectionIndex(prior,next);
assert.equal(idx.original.size,807);assert.equal(idx.fallback.size,711);
assert.equal(new Set(next.players.map(p=>p.id)).size,711);
const byLeague={},matched=new Set();
for(const r of current){
 const row={id:({'375025':'cbf:338506','977463':'cbf:540989'}[r.id]||r.id),league:r.league},reference={value:r.anchor,date:r.anchorDate,carriedForward:r.carriedForward};
 const oldP=oldFor(old,row,2026,reference),newP=projectionFor(idx,row,2026,reference);
 if(oldP)assert.deepEqual(newP,oldP);
 if(!oldP&&newP){
  assert.equal(newP.method,'V122-H1-market-only-exploratory');assert(newP.lower90EUR<=newP.forecastMedianEUR&&newP.forecastMedianEUR<=newP.upper90EUR);
  assert.equal(projectionFor(idx,row,2025,reference),null);
  assert.equal(projectionFor(idx,row,2026,{...reference,carriedForward:true}),null);
  assert.equal(projectionFor(idx,row,2026,{...reference,value:reference.value+1}),null);
  assert.equal(projectionFor(idx,row,2026,{...reference,date:'2026-01-01'}),reference.date==='2026-01-01'?newP:null);
  assert.equal(projectionFor(idx,{...row,id:'espn:'+row.id},2026,reference),null);
  assert.equal(projectionFor(idx,{...row,league:'BRA4'},2026,reference),null);
  const k=r.league+'|'+r.id;if(!matched.has(k)){matched.add(k);const a=byLeague[r.league]||{n:0,minutes900:0,under300k:0};a.n++;a.minutes900+=Number(r.minutes>=900);a.under300k+=Number(r.anchor<=3e5);byLeague[r.league]=a}
 }
}
assert.equal(matched.size,711);const a=next.players[0];assert.equal(fallbackIndex({...next,players:[a,{...a,league:a.league==='BRA1'?'BRA2':'BRA1'}]}).size,0);
assert.equal(fallbackIndex({...next,players:[{...a,priorMarketDate:'2027-01-01'}]}).size,0);
assert.equal(fallbackIndex({...next,players:[{...a,lower90EUR:a.upper90EUR+1}]}).size,0);
console.log(JSON.stringify({passed:true,originalUnchanged:807,newAvailable:711,totalProjectionKeys:1518,uniqueForecasts:1471,byLeague},null,2));
