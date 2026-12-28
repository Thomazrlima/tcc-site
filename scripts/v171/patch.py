from pathlib import Path
d=Path(__file__).resolve().parent
for src,dst in [('new/app-v170.mjs','new/app-v171.mjs'),('wire-src/return-engine-v170.mjs','wire-src/return-engine-v171.mjs'),('new/engine-fallback-src-v170.mjs','new/engine-fallback-src-v171.mjs')]:
 s=(d/src).read_text()
 for a,b,n in [
 ("from './keeper-card-v170.mjs'","from './keeper-card-v171.mjs'",1),
 ("keeperCardSummary(r,d,espn2026)","keeperCardSummary(r,d,espn2026,fotmobCandidate(fotmobRanking,r))",2),
 ("['DEFESAS',gk.saves]","['DEFESAS/90',gk.savesP90]",1),
 ("<th>Defesas</th><th>% defesas</th>","<th>Def./90</th><th>% defesas</th>",1),
 ('data-label="Defesas">\'+fmt(gk.saves)','data-label="Defesas/90">\'+fmt(gk.savesP90)',1),
 ]:
  assert s.count(a)==n,(src,a,s.count(a))
  s=s.replace(a,b)
 # In the comparison, keep primary league counts and technical exposure distinct.
 start=s.index("function renderCompare(){");end=s.index("function clubRosterMeta(",start);pre=s[:start];post=s[end:];s=s[start:end]
 a="const anyGK=rs.some(r=>r.role==='Goalkeeper'),allGK=rs.every(r=>r.role==='Goalkeeper');const metrics="
 b="const anyGK=rs.some(r=>r.role==='Goalkeeper'),allGK=rs.every(r=>r.role==='Goalkeeper'),currentGK=anyGK&&Number($('boardYear').value)===2026,gkSummary=new Map(rs.filter(r=>r.current&&r.role==='Goalkeeper').map(r=>[r,keeperCardSummary(r,statDisplay(r),espn2026,fotmobCandidate(fotmobRanking,r))]));const gk=(r)=>gkSummary.get(r);const metrics="
 assert s.count(a)==1;s=s.replace(a,b)
 a="['Minutos',r=>r.minutes,fmt,true],['Gols'"
 b="['Minutos',r=>r.minutes,fmt,true],...(currentGK?[['Jogos do recorte técnico',r=>gk(r)?.scope?gk(r).games:null,fmt,false],['Minutos do recorte técnico',r=>gk(r)?.scope?gk(r).minutes:null,fmt,false],['Defesas /90 (recorte técnico)',r=>gk(r)?.savesP90,fmt,false],['Taxa de defesas (recorte técnico)',r=>gk(r)?.savePct,x=>Number.isFinite(x)?fmt(x)+'%':'—',false],['Defesas registradas ESPN (total)',r=>gk(r)?.savesTotal,fmt,false]]:[]),['Gols'"
 assert s.count(a)==1;s=s.replace(a,b)
 a=".flatMap(([,ks])=>ks))].map(k=>["
 b=".flatMap(([,ks])=>ks))].filter(k=>!currentGK||!['savesTotal','saves','savePct'].includes(k)).map(k=>["
 assert s.count(a)==1;s=s.replace(a,b)
 a=",['Defesas',r=>r.saves,fmt,false],['% de defesas',r=>r.savePct,fmt,false]"
 b=",...(currentGK?[]:[['Defesas',r=>r.saves,fmt,false],['% de defesas',r=>r.savePct,fmt,false]])"
 assert s.count(a)==1;s=s.replace(a,b)
 a="'Goleiros: métricas ESPN no recorte apresentado.'"
 b="'Goleiros: taxas no recorte técnico indicado; fontes e fases podem diferir.'"
 assert s.count(a)==1;s=s.replace(a,b)
 a="+'</span><button data-compare=\"'+r.id+'\">Remover"
 b="+'</span>'+(currentGK&&gk(r)?.scope?'<span class=\"scope-badge\">Defesas: '+esc(gk(r).scope)+'</span>':'')+'<button data-compare=\"'+r.id+'\">Remover"
 assert s.count(a)==1,(src,a);s=s.replace(a,b)
 a="Nos goleiros, comparar apenas recorte equivalente: dados parciais de outubro ou titularidades observadas."
 b="Nos goleiros, taxas usam o recorte técnico identificado e totais não são inferidos de taxas; CBF e outras observações primárias permanecem nas linhas de liga."
 assert s.count(a)==1;s=s.replace(a,b)
 s=pre+s+post
 (d/dst).write_text(s)
