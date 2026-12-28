import assert from 'node:assert/strict';import fs from 'node:fs';
import {technicalScopes,splitTechnicalMetrics,technicalProfilePanel,historicalTechnicalProfilePanel} from './new/profile-technical-v177.mjs';
let checked=0,rows=0,metrics=0;
const roles=['Goalkeeper','Centre-Back','Central Midfield','Centre-Forward','Left Winger'];
for(const f of fs.readdirSync('new').filter(x=>/^fotmob-profile-[a-z0-9]+-v115.json$/.test(x))){
 const d=JSON.parse(fs.readFileSync('new/'+f));
 for(const [key,rs] of Object.entries(d)){const league=key.split('|')[0];for(const r of rs){rows++;
  const h={season:2026,league,clubs:[r.clubId],games:r.games,minutes:r.minutes,fotmobPhase:r.phase};
  const s=technicalScopes(h,'Left Winger',[r],null);assert.equal(s.length,1);
  const z=s[0];for(const [k,m] of Object.entries(r.metrics||{}))if(Number.isFinite(m?.v)){assert.deepEqual(z.metrics[k],m);metrics++}
  for(const role of roles){const x=splitTechnicalMetrics(z,role),all=[...x.summary,...x.advanced];assert.equal(all.length,new Set(all).size);assert.equal(all.length,Object.keys(z.metrics).length);assert(x.summary.length<=6);checked+=3;}
 }}
}
const fm={clubId:'a',providerId:'123',phase:'BRA1',minutes:900,games:10,exactExposure:true,metrics:{xg_p90:{v:.3,unit:'/90'},goals_p90:{v:.4,unit:'/90'},save_pct:{v:70,unit:'%'}}};
const espn={clubId:'a',minutes:900,games:10,verifiedAdvanced:true,metrics:{goals_p90:{v:.5,unit:'/90'},shots_p90:{v:4,unit:'/90'},save_pct:{v:72,unit:'%'}}};
const h={league:'BRA1',season:2026,clubs:['a'],fotmobPhase:'BRA1',minutes:900,games:10};
let s=technicalScopes(h,'Centre-Forward',[fm],espn);assert.equal(s[0].label,'FotMob');assert.equal(s[0].metrics.goals_p90.v,.4);assert.equal(s[1].metrics.goals_p90.v,.5);
s=technicalScopes({...h,fotmobPhase:null,displayScope:'ESPN · 2026'},'Centre-Forward',[fm],espn);assert.equal(s[0].label,'ESPN');
s=technicalScopes(h,'Centre-Forward',[fm],{...espn,clubId:'b'});assert.equal(s.length,1);
s=technicalScopes(h,'Centre-Forward',[{...fm,phase:'BRA2'}],espn);assert.equal(s.length,1);assert.equal(s[0].label,'ESPN');
s=technicalScopes(h,'Goalkeeper',[fm],espn,()=>null,{source:'ESPN',games:10,minutes:900,savesP90:4,savePct:75,savesTotal:40});assert.equal(s[0].label,'ESPN');assert.equal(s[0].metrics.save_pct.v,75);assert.equal(s[0].metrics.saves_total.v,40);
s=technicalScopes(h,'Goalkeeper',[fm],espn,()=>null,{source:'ESPN',games:10,minutes:1000,savesP90:4,savePct:75,savesTotal:40});assert.equal(s[1].metrics.save_pct.v,72);
const hist={...fm,id:'x',season:2025,league:'BRA1',games:10,providerTeamId:'1',phase:'BRA1',exactExposure:true};
assert(historicalTechnicalProfilePanel('x',{...h,season:2025},'Centre-Forward',[hist]).includes('xG /90'));
assert.equal(historicalTechnicalProfilePanel('x',{...h,season:2024},'Centre-Forward',[hist]),'');
console.log(JSON.stringify({rows,metrics,assertions:checked+12}))
