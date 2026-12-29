// Presentation only: exact measured function percentiles, not a new score.
import {melhorQue} from './rotulos-v178.mjs';
const labels={goals:'Gols',assists:'Assistências',xg:'Gols esperados (xG)',xa:'Assistências esperadas (xA)',shotsOn:'Chutes no alvo',passes:'Passes certos',longPasses:'Bolas longas certas',lineBreak:'Passes que quebram linhas',chances:'Chances criadas',bigChances:'Grandes chances criadas',dribble:'Dribles certos',boxTouches:'Toques na área',tackles:'Desarmes',interceptions:'Interceptações',recoveries:'Recuperações',clearances:'Afastamentos',finalThirdRecoveries:'Recuperações no terço final',goalsPrevented:'Gols evitados',saves:'Defesas',claims:'Saídas aéreas',sweeper:'Ações fora do gol',savePct:'% de defesas'};
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=x=>Number(x).toLocaleString('pt-BR',{maximumFractionDigits:2});
const medida=(k,v)=>k==='savePct'?Number(v).toLocaleString('pt-BR',{maximumFractionDigits:1})+'%':fmt(v)+' /90';
export const percentileBand=x=>!Number.isFinite(x)||x<0||x>100?null:x>=200/3?'high':x<=100/3?'low':'mid';
export function selectPercentiles(c,role){
 const p=c?.detail?.roles?.[role],v=c?.detail?.values;
 if(!c?.roles?.[role]||!p||!v||!Number.isFinite(c.minutes)||c.minutes<=0||typeof c.phase!=='string'||!c.phase)return null;
 const all=Object.keys(p).filter(k=>!(role==='GK'&&['goals','assists','chances','bigChances'].includes(k))&&Object.hasOwn(labels,k)&&percentileBand(p[k])!==null&&Number.isFinite(v[k])).sort((a,b)=>p[b]-p[a]);
 if(!all.length)return null;
 const top=all.filter(k=>percentileBand(p[k])==='high').slice(0,2),bottom=all.filter(k=>percentileBand(p[k])==='low').slice(-2).reverse();
 const picked=[...top,...bottom];for(const k of all)if(picked.length<4&&!picked.includes(k))picked.push(k);
 const map=k=>({key:k,label:labels[k],percentile:p[k],value:v[k],band:percentileBand(p[k])});
 return {featured:picked.map(map),remaining:all.filter(k=>!picked.includes(k)).map(map),count:all.length,phase:c.phase,minutes:c.minutes,role};
}
export function renderPercentileReadout(c,role,competitionName){
 const s=selectPercentiles(c,role);if(!s)return '';
 const cell=m=>{const x=m.percentile,b=m.band,descr=b==='high'?'Terço superior':b==='low'?'Terço inferior':'Terço intermediário';return '<div class="pct-item"><div class="pct-label">'+esc(m.label)+'<small>'+medida(m.key,m.value)+'</small></div><div class="pct-scale" aria-hidden="true"><span class="pct-fill '+b+'" style="width:'+x+'%"></span><i></i></div><span class="pct-chip '+b+'" title="'+descr+' da posição na liga" aria-label="'+melhorQue(x)+' da posição na liga; '+descr+'"><span aria-hidden="true">'+(b==='high'?'↑':b==='low'?'↓':'•')+'</span> '+melhorQue(x)+'</span></div>'};
 const phase=s.phase.endsWith('-C')?'Clausura':s.phase.endsWith('-A')?'Apertura':'2026',lg=competitionName(s.phase.split('-')[0]);
 return '<div class="pct-preview"><div class="pct-h"><h4>Indicadores da função</h4><details class="pct-help"><summary aria-label="Entenda a comparação">?</summary><p>“Melhor que 90%” quer dizer que o jogador supera 90% de quem atua na mesma posição, liga e fase. Verde: terço superior; vermelho: terço inferior; cinza: terço intermediário. A marca na barra indica a mediana. Volume de ações não mede qualidade isoladamente. Não altera a nota; sem evidência comparável não há classificação.</p></details></div><div class="pct-scope">'+esc(lg)+' · '+phase+' · '+fmt(s.minutes)+' min · comparado com a posição na liga</div><div class="pct-grid">'+s.featured.map(cell).join('')+'</div>'+(s.remaining.length?'<details class="pct-more"><summary>Ver todos os indicadores <span>'+s.count+'</span></summary><div class="pct-grid">'+s.remaining.map(cell).join('')+'</div></details>':'')+'</div>';
}
