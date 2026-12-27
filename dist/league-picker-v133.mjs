import {competitions,competitionLogo} from './competitions.mjs';
export const activeKeys=Object.freeze(['BRA1','BRA2','ARG','MEX1','COL1','URU1','CLPD','ECU1','PER1','BOL1']);
export const activeLeagues=Object.freeze(Object.fromEntries(activeKeys.map(k=>[k,competitions[k]])));
export const activeLeague=k=>activeKeys.includes(k);
const esc=x=>String(x??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const check='<svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="m5 10 3 3 7-7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
export function leagueCards(mode,selected=[],disabled=[]){
 const isMulti=mode==='multi', group=(title,keys)=>'<section class="league-picker-group"><h4>'+title+'</h4><div class="league-picker-grid">'+keys.map(k=>{
   const v=activeLeagues[k],on=selected.includes(k),off=disabled.includes(k),body='<span class="league-picker-mark"><img src="'+competitionLogo(k)+'" alt=""></span><span class="league-picker-text"><b>'+esc(k.startsWith('BRA')?v.short:v.name)+'</b><small>'+esc(v.country)+'</small></span><span class="league-picker-check">'+check+'</span>';
   return isMulti?'<label class="league-picker-card"><input type="checkbox" value="'+k+'" '+(on?'checked ':'')+(off?'disabled ':'')+'>'+body+'</label>':'<button type="button" class="league-picker-card" data-'+(mode==='club'?'pick-league':'league')+'="'+k+'" aria-pressed="'+on+'" '+(off?'disabled ':'')+'>'+body+'</button>';
 }).join('')+'</div></section>';
 return group('Brasil',activeKeys.slice(0,2))+group('América Latina',activeKeys.slice(2));
}
