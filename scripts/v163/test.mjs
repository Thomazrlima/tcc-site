import fs from 'node:fs';import assert from 'node:assert/strict';
import {evidence as q} from './new/luca-recovery-v163-data.mjs';import {applyLuca163,lucaIndex163,installLuca163}from './new/luca-recovery-v163.mjs';import{contextualScore}from './new/fotmob-ranking-v150.mjs';
const r={id:'421718',league:'BRA2',name:'Luca Sosa',role:'Centre-Back',clubIds:['2863'],sourceIds:['cbf:972544'],games:13,minutes:1011,goals:0,assists:0,current:true,season:2026};
const a=applyLuca163(r);assert.equal(a.minutes,r.minutes);assert.equal(a.goals,r.goals);assert.equal(a.assists,r.assists);assert.equal(lucaIndex163([a])['2863|2026|BRA2|421718'].minutes,1012);assert.deepEqual(lucaIndex163([r]),{});
let neg=0;for(const d of [{season:2025},{id:'bad'},{name:'bad'},{clubIds:['bad']},{sourceIds:['bad']},{dateOfBirth:'2000-01-01'},{games:12},{minutes:1012},{goals:1},{assists:1},{role:'Left-Back'},{current:false},{espnAlternate:{}}]){const x={...r,...d};assert.equal(applyLuca163(x),x);neg++;}
const i={candidates:{}},o={version:'V129',candidates:{}};installLuca163(i,o);installLuca163(i,o);assert.equal(Object.keys(i.candidates).length,1);const c=Object.values(i.candidates)[0];
let teams=JSON.parse(fs.readFileSync('new/fotmob-role-lab-v105.json')).clubs,by={},ctx=0;const avg=a=>a.reduce((s,x)=>s+x,0)/a.length;
for(const t of teams){const f=contextualScore(c,'CB',t);if(!f)continue;assert(f.coverage>=.7&&f.score>=0&&f.score<=100);((by[t.league]??={})[t.id]??=[]).push(f.score);ctx++;}
assert.equal(ctx,q.contextCount);assert(Math.abs(avg(Object.values(by).map(v=>avg(Object.values(v).map(avg))))-c.general)<1e-6);
const test={candidates:{'BRA2|421718|2863':{id:'existing'}}};installLuca163(test,{version:'V129',candidates:{}});assert.equal(test.candidates['BRA2|421718|2863'].id,'existing');neg++;
console.log({score:c.general,contexts:ctx,negative:neg,rawCBFPreserved:true});
