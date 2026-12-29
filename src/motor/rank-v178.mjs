export const leagues={BRA1:'Brasil • Série A',BRA2:'Brasil • Série B',ARG:'Argentina',CLPD:'Chile',PER1:'Peru'};
export const roles={'Left Winger':'Ponta esquerda','Right Winger':'Ponta direita','Centre-Forward':'Centroavante','Attacking Midfield':'Meia ofensivo','Central Midfield':'Meia central','Defensive Midfield':'Volante','Left-Back':'Lateral esquerdo','Right-Back':'Lateral direito','Centre-Back':'Zagueiro','Left Midfield':'Meia esquerdo','Right Midfield':'Meia direito','Second Striker':'Segundo atacante'};
const plain=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
export function rank(rows,q){
 const w=q.weights||[55,35,10],sum=w.reduce((a,b)=>a+b,0);
 const candidates=rows.filter(r=>r.valid&&r.scores&&r.scores.every(Number.isFinite)&&r.value>0&&r.value<=q.budget&&r.age!==null&&r.age>=q.minAge&&r.age<=q.maxAge&&r.minutes>=q.minutes&&r.days>=0&&r.days<=q.fresh&&q.leagues.includes(r.league)&&(!q.role||r.role===q.role)&&(!q.historical||r.source==='historical')&&(!q.excludeSport||(!(r.clubIds||[]).includes('8718')&&!/(^|[;|,])\s*Sport(?: Club (?:do )?Recife)?\s*($|[;|,])/i.test(r.club)))&&(!q.search||plain(r.name).includes(plain(q.search))));
 const scored=candidates.map(r=>({...r,fit:sum?w.reduce((s,x,i)=>s+x*r.scores[i],0)/sum:0})).sort((a,b)=>b.fit-a.fit||b.minutes-a.minutes||a.value-b.value||a.id.localeCompare(b.id));
 // Candidate from two leagues: retain the best qualifying record, never sum inconsistent periods.
 if(q.dedupe===false)return scored;
 const ids=new Set();return scored.filter(r=>!ids.has(r.id)&&ids.add(r.id));
}
