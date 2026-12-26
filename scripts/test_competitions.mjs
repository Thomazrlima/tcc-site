import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {competitions,competitionName,competitionLogo} from '../dist/competitions.mjs';
const dir=new URL('../dist/',import.meta.url), app=fs.readFileSync(new URL('app.mjs',dir),'utf8');
const ctx={competitions,competitionName,competitionLogo,esc:s=>String(s??'').replace(/[&<>"']/g,''),fmt:n=>String(n),per90:(x,m)=>m>0?x*90/m:null};
const helpers=app.slice(app.indexOf('const leagueBadge='),app.indexOf('const icon='));
const fns=app.slice(app.indexOf('function careerChart('),app.indexOf('function valueChart('));
const fn=vm.runInNewContext(helpers+fns+';({leagueBadge,leagueLegend,careerChart,performanceChart,rateChart})',ctx);
assert.equal(Object.keys(competitions).length,5);
for(const k of Object.keys(competitions)){
 assert.ok(competitionName(k).length>4);
 assert.notEqual(competitionName(k),k);
 assert.ok(fs.existsSync(new URL(competitionLogo(k),dir)));
 assert.ok(fn.leagueBadge(k).includes('assets/leagues/'+k+'.webp'));
}
const rows=[{season:2025,league:'BRA2',minutes:1638,goals:5,assists:4},{season:2023,league:'BRA2',minutes:1200,goals:4,assists:2},{season:2020,league:'BRA1',minutes:819,goals:2,assists:1}];
for(const f of [fn.careerChart,fn.performanceChart,fn.rateChart]){
 const h=f(rows);
 assert.equal((h.match(/class="competition-tick"/g)||[]).length,3);
 assert.ok(h.includes('Brasileirão Série A')&&h.includes('Brasileirão Série B'));
 assert.ok(h.includes('Série A')&&h.includes('Série B'));
 assert.ok(!h.includes('>BRA1<')&&!h.includes('>BRA2<'));
}
assert.ok(app.includes("openPicker('profileSeason','profileSeason')"));
assert.ok(app.includes('checked>\'+leagueBadge(k)'));
console.log('PASS: cinco divisões, 3 gráficos de histórico, legendas, logos e seletor.');
