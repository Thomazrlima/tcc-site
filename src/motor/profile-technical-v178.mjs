const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),fmt=v=>Number.isFinite(v)?v.toLocaleString('pt-BR',{maximumFractionDigits:2}):'—';
const names={big_chances_missed_p90:'Grandes chances perdidas /90',errors_lead_to_shot_p90:'Erros que geraram finalização /90',penalties_won_p90:'Pênaltis conquistados /90',penalties_conceded_p90:'Pênaltis cometidos /90',xgot_p90:'xG no alvo /90',non_penalty_xg_p90:'xG sem pênaltis /90',dispossessed_p90:'Perdas de bola /90',fouls_won_p90:'Faltas sofridas /90',fouls_committed_p90:'Faltas cometidas /90',dribbled_past_p90:'Dribles sofridos /90',penalty_saves_p90:'Pênaltis defendidos /90',penalty_goals_conceded_p90:'Gols de pênalti sofridos /90',penalty_save_pct:'Defesa de pênaltis',errors_leading_goal_p90:'Erros que geraram gol /90',goals_p90:'Gols /90',assists_p90:'Assistências /90',xg_p90:'xG /90',xa_p90:'xA /90',shots_p90:'Finalizações /90',shots_on_target_p90:'Chutes no alvo /90',shot_accuracy_pct:'Precisão das finalizações (%)',shot_conversion_pct:'Conversão de finalizações',accurate_passes_p90:'Passes certos /90',attempted_passes_p90:'Passes tentados /90',pass_accuracy_pct:'Acerto de passes',accurate_long_balls_p90:'Bolas longas certas /90',long_ball_accuracy_pct:'Acerto de bolas longas',line_breaking_passes_p90:'Passes que quebram linhas /90',chances_created_p90:'Chances criadas /90',big_chances_created_p90:'Grandes chances criadas /90',dribbles_won_p90:'Dribles certos /90',dribble_success_pct:'Acerto de dribles',progressive_carries_p90:'Conduções progressivas /90',aerial_duels_won_p90:'Duelos aéreos ganhos /90',aerial_duels_won_pct:'Duelos aéreos ganhos (%)',duels_won_p90:'Duelos ganhos /90',duels_attempted_p90:'Duelos disputados /90',duels_won_pct:'Duelos ganhos (%)',headed_shots_p90:'Cabeceios /90',crosses_completed_p90:'Cruzamentos certos /90',cross_accuracy_pct:'Acerto de cruzamentos',touches_p90:'Toques /90',opposition_box_touches_p90:'Toques na área /90',tackles_p90:'Desarmes /90',interceptions_p90:'Interceptações /90',recoveries_p90:'Recuperações /90',clearances_p90:'Afastamentos /90',blocks_p90:'Bloqueios /90',final_third_recoveries_p90:'Recuperações no terço final /90',defensive_actions_p90:'Ações defensivas /90',saves_p90:'Defesas /90',save_pct:'Taxa de defesas',goals_prevented_p90:'Gols evitados /90',goals_conceded_p90:'Gols sofridos /90',high_claims_p90:'Saídas aéreas /90',sweeper_actions_p90:'Ações fora do gol /90',clean_sheets_p90:'Jogos sem sofrer gols /90',clean_sheets_total:'Jogos sem sofrer gols',saves_total:'Defesas',goals_conceded_total:'Gols sofridos'};
const groups={ 'Finalização':['goals_p90','xg_p90','xgot_p90','non_penalty_xg_p90','big_chances_missed_p90','shots_p90','shots_on_target_p90','shot_accuracy_pct','shot_conversion_pct','headed_shots_p90','opposition_box_touches_p90'],'Criação e progressão':['assists_p90','xa_p90','chances_created_p90','big_chances_created_p90','penalties_won_p90','line_breaking_passes_p90','dribbles_won_p90','dribble_success_pct','progressive_carries_p90'],'Passe e participação':['accurate_passes_p90','attempted_passes_p90','pass_accuracy_pct','accurate_long_balls_p90','long_ball_accuracy_pct','crosses_completed_p90','cross_accuracy_pct','touches_p90','dispossessed_p90','fouls_won_p90'],'Defesa e duelos':['duels_attempted_p90','duels_won_p90','duels_won_pct','aerial_duels_won_p90','aerial_duels_won_pct','tackles_p90','interceptions_p90','recoveries_p90','clearances_p90','blocks_p90','final_third_recoveries_p90','defensive_actions_p90','errors_lead_to_shot_p90','penalties_conceded_p90','dribbled_past_p90','fouls_committed_p90'],'Goleiro':['saves_p90','save_pct','goals_prevented_p90','goals_conceded_p90','saves_total','goals_conceded_total','clean_sheets_total','high_claims_p90','sweeper_actions_p90','clean_sheets_p90','penalty_saves_p90','penalty_goals_conceded_p90','penalty_save_pct','errors_leading_goal_p90']};
const summaryKeys={
 GK:['save_pct','goals_prevented_p90','saves_p90','goals_conceded_p90','clean_sheets_total','pass_accuracy_pct','long_ball_accuracy_pct','high_claims_p90'],
 DEF:['duels_won_pct','aerial_duels_won_pct','interceptions_p90','tackles_p90','clearances_p90','pass_accuracy_pct','line_breaking_passes_p90','recoveries_p90'],
 MID:['chances_created_p90','xa_p90','pass_accuracy_pct','line_breaking_passes_p90','accurate_long_balls_p90','duels_won_pct','recoveries_p90','progressive_carries_p90'],
 ATT:['xg_p90','shot_conversion_pct','shots_on_target_p90','chances_created_p90','xa_p90','dribbles_won_p90','aerial_duels_won_pct','pass_accuracy_pct']};
