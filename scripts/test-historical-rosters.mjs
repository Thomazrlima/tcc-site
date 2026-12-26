import fs from 'node:fs';
import assert from 'node:assert/strict';
import {playerClubFit,selectTeamStyle} from '../dist/club-fit.mjs';
import {calibrationIndex} from '../dist/league-calibration.mjs';
const read=f=>JSON.parse(fs.readFileSync(new URL('../dist/'+f,import.meta.url)));
const index=read('historical-roster-index.json');
const metas=Object.values(index.rosters);assert.equal(metas.length,616);assert.equal(metas.filter(r=>r.primary).length,614);assert.equal(metas.reduce((s,r)=>s+r.relatedCount,0),25585);
let total=0;for(const cid of new Set(metas.map(x=>x.clubId))){const all=read('historical-rosters/'+cid+'.json');for(const m of Object.values(all)){assert.equal(m.players.length,m.relatedCount);assert.equal(new Set(m.players.map(p=>p.sourceId)).size,m.players.length);assert(m.players.every(r=>r.games>=r.starts&&r.listed>=r.games&&(!r.tccLinked||r.tcc)));total+=m.players.length;}}
assert.equal(total,25585);
const sport=metas.filter(x=>x.clubId==='8718').sort((a,b)=>a.season-b.season);assert.deepEqual(sport.map(x=>x.relatedCount),[43,45,42,44,41,55]);assert(sport.every(x=>x.expectedMatches===38&&x.observedMatches===38));assert.equal(Object.keys(index.lineups).length,616);
const d=read('data.json').players,cs=read('league-calibration.json'),i=calibrationIndex(d,cs.tcc),teams=read('team-style.json').profiles,ps=read('player-style.json').records;const player=d.find(r=>r.name==='Ronaldo Tavares');const cal=i.get(player.league+'|'+player.id);assert(cal);
for(const cid of ['8718','189','614']){const t=selectTeamStyle(teams,cid,2025);if(!t)continue;const x=playerClubFit(player,t,ps[player.league+'|'+player.id],'Centre-Forward',cal);assert(x.rows.find(r=>r.key==='goals').basis==='liga-calibrada');assert.equal(x.rows.find(r=>r.key==='goals').percentile,cal.points[1]);assert.equal(x.rows.find(r=>r.key==='assists').percentile,cal.points[0]);assert(x.rows.find(r=>r.key==='conversion').basis==='liga-local');console.log(cid,x.lower,x.coverage);}
console.log('PASS: 25.585 relacionados em 616 recortes, 614 fontes melhores, Sport 38 jogos por época, 616 XIs, calibração padrão.');
