import fs from 'node:fs';import assert from 'node:assert/strict';
import {rankingTechnicalRecords} from '../../dist/profile-ranking-evidence-v133.mjs';
import {technicalProfilePanel} from '../../dist/profile-technical-v133.mjs';
const dir=new URL('../../dist/',import.meta.url).pathname;const read=f=>JSON.parse(fs.readFileSync(dir+f));
const ranking=read('fotmob-ranking-index-v115.json');let profiles={};for(const f of fs.readdirSync(dir).filter(f=>/^fotmob-profile-.*-v115.json$/.test(f)))Object.assign(profiles,read(f));
const rows=read('fotmob-latam-candidates-v115.json').players;
const i=rows.find(r=>r.id==='881014');assert(i);const h={...i,clubs:i.clubIds};assert(!profiles['ARG|881014']);
const result=rankingTechnicalRecords(i.id,h,profiles,ranking,rows);const rec=result['ARG|881014'][0];assert.equal(rec.phase,'ARG-C');assert.equal(rec.minutes,1277);assert.equal(rec.games,15);assert.equal(rec.metrics.accurate_passes_p90.v,36.6);assert.equal(rec.metrics.assists_p90.v,0);
assert.equal(rec.metrics.recoveries_p90.v,7.8);
const html=technicalProfilePanel(i.id,h,'Left-Back',result,null,()=>i.club);assert(html.includes('Desempenho técnico'));assert(html.includes('Recuperações /90'));assert(html.includes('2026 - Clausura'));assert(html.includes('Racing Club'));
assert.equal(rankingTechnicalRecords(i.id,{...h,season:2025},profiles,ranking,rows),profiles);assert.equal(rankingTechnicalRecords(i.id,{...h,clubs:['9999']},profiles,ranking,rows),profiles);
let total=0,absent=0,filled=0,augmented=0;for(const [key,c] of Object.entries(ranking.candidates)){const [league,id,club]=key.split('|');const h={season:2026,league,clubs:[club],fotmobPhase:c.phase,minutes:c.minutes};const before=profiles[league+'|'+id]||[];const had=before.some(r=>String(r.clubId)===club&&r.phase===c.phase&&r.minutes===c.minutes);const after=rankingTechnicalRecords(id,h,profiles,ranking,rows)[league+'|'+id]||[];const rr=after.find(r=>String(r.clubId)===club&&r.phase===c.phase&&r.minutes===c.minutes);total++;if(!had){absent++;if(rr)filled++}else if(rr&&Object.keys(rr.metrics).length>Object.keys(before.find(r=>String(r.clubId)===club&&r.phase===c.phase&&r.minutes===c.minutes).metrics).length)augmented++}
console.log({total,absent,filled,augmented,ignacioMetrics:Object.keys(rec.metrics).length});
