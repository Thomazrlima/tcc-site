import test from 'node:test';import assert from 'node:assert/strict';
import {tacticalWeights,tacticalFit,buildTacticalIndex,roleGroup,rankTacticalCandidates,currentTacticalFrontier} from '../dist/current-tactical-v74.mjs';
import {currentMicro} from '../dist/current-observations.mjs';
const team=(shot=20,pos=30)=>({clubId:'clubA',season:2026,metrics:Object.fromEntries(Object.entries({possession:pos,shots:shot,finishing:40,shotsAgainst:60,passAccuracy:50}).map(([k,v])=>[k,{percentile:v}]))});
test('positions use distinct axes; continuous weights sum to one and follow evidence',()=>{
 for(const role of ['Goalkeeper','Centre-Forward','Left Winger','Central Midfield','Defensive Midfield','Centre-Back','Left-Back']){
  const w=tacticalWeights(team(),role);assert(Math.abs(Object.values(w).reduce((a,b)=>a+b,0)-1)<1e-12);assert(Object.values(w).every(v=>v>0));
 }
 assert(tacticalWeights(team(20),'Centre-Forward').conversion>tacticalWeights(team(80),'Centre-Forward').conversion);
 assert.equal(tacticalWeights({...team(),season:2025},'Centre-Forward'),null);
 assert.equal(tacticalWeights(team(),'Unknown'),null);
});
test('missing data creates range and insufficient evidence, not fabricated points',()=>{
 const r={league:'BRA2',id:'1',role:'Centre-Forward'},scores={goals:{p:80},conversion:{p:65}};
 const o=tacticalFit(r,team(),new Map([['BRA2|1',{role:'forward',scores}]]));
 assert.equal(o.sufficient,false);assert(o.coverage<.7);assert(o.upper>o.lower);assert(o.upper<=100);
 const rich=Object.fromEntries(Object.keys(tacticalWeights(team(),r.role)).map(k=>[k,{p:50}]));
 const a=tacticalFit(r,team(),new Map([['BRA2|1',{role:'forward',scores:rich}]]));
 assert(a.sufficient);assert(Math.abs(a.lower-50)<1e-9);assert(Math.abs(a.upper-50)<1e-9);
});
test('verified ESPN micro rates use ESPN exposure only, never CBF; null remains null',()=>{
 const r={league:'BRA1',id:'1',current:true,clubIds:['x'],games:20,minutes:1800,goals:3,assists:5};
 const key='x|2026|BRA1|1',s={games:20,minutes:1600,goals:3,assists:5,tackles:42,interceptions:12,duels:120,duelsWon:72};
 assert.equal(currentMicro(r,'tackles',{[key]:s}),90*42/1600);
 assert.equal(currentMicro(r,'duelSuccess',{[key]:s}),60);
 assert.equal(currentMicro(r,'progressiveCarries',{[key]:s}),null);
 assert.equal(currentMicro(r,'tackles',{[key]:{...s,games:19}}),null);
});
test('no micro score from constant field or insufficient peer count',()=>{
 const rows=Array.from({length:16},(_,i)=>({league:'BRA1',id:String(i),current:true,valid:true,clubIds:['x'],role:'Centre-Forward',macro:'atacante',minutes:1200,games:15,goals:3,assists:1,age:23,days:0,starts:12}));
 const verified=Object.fromEntries(rows.map(r=>['x|2026|BRA1|'+r.id,{games:r.games,minutes:1100,goals:r.goals,assists:r.assists,shots:20,shotsOnTarget:5,passes:100+i(r.id),accuratePasses:80,touches:0}]));
 function i(s){return +s;}
 const ix=buildTacticalIndex(rows,verified,null);assert(ix.get('BRA1|0'));assert.equal(ix.get('BRA1|0').scores.touches,undefined);assert(ix.get('BRA1|0').scores.passes);
});

test('rank and displayed evidence use the same conservative score; insufficient remains unscored',()=>{
 const a={id:'a',league:'BRA2',role:'Centre-Forward',minutes:1000},b={...a,id:'b',minutes:1500},c={...a,id:'c',minutes:2000};
 const rich=p=>({role:'forward',scores:Object.fromEntries(Object.keys(tacticalWeights(team(),a.role)).map(k=>[k,{p}]))});
 const ix=new Map([['BRA2|a',rich(75)],['BRA2|b',rich(65)]]);const rs=rankTacticalCandidates([c,b,a],team(),ix);
 assert.deepEqual(rs.map(r=>r.id),['a','b','c']);assert(rs[0].tacticalFit.sufficient);assert.equal(rs[2].tacticalFit,null);assert(rs.every(r=>r.tacticalRequested));
});

test('price frontier uses observed dated price; no invalid score or model estimate can dominate',()=>{const row=(id,value,lower,sufficient=true)=>({id,latestBudget:{value,date:'2026-06-01'},value:99999999-rand(id),estimate:1,tacticalFit:{lower,sufficient}});function rand(s){return s.charCodeAt(0)}const a=row('a',100,60),b=row('b',200,80),c=row('c',300,70),d=row('d',50,100,false);const f=currentTacticalFrontier([a,b,c,d]);assert.deepEqual(f.filter(r=>r.frontier).map(r=>r.id),['b','a']);assert(!f.find(r=>r.id==='d').frontier);});
