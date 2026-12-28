from pathlib import Path
d=Path(__file__).resolve().parent
for src,dst in [('new/app-v168.mjs','new/app-v170.mjs'),('wire-src/return-engine-v168.mjs','wire-src/return-engine-v170.mjs'),('new/engine-fallback-src-v168.mjs','new/engine-fallback-src-v170.mjs')]:
 s=(d/src).read_text()
 s="import {keeperCardSummary} from './keeper-card-v170.mjs';\n"+s
 a="function candidate(r,assign=false,contextual=false){const d=statDisplay(r),"
 b="function candidate(r,assign=false,contextual=false){const d=statDisplay(r),gk=keeperCardSummary(r,d,espn2026),"
 assert s.count(a)==1
 s=s.replace(a,b)
 a="(r.fotmobProviderSeason?'FotMob · '+esc(r.fotmobProviderSeason):(d.displayScope?esc(d.displayScope):'Temporada 2026'))"
 b="(gk?.scope?esc(gk.scope):r.fotmobProviderSeason?'FotMob · '+esc(r.fotmobProviderSeason):(d.displayScope?esc(d.displayScope):'Temporada 2026'))"
 assert s.count(a)==1
 s=s.replace(a,b)
 a="[['JOGOS',d.games],['MINUTOS',d.minutes],['GOLS',d.goals],['ASSIST.',d.assists]].map(([k,v])=>'<div><small>'+k+'</small><b>'+fmt(v)+'</b></div>')"
 b="(gk?[['JOGOS',gk.games],['MINUTOS',gk.minutes],['DEFESAS',gk.saves],['% DEFESAS',gk.savePct,'%']]:[['JOGOS',d.games],['MINUTOS',d.minutes],['GOLS',d.goals],['ASSIST.',d.assists]]).map(([k,v,u])=>'<div><small>'+k+'</small><b>'+fmt(v)+(Number.isFinite(v)?u||'':'')+'</b></div>')"
 assert s.count(a)==1
 s=s.replace(a,b)
 start=s.index('async function renderMarket(){');end=s.index('const fmtDate=',start);pre=s[:start];post=s[end:];s=s[start:end]
 a="<th>Gols</th><th>Ass.</th><th>Valor de mercado</th>"
 b="'+(query.latest&&role==='Goalkeeper'?'<th>Defesas</th><th>% defesas</th>':'<th>Gols</th><th>Ass.</th>')+'<th>Valor de mercado</th>"
 assert s.count(a)==1,(src,s.count(a))
 s=s.replace(a,b)
 a="map(r=>{const d=statDisplay(r);return '<tr><td><div class=\"namecell\">'"
 b="map(r=>{const d=statDisplay(r),gk=query.latest&&role==='Goalkeeper'?keeperCardSummary(r,d,espn2026):null;return '<tr><td><div class=\"namecell\">'"
 assert s.count(a)==1
 s=s.replace(a,b)
 a="(d.displayScope?'<small>'+esc(d.displayScope)+'</small>':'')+'</div></div></td>"
 b="(gk?.scope?'<small>'+esc(gk.scope)+'</small>':d.displayScope?'<small>'+esc(d.displayScope)+'</small>':'')+'</div></div></td>"
 assert s.count(a)==1
 s=s.replace(a,b)
 a="""+fmt(d.games)+'</td><td class="numeral" data-label="Minutos">'+fmt(d.minutes)+'</td><td class="numeral" data-label="Gols">'+fmt(d.goals)+'</td><td class="numeral" data-label="Assistências">'+fmt(d.assists)+'</td>"""
 b="""+fmt(gk?gk.games:d.games)+'</td><td class="numeral" data-label="Minutos">'+fmt(gk?gk.minutes:d.minutes)+'</td>'+(gk?'<td class="numeral" data-label="Defesas">'+fmt(gk.saves)+'</td><td class="numeral" data-label="% defesas">'+fmt(gk.savePct)+(Number.isFinite(gk.savePct)?'%':'')+'</td>':'<td class="numeral" data-label="Gols">'+fmt(d.goals)+'</td><td class="numeral" data-label="Assistências">'+fmt(d.assists)+'</td>')+'"""
 assert s.count(a)==1,(src,s.count(a))
 s=s.replace(a,b)
 s=s.replace("rs.length?'<table><thead>","rs.length?'<table'+(query.latest&&role==='Goalkeeper'?' class=\"keeper-market-table\"':'')+'><thead>")
 s=pre+s+post
 s=s.replace("classList.toggle('hidden',active.role!=='Goalkeeper')","classList.toggle('hidden',active.role!=='Goalkeeper'||state.budgetBasis!=='historical')")
 s=s.replace("classList.toggle('hidden',role!=='Goalkeeper')","classList.toggle('hidden',role!=='Goalkeeper'||state.budgetBasis!=='historical')")
 s=s.replace("$('filterSummary').textContent=active.role==='Goalkeeper'?","$('filterSummary').textContent=active.role==='Goalkeeper'&&state.budgetBasis==='historical'?")
 (d/dst).write_text(s)