function roleGroup(role){return role==='Goalkeeper'?'GK':/Back/.test(role||'')?'DEF':/Midfield/.test(role||'')?'MID':'ATT'}
// V177: both views use one coherent source/exposure. Do not merge rates across providers.
const valid=(m,k)=>Number.isFinite(m?.v)&&(m.v>=0||k==='goals_prevented_p90')&&(m.unit!=='%'||m.v<=100);
const metricsOf=x=>Object.fromEntries(Object.entries(x?.metrics||{}).filter(([k,m])=>Object.hasOwn(names,k)&&valid(m,k)));
const same=(a,b)=>a!=null&&b!=null&&String(a)===String(b);
const exposure=(a,b)=>Number.isFinite(a?.games)&&a.games>0&&Number.isFinite(a?.minutes)&&a.minutes>0&&a.games===b?.games&&a.minutes===b?.minutes;
const count=x=>Object.keys(x.metrics||{}).length;
const rankPhase=x=>x.phase?.startsWith('MEX1-')?(x.phase.endsWith('-A')?2:1):x.phase?.endsWith('-C')?2:x.phase?.endsWith('-A')?1:3;
const sourceKey=x=>[x.label,x.providerId||'',x.clubId||'',x.phase||'',x.games??'',x.minutes??''].join('|');
export function technicalScopes(h,role,records,espn,clubName=()=>null,keeper=null,historical=false){
 const clubs=[...new Set((h?.clubs||h?.clubIds||[]).map(String))];
 if(!clubs.length)return [];
 const sources=[];
 for(const x of records||[]){
  if(!clubs.includes(String(x.clubId))||!(x.minutes>0)||!Number.isFinite(x.minutes)||!x.providerId||(historical&&!x.exactExposure))continue;
  if(x.phase&&x.phase.split('-')[0]!==h.league)continue;
  const metrics=metricsOf(x);
  if(!count({metrics}))continue;
  sources.push({...x,metrics,label:'FotMob',name:clubName(x.clubId)||x.providerClub,period:x.phaseLabel||String(h.season)});
 }
 if(!historical&&espn&&Number.isFinite(espn.minutes)&&espn.minutes>0&&
    (espn.clubId!=null?clubs.includes(String(espn.clubId)):clubs.length===1||espn.scopeVerified===true)){
  const metrics=metricsOf(espn);if(count({metrics}))sources.push({...espn,metrics,label:'ESPN',period:String(h.season),name:espn.clubId!=null?clubName(espn.clubId):null});
 }
 const unique=new Map();
 for(const x of sources){const key=sourceKey(x),prev=unique.get(key);if(!prev||count(x)>count(prev))unique.set(key,x);}
 const rows=[...unique.values()];
 // Match the actual selected exposure, not just name or league. A verified GK card supplies
 // exact matching metric observations; the input is not recomputed or summed.
 for(const x of rows)if(role==='Goalkeeper'&&keeper?.source===x.label&&exposure(x,keeper)&&
    (clubs.length===1||x.clubId==null)&&(!h.fotmobPhase||x.label==='ESPN'||x.phase===h.fotmobPhase)){
  for(const [k,v,u] of [['saves_p90',keeper.savesP90,'/90'],['save_pct',keeper.savePct,'%'],['saves_total',keeper.savesTotal,'total']])
   if(valid({v,unit:u}))x.metrics[k]={v,unit:u};
 }
 const scopeRank=x=>{
  const matchClub=clubs.length===1&&(x.clubId==null?x.label==='ESPN':same(x.clubId,clubs[0]));
  const fitPhase=x.label==='FotMob'&&!!h.fotmobPhase&&x.phase===h.fotmobPhase;
  const exact=matchClub&&exposure(x,h);
  const primary=h.displayScope?.startsWith('FotMob')?'FotMob':h.displayScope?.includes('ESPN')?'ESPN':null;
  const keep=role==='Goalkeeper'&&keeper?.source===x.label&&exposure(x,keeper)&&matchClub;
  return [Number(keep),Number(fitPhase&&exact),Number(exact),Number(fitPhase),Number(primary===x.label),Number(x.exactExposure===true||x.verifiedAdvanced===true),count(x),Number(x.label==='FotMob'),rankPhase(x)];
 };
 rows.sort((a,b)=>{const A=scopeRank(a),B=scopeRank(b);for(let i=0;i<A.length;i++)if(A[i]!==B[i])return B[i]-A[i];return sourceKey(a).localeCompare(sourceKey(b));});
 return rows.map((x,i)=>({...x,id:'scope'+i}));
}
export function splitTechnicalMetrics(source,role){
 const available=Object.keys(source.metrics||{}),ordered=Object.values(groups).flat().filter(k=>available.includes(k));
 const preferred=summaryKeys[roleGroup(role)].filter(k=>available.includes(k));
 // The summary is a compact selection of up to six, not a competing data source.
 const selected=[...new Set([...preferred,...ordered,...available])].slice(0,6);
 return {summary:selected,advanced:available.filter(k=>!selected.includes(k))};
}
function row(k,m){return '<div class="tech-stat-row" data-tech-key="'+esc(k)+'"><span>'+esc(names[k]||k)+'</span><b>'+fmt(m.v)+(m.unit==='%'?'%':'')+'</b></div>'}
function renderRows(source,advanced,role){
 const split=splitTechnicalMetrics(source,role),keys=advanced?split.advanced:split.summary;
 if(!keys.length)return '<p class="tech-empty">'+(advanced?'Nenhuma métrica adicional neste recorte.':'Sem estatísticas no recorte.')+'</p>';
 if(!advanced)return '<div class="tech-stat-list">'+keys.map(k=>row(k,source.metrics[k])).join('')+'</div>';
 const seen=new Set();const html=Object.entries(groups).map(([name,ks])=>{
  const list=ks.filter(k=>keys.includes(k)&&!seen.has(k));list.forEach(k=>seen.add(k));
  return list.length?'<section class="tech-stat-group"><h4>'+esc(name)+'</h4><div class="tech-stat-list">'+list.map(k=>row(k,source.metrics[k])).join('')+'</div></section>':'';
 }).join('');
 const left=keys.filter(k=>!seen.has(k));return html+(left.length?'<section class="tech-stat-group"><h4>Outras métricas</h4><div class="tech-stat-list">'+left.map(k=>row(k,source.metrics[k])).join('')+'</div></section>':'');
}
const scopeText=x=>[x.name,x.period,Number.isFinite(x.games)?fmt(x.games)+' jogos':null,fmt(x.minutes)+' min'].filter(Boolean).join(' · ');
const rememberedScope=new Map();
function renderPanel(scopes,role,profileKey){
 if(!scopes.length)return '';
 const pane=(x,mode)=>'<div data-tech-content="'+mode+'" data-tech-scope="'+x.id+'" data-tech-scope-key="'+esc(sourceKey(x))+'" '+(mode==='advanced'||x.id!=='scope0'?'hidden':'')+'><div class="tech-source-meta">'+esc(scopeText(x))+'</div>'+renderRows(x,mode==='advanced',role)+'</div>';
 const provenance='<div class="tech-source-info" hidden>'+scopes.map(x=>'<div data-tech-source="'+x.id+'" '+(x.id==='scope0'?'':'hidden')+'><p>Fonte: '+esc(x.label)+(x.link&&/^https:\/\//.test(x.link)?' · <a href="'+esc(x.link)+'" target="_blank" rel="noopener">Consultar ↗</a>':'')+'. O resumo e as métricas adicionais usam este mesmo recorte; não se somam fontes.</p></div>').join('')+(scopes.length>1?'<p>Outros recortes disponíveis</p><div class="tech-source-options">'+scopes.map(x=>'<button type="button" data-tech-scope-choice="'+x.id+'" aria-pressed="'+(x.id==='scope0')+'">'+esc(x.label+' · '+scopeText(x))+'</button>').join('')+'</div>':'')+'</div>';
 return '<section class="panel wide profile-tech" data-tech-profile="'+esc(profileKey)+'"><div class="tech-head"><h3>Desempenho técnico</h3><button type="button" class="tech-info" aria-label="Fonte e recorte das estatísticas" aria-expanded="false">?</button></div><div class="tech-modes" data-active="summary" aria-label="Tipo de estatística"><button type="button" data-tech-mode="summary" aria-pressed="true">Resumidas</button><button type="button" data-tech-mode="advanced" aria-pressed="false">Avançadas</button></div>'+provenance+scopes.map(x=>pane(x,'summary')+pane(x,'advanced')).join('')+'</section>';
}
export function technicalProfilePanel(id,h,role,records,espn,clubName,keeper=null){
 if(Number(h?.season)!==2026)return '';
 return renderPanel(technicalScopes(h,role,records[h.league+'|'+id]||[],espn,clubName,keeper),role,[id,h.league,h.season,...(h.clubs||h.clubIds||[]).map(String).sort()].join('|'));
}
export function bindTechnicalProfiles(root){
 for(const panel of root.querySelectorAll('.profile-tech')){
  const key=panel.dataset.techProfile,prior=rememberedScope.get(key),match=[...panel.querySelectorAll('[data-tech-scope-key]')].find(p=>p.dataset.techScopeKey===prior?.scopeKey);let mode=prior?.mode||'summary',scope=match?.dataset.techScope||'scope0',info=false;
  const update=()=>{panel.querySelector('.tech-modes').dataset.active=mode;for(const b of panel.querySelectorAll('[data-tech-mode]'))b.setAttribute('aria-pressed',String(b.dataset.techMode===mode));for(const p of panel.querySelectorAll('[data-tech-content]'))p.hidden=p.dataset.techContent!==mode||p.dataset.techScope!==scope;for(const x of panel.querySelectorAll('[data-tech-source]'))x.hidden=x.dataset.techSource!==scope;for(const b of panel.querySelectorAll('[data-tech-scope-choice]'))b.setAttribute('aria-pressed',String(b.dataset.techScopeChoice===scope));panel.querySelector('.tech-source-info').hidden=!info;panel.querySelector('.tech-info').setAttribute('aria-expanded',String(info));const pane=[...panel.querySelectorAll('[data-tech-scope]')].find(p=>p.dataset.techScope===scope);rememberedScope.set(key,{scopeKey:pane?.dataset.techScopeKey,mode});};
  for(const b of panel.querySelectorAll('[data-tech-mode]'))b.onclick=()=>{mode=b.dataset.techMode;update()};
  for(const b of panel.querySelectorAll('[data-tech-scope-choice]'))b.onclick=()=>{scope=b.dataset.techScopeChoice;update()};
  panel.querySelector('.tech-info').onclick=()=>{info=!info;update()};update();
 }
}

// Historical source slices: preserve the same approved Resumidas/Avançadas card and binder.
// Only verified canonical club matches are returned. No current provider data may fill an older season.
const historicalFiles=new Set(['BRA1-2024','BRA1-2025','BRA2-2024','BRA2-2025','ARG-2024','ARG-2025','CLPD-2024','CLPD-2025','PER1-2025']);
const histTechnicalCache=new Map();
export function historicalTechnicalAvailable(h){return !!h&&historicalFiles.has(String(h.league)+'-'+String(h.season))}
export function filterHistoricalTechnical(id,h,records) {
 if(!historicalTechnicalAvailable(h))return [];
 const clubs=(h.clubs||h.clubIds||[]).map(String);
 if(!clubs.length)return [];
 const rows=records?.players?.[String(id)]||[],seen=new Set();
 return rows.filter(x=>{
  if(String(x.id)!==String(id)||x.league!==h.league||Number(x.season)!==Number(h.season)||!x.clubId||!clubs.includes(String(x.clubId))||!x.exactExposure||!Number.isFinite(x.minutes)||x.minutes<=0||!Number.isFinite(x.games)||x.games<=0||!Object.values(x.metrics||{}).some(m=>Number.isFinite(m?.v)))return false;
  const key=[x.providerId,x.clubId,x.providerTeamId,x.phase].join('|');
  if(seen.has(key))return false;seen.add(key);return true;
 }).sort((a,b)=>a.phase.localeCompare(b.phase)||String(a.providerClub).localeCompare(String(b.providerClub)));
}
export async function loadHistoricalTechnical(id,h){
 if(!historicalTechnicalAvailable(h))return [];
 const key=h.league+'-'+h.season;
 if(!histTechnicalCache.has(key))histTechnicalCache.set(key,fetch('./historical-fotmob/'+key+'.json').then(r=>{if(!r.ok)throw Error('Dados FotMob históricos indisponíveis');return r.json()}).catch(e=>{histTechnicalCache.delete(key);throw e}));
 try{return filterHistoricalTechnical(id,h,await histTechnicalCache.get(key));}catch(e){console.warn(e);return [];}
}
export function historicalTechnicalProfilePanel(id,h,role,records,clubName=()=>null){
 const approved=filterHistoricalTechnical(id,h,{players:{[id]:records}});
 return renderPanel(technicalScopes(h,role,approved,null,clubName,null,true),role,[id,h.league,h.season,...(h.clubs||h.clubIds||[]).map(String).sort()].join('|'));
}
