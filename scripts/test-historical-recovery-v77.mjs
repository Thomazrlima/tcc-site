import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const read=p=>JSON.parse(fs.readFileSync(new URL('../dist/'+p,import.meta.url)));
const idx=read('latam-data/index.json');
test('historical official match views are complete by source census, not imputed years',()=>{
 for(const [lg,y]of [['MEX1',2024],['MEX1',2025],['ECU1',2024],['ECU1',2025],['COL1',2024],['COL1',2025]]){
  const r=idx.coverage.find(x=>x.league===lg&&x.year===y);assert(r);
  const view=r.source==='ESPN'&&r.file.includes('partidas')?r:r.secondaryCoverage;
  assert.equal(view.source,'ESPN');assert(view.file.includes('partidas'));const a=read('latam-data/'+view.file);assert.equal(a.length,view.rows);
  for(const x of a){if(x[3]!=null)assert(x[3]>=0);if(x[4]!=null)assert(x[4]>=0);if(x[5]!=null&&x[4]!=null)assert(x[4]>=x[5]);assert(x[9]<=x[10]);if(x[13]!=null)assert(String(x[14]).startsWith(String(y)+'-'));assert(!['0','af:43331'].includes(String(x[0])));}
  assert.equal(view.rankingValidated,false);
 }
});
test('all exposed primary/secondary legacy views exclude invalid IDs and original files remain accessible',()=>{
 for(const c of idx.coverage){for(const a of [c,c.secondaryCoverage].filter(Boolean)){
  if(!a.file)continue;const rows=read('latam-data/'+a.file);assert.equal(rows.length,a.rows);
  if(a.source==='API')assert(rows.every(r=>!['0','','None'].includes(String(r[0]))));
  if(a.rawFile){const raw=read('latam-data/'+a.rawFile);assert(raw.length>=rows.length+a.identityQuarantined);}
 }}
});
test('historical roster quarantine is structural: no demonstrably collided placeholder ID remains',()=>{
 const root=new URL('../dist/historical-rosters/',import.meta.url);for(const f of fs.readdirSync(root)){if(!f.endsWith('.json'))continue;const d=JSON.parse(fs.readFileSync(path.join(fileURLToPath(root),f)));for(const r of Object.values(d))if(r.players){assert(r.players.every(p=>!['af:43331','0'].includes(String(p.id))));assert.equal(r.relatedCount,r.players.length);}}
});
