import assert from 'node:assert/strict';
import {profiles} from './new/partial-census-v161-data.mjs';
import {mergePartial161} from './new/partial-census-v161.mjs';
import {technicalProfilePanel} from './new/profile-technical-v161.mjs';
let n=0,negative=0,ui=0;
for(const [key,[x]]of Object.entries(profiles)){
 let r={};mergePartial161(r,x.phase);assert.equal(r[key].length,1);assert.equal(r[key][0].metrics,x.metrics);mergePartial161(r,x.phase);assert.equal(r[key].length,1);n++;
 for(const d of [{providerId:'wrong'},{minutes:x.minutes+1},{games:x.games+1},{phase:x.phase,providerId:'other' }]){const q={...x,...d,metrics:{goals_p90:{v:99,unit:'/90'}}};let m={[key]:[q]};mergePartial161(m,x.phase);assert.equal(m[key].length,1);assert.equal(m[key][0].metrics.goals_p90.v,99);negative++;}
 let old={...x,metrics:{goals_p90:{v:99,unit:'/90'}},phase:undefined};let m={[key]:[old]};mergePartial161(m,x.phase);assert.equal(old.metrics.goals_p90.v,99);assert.equal(m[key].length,1);
 const h={season:2026,league:x.phase,clubs:[x.clubId],minutes:x.minutes};
 const html=technicalProfilePanel(key.split('|')[1],h,'Attacking Midfield',r,null,()=> 'Clube');
 assert.ok(html.includes('Desempenho técnico'));assert.ok(html.includes('Avançadas'));if(x.metrics.big_chances_missed_p90)assert.ok(html.includes('Grandes chances perdidas'));if(x.metrics.errors_lead_to_shot_p90)assert.ok(html.includes('Erros que geraram finalização'));if(x.metrics.penalties_won_p90)assert.ok(html.includes('Pênaltis conquistados'));
 assert.equal(technicalProfilePanel(key.split('|')[1],{...h,season:2025},null,r,null,()=>''),'');assert.equal(technicalProfilePanel(key.split('|')[1],{...h,clubs:['wrong']},null,r,null,()=>''),'');negative+=2;ui++;
}
console.log({n,negative,ui});
