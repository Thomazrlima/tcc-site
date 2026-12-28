const el=id=>document.getElementById(id), mark=x=>performance.mark(x);
const original=el('shell').innerHTML, controls=new AbortController(), opts={signal:controls.signal};
let view=new URLSearchParams(location.search).get('view')||'board',loading,action,focus,values={},y,fast=false;
let index,request;
const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
function loadSearch(){
 request??=new Response(new Blob([Uint8Array.from(atob('SEARCHDATA'),c=>c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).json().then(rows=>{
  index=rows;
  if(!loading&&(el('playerSearch').value||el('uiFeedback').textContent))search()
 }).catch(()=>{if(!loading)activate()})
}
let table;
function search(){
 const q=norm(el('playerSearch').value);
 if(!index){status('Pesquisando jogadores…');loadSearch();return}
 status('');
 const results=el('marketResults');
 table??=results.innerHTML;
 const seen=new Set(),rows=index.filter(([id,names])=>!seen.has(id)&&names.some(n=>n.includes(q))&&seen.add(id));
 el('marketCount').textContent=rows.length+' atletas';
 el('moreMarket').classList.toggle('hidden',rows.length<=25);
 if(rows.length){
  if(!results.querySelector('tbody'))results.innerHTML=table;
  results.querySelector('tbody').innerHTML=rows.slice(0,25).map(r=>r[2]).join('');
  results.querySelector('.market-cards').innerHTML=rows.slice(0,25).map(r=>r[3]).join('');
 }else results.innerHTML='<div class="empty-result">Nenhum jogador atende aos critérios.</div>';
 mark('search:ready');
}
function status(text){el('uiFeedback').textContent=text}
window.prepareLive=()=>{
 controls.abort();
 status('');
 window.startView=view;
 if(fast){
  y=scrollY;
  focus=document.activeElement.id;
  for(const id of ['playerSearch','marketBudgetInput','boardBudget'])values[id]=el(id).value;
  el('shell').innerHTML=original;
  el('playerSearch').value=values.playerSearch;
 }
 document.querySelector('main').hidden=false;
 mark('live:render');
};
function activate(){
 if(loading)return loading;
 mark('live:start');
 if(!fast)document.addEventListener('click',e=>{
   const nav=e.target.closest('[data-nav],.halftime-brand');
   if(nav){e.preventDefault();view=nav.dataset.nav||'board'}
 },opts);
 status('Carregando critérios e dados completos…');
 for(const file of ['startup-v136-1.json.gz','startup-v136-2.json.gz','startup-v136-3.json.gz']){
  const link=document.createElement('link');
  Object.assign(link,{rel:'preload',as:'fetch',crossOrigin:'anonymous',href:'./'+file});
  document.head.append(link);
 }
 return loading=import('./engine-v138.mjs').then(async()=>{
  mark('live:ready');
  if(!fast)return;
  scrollTo(0,y);
  for(const id of ['marketBudgetInput','boardBudget']){
   if(!values[id]||values[id]===el(id).defaultValue&&id!==focus)continue;
   if(id===focus||id===action?.edit){
    el(id).value=values[id];
    el(id).dispatchEvent(new Event('input',{bubbles:true}));
    if(id!==focus){el(id).dispatchEvent(new Event('change'));el(id).dispatchEvent(new Event('blur'))}
   }
  }
  if(focus&&el(focus)?.matches('input'))el(focus).focus({preventScroll:true});
  if(action?.view===view&&action.button){
   if(view==='clubs'&&action.button.dataset.profile)await window.clubReady;
   const {id,dataset}=action.button;
   const target=id?el(id):[...el(view).querySelectorAll('button')].find(btn=>Object.keys(dataset).length&&Object.keys(dataset).every(k=>btn.dataset[k]===dataset[k]));
   if(target)target.click();else status('Dados atualizados. Selecione novamente.');
  }
 }).catch(e=>{console.error(e);status('Falha ao carregar. Atualize a página para tentar novamente.');document.querySelector('main').hidden=false});
}
function show(next){
 view=next;
 if(view==="players"&&!loading)loadSearch();
 document.querySelectorAll('.view').forEach(n=>n.classList.toggle('hidden',n.id!==view));
 document.querySelectorAll('[data-nav]').forEach(n=>n.classList.toggle('nav-on',n.dataset.nav===view));
 scrollTo(0,0);
}
async function start(){
 mark('shell:start');
 const bytes=Uint8Array.from(atob('PACKED'),c=>c.charCodeAt(0));
 const [views,saved]=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
 if(!Object.hasOwn(views,view)||Object.entries(saved).some(([k,v])=>localStorage.getItem(k)!==null&&localStorage.getItem(k)!==v))return activate();
 fast=true;
 document.addEventListener("error",e=>{const a=e.target;if(!(a instanceof HTMLImageElement))return;if(a.dataset.fallback){const b=document.createElement("span");b.className="avatar fallback";b.textContent=a.dataset.fallback;a.replaceWith(b)}else if(a.dataset.crest)a.style.visibility="hidden"},{...opts,capture:true});
 for(const [k,html] of Object.entries(views))el(k).innerHTML=html;
 show(view);
 document.addEventListener('click',e=>{
  const link=e.target.closest('[data-nav],.halftime-brand');
  if(link){
   e.preventDefault();
   const next=link.dataset.nav||'board';
   action=null;
   if(Object.hasOwn(views,next))show(next);
   else {view=next;activate()}
   return;
  }
  const button=e.target.closest('button');
  if(button){e.preventDefault();action={...action,view,button};activate()}
 },opts);
 document.addEventListener('focusin',e=>{if(e.target.matches("input:not(#playerSearch)"))activate()},opts);
 document.addEventListener('input',e=>{if(e.target.id==="playerSearch"&&!loading)return search();action={view,edit:e.target.id};activate()},opts);
 document.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.matches('input'))e.target.blur()},opts);
 document.querySelector('main').hidden=false;
 mark('shell:interactive');
}
start().catch(()=>activate());
