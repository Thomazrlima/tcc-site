// Shell da V178. Mostra as telas prontas, responde ao primeiro toque e só então dá a vez ao motor.
// Reconstruído de scripts/v156/entry.js + docs/v169/patch-shell.py e conferido com o shell-v177 minificado.
import {parseBudget,formatBudget} from './budget-format-v178.mjs';
import {contagem} from '../../dist/rotulos-v178.mjs';
import {lerLinha,esqueleto,aviso,htmlPronta,adiantarPronta,chaveFicha} from './ficha.mjs';
import {adiantarFicha,economia} from './busca.mjs';
import {historico} from './historico.mjs';
import {BUILD,PACOTES,FICHAS,PRANCHETA,SALVO} from 'motor:dados'; // gerado por scripts/build-motor.mjs

const nomes=['scoutsul-v4-board','scoutsul-v9-settings'];
const preferencias=()=>JSON.stringify(nomes.map(k=>localStorage.getItem(k)));
const el=id=>document.getElementById(id),marca=x=>performance.mark(x),principal=()=>document.querySelector('main');
const hex=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');
const descompactar=dados=>new Response((dados.body||new Blob([dados]).stream()).pipeThrough(new DecompressionStream('gzip')));
const embutido=b64=>descompactar(Uint8Array.from(atob(b64),c=>c.charCodeAt(0))).json();

let pedidoExtra;
const extra=()=>pedidoExtra??=import('./shell-extra-v178.mjs').catch(e=>{pedidoExtra=null;throw e});

/* ---------- cache persistente ---------- */
const banco=new Promise((ok,no)=>{
 const r=indexedDB.open('halftime:returns:'+location.pathname,1);
 r.onupgradeneeded=()=>r.result.createObjectStore('data');
 r.onsuccess=()=>{r.result.onversionchange=()=>r.result.close();ok(r.result)};
 r.onerror=r.onblocked=no;
}).catch(()=>null);
async function transacao(modo,usar){
 try{const d=await banco;if(!d)return;
  return await new Promise((ok,no)=>{const t=d.transaction('data',modo),r=usar(t.objectStore('data'));t.oncomplete=()=>ok(r?.result);t.onerror=t.onabort=no});
 }catch{}
}
// A V177 desistia em 120 ms, menos que a leitura de 1 MB num celular, e baixava tudo outra vez.
const ler=k=>Promise.race([transacao('readonly',s=>s.get(k)),new Promise(ok=>setTimeout(ok,2500))]);
const gravar=(k,v)=>transacao('readwrite',s=>s.put(v,k));
const limparAntigos=()=>transacao('readwrite',s=>{const r=s.getAllKeys();r.onsuccess=()=>{for(const k of r.result)if(/^(startup|engine-data)-/.test(k)&&!PACOTES[k])s.delete(k)}});

/* ---------- pacotes e motor ---------- */
const motor=window.motor??={},documentos=motor.documentos=new Map();
let pacotes,carga,assumir,aquecido=false;
motor.assumir=new Promise(ok=>assumir=ok);
async function pacote(file,esperado){
 let bytes=await ler(file);
 if(bytes instanceof ArrayBuffer&&await hex(bytes)===esperado)marca(file+':cache');
 else for(let i=0;;i++){
  try{
   const r=await fetch('./'+file,{cache:i?'reload':'default',priority:carga?'high':'low'});
   if(!r.ok)throw Error('Pacote '+r.status);
   bytes=await r.arrayBuffer();if(await hex(bytes)!==esperado)throw Error('Pacote divergente');
   gravar(file,bytes);break;
  }catch(e){if(i)throw e;await new Promise(ok=>setTimeout(ok,700))}
 }
 // Cada pacote é aberto assim que chega, enquanto os outros ainda baixam.
 for(const [k,v] of Object.entries(await descompactar(bytes).json()))documentos.set(k,v);
 marca(file+':pronto');
}
function baixarPacotes(){
 if(pacotes)return pacotes;
 pacotes=Promise.all(Object.entries(PACOTES).map(x=>pacote(...x))).then(()=>{motor.literais=documentos.get('literais');documentos.delete('literais');limparAntigos()});
 pacotes.catch(()=>{pacotes=null});
 const l=document.createElement('link');Object.assign(l,{rel:'modulepreload',href:'./engine-v178.mjs'});if(!carga)l.fetchPriority='low';document.head.append(l);
 return pacotes;
}
let modulo;
const carregarMotor=()=>modulo??=baixarPacotes().then(()=>import('./engine-v178.mjs')).catch(e=>{
 // No aquecimento ninguém espera: falhou, tenta de novo na primeira ação.
 if(motor.assumiu||!carga)throw e;
 console.warn('Motor principal indisponível; usando o de reserva',e);marca('engine:wire-fallback');
 documentos.clear();return import('./engine-fallback-v178.mjs');
});

/* ---------- estado da tela ---------- */
const original=el('shell').innerHTML,escutas=new AbortController(),opts={signal:escutas.signal};
let vista=historico.estado().vista,acao,foco,valores={},y,rapido=false,restaurada=false;
let ficha=null,filtroPendente=null,telaFiltro=null;
const aviseStatus=t=>{el('uiFeedback').textContent=t};
const vazio=()=>'<section class="view" aria-busy="true"><p class="sr-only" role="status">Carregando seus filtros.</p>'+Array.from({length:4},()=>'<div class="skeleton skeleton-card" aria-hidden="true"></div>').join('')+'</section>';
// Cortina: cópia inerte do que já estava visível, para a tela não piscar enquanto o motor se instala.
function cortina(html){
 document.querySelector('main[data-cortina]')?.remove();
 const m=principal(),c=html==null?m.cloneNode(true):document.createElement('main');
 if(html!=null)c.innerHTML=html;
 c.hidden=false;c.inert=true;c.dataset.cortina='';m.after(c);
}
const abrirCortina=()=>document.querySelectorAll('main[data-cortina]').forEach(x=>x.remove());

window.rememberBoard=pronto=>{
 try{
  if(!pronto||motor.literais===undefined||el('boardOrder').value!=='clubfit'||!el('boardResults').querySelector('[data-profile]'))return;
  const key=preferencias(),[b,f]=JSON.parse(key).map(JSON.parse);
  if(!b||!f||f.selected.length||b.club!==el('boardClub').value||String(b.year)!==el('boardYear').value||!['2025','2026'].includes(String(b.year))||/carregando|indisponível|não carregou/i.test(b.boardNote?.text||''))return;
  const no=el('board').cloneNode(true);
  for(const c of no.querySelectorAll('input,select')){
   const v=el(c.id).value;
   if(c.tagName==='SELECT')for(const o of c.options)o.toggleAttribute('selected',o.value===v);
   else c.setAttribute('value',v);
  }
  gravar('board',{build:BUILD,key,html:no.innerHTML}).then(()=>marca('return:saved'));
 }catch{}
};
async function retomarPrancheta(key){
 const rec=await ler('board');
 if(!rec||rec.build!==BUILD||rec.key!==key||key!==preferencias())return false;
 const [b]=JSON.parse(key).map(JSON.parse);
 const {clean}=await extra(),corpo=clean.sanitize(rec.html,{RETURN_DOM_FRAGMENT:true,FORBID_TAGS:['style','form','iframe','object','embed','script','base','link','meta'],ADD_TAGS:['use']});
 if(corpo.querySelector('#boardClub')?.value!==b.club||corpo.querySelector('#boardYear')?.value!==String(b.year)||!corpo.querySelector('#boardResults [data-profile]'))return false;
 for(const n of corpo.querySelectorAll('[style]'))if(/url\s*\(|@import/i.test(n.getAttribute('style')))n.removeAttribute('style');
 el('board').replaceChildren(corpo);restaurada=true;marca('return:hit');return true;
}

/* ---------- busca por nome ---------- */
let indice,pedidoIndice,tabela,esperaBusca;
const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
function carregarBusca(){
 pedidoIndice??=extra().then(x=>embutido(x.BUSCA)).then(rs=>{indice=rs;if(!carga&&(el('playerSearch').value||el('uiFeedback').textContent))buscarNome()}).catch(()=>{if(!carga)ativar()});
}
function buscarNome(){
 const q=norm(el('playerSearch').value);
 if(!indice){aviseStatus('Pesquisando jogadores…');carregarBusca();return}
 aviseStatus('');
 const alvo=el('marketResults');tabela??=alvo.innerHTML;
 const vistos=new Set(),rs=indice.filter(([id,ns])=>!vistos.has(id)&&ns.some(n=>n.includes(q))&&vistos.add(id));
 el('marketCount').textContent=contagem(rs.length,'jogador','jogadores');el('moreMarket').classList.toggle('hidden',rs.length<=25);
 if(rs.length){
  if(!alvo.querySelector('tbody'))alvo.innerHTML=tabela;
  alvo.querySelector('tbody').innerHTML=rs.slice(0,25).map(r=>r[2]).join('');
  alvo.querySelector('.market-cards').innerHTML=rs.slice(0,25).map(r=>r[3]).join('');
 }else alvo.innerHTML='<div class="empty-result">Nenhum jogador atende aos filtros.</div>';
 // A prévia só conhece quem passa nos filtros; o motor procura no resto da base assim que a digitação para.
 clearTimeout(esperaBusca);alvo.querySelector('.fora-filtros')?.remove();
 if(q.length>=3){alvo.insertAdjacentHTML('beforeend','<p class="fora-filtros">Procurando também fora dos filtros…</p>');esperaBusca=setTimeout(()=>{if(!carga&&vista==='players')ativar()},900)}
 marca('search:ready');
}

/* ---------- filtros antes do motor ---------- */
function contarLigas(){const xs=[...el('leagueOptions').querySelectorAll('input:not(:disabled)')];el('leagueSelectedCount').textContent=xs.filter(x=>x.checked).length+' de '+xs.length+' selecionadas'}
function marcarAtalhos(){const n=parseBudget(el('budget').value);el('boardBudgetPresets').querySelectorAll('[data-budget]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.budget)===n)))}
function pesos(){const livre=el('customWeights').checked;[55,35,10].forEach((v,i)=>{if(!livre)el('w'+i).value=v;el('w'+i).disabled=!livre;el('w'+i+'v').value=el('w'+i).value+'%'})}
function abrirFiltro(){
 if(carga||!telaFiltro||String(el('boardYear').value)!=='2026')return false;
 const d=el('filterDialog');d.innerHTML=telaFiltro;el('budget').value=el('boardBudget').value;el('advancedFilters').open=false;el('filterError').textContent='';
 contarLigas();marcarAtalhos();d.showModal();marca('filter:shell-open');return true;
}
const lerFiltro=()=>({budget:el('budget').value,minutes:el('minutes').value,minAge:el('minAge').value,maxAge:el('maxAge').value,fresh:el('fresh').value,foot:el('foot').value,historical:el('historical').checked,excludeClub:el('excludeClub').checked,customWeights:el('customWeights').checked,weights:[0,1,2].map(i=>el('w'+i).value),leagues:[...el('leagueOptions').querySelectorAll('input:checked:not(:disabled)')].map(x=>x.value)});
function aplicarFiltro(f){
 const b=el(vista==='players'?'marketFilter':'openFilter');if(!b)return false;b.click();
 if(!el('filterDialog').open)return false;
 const ligas=[...el('leagueOptions').querySelectorAll('input:not(:disabled)')];
 if(f.leagues.some(id=>!ligas.some(x=>x.value===id))){el('filterError').textContent='A disponibilidade de competições mudou. Confira os filtros.';return false}
 for(const k of ['budget','minutes','minAge','maxAge','fresh','foot'])el(k).value=f[k];
 el('historical').checked=f.historical;el('excludeClub').checked=f.excludeClub;ligas.forEach(x=>x.checked=f.leagues.includes(x.value));
 el('customWeights').checked=f.customWeights;el('customWeights').dispatchEvent(new Event('change',{bubbles:true}));
 if(f.customWeights)f.weights.forEach((v,i)=>{el('w'+i).value=v;el('w'+i).dispatchEvent(new Event('input',{bubbles:true}))});
 el('applyFilters').click();marca('filter:live-applied');return true;
}
function cliqueNoFiltro(e,b){
 if(!el('filterDialog').open||!b.closest('#filterDialog'))return false;
 e.preventDefault();
 if(b.id==='closeFilter')el('filterDialog').close();
 else if(b.dataset.budget){el('budget').value=formatBudget(Number(b.dataset.budget));el('budget').removeAttribute('aria-invalid');marcarAtalhos()}
 else if(b.id==='leagueSelectAll'||b.id==='leagueClear'){el('leagueOptions').querySelectorAll('input:not(:disabled)').forEach(x=>x.checked=b.id==='leagueSelectAll');contarLigas()}
 else if(b.id==='resetWeights'){el('customWeights').checked=false;pesos()}
 else if(b.id==='applyFilters'){
  const f=lerFiltro(),erro=t=>{el('filterError').textContent=t};
  if(parseBudget(f.budget)===null)erro('Informe um orçamento válido, por exemplo 300 mil ou 1 milhão.');
  else if(+f.minAge>+f.maxAge)erro('A idade mínima não pode superar a máxima.');
  else if(!f.leagues.length)erro('Selecione pelo menos uma competição.');
  else{filtroPendente=f;acao=null;el('filterDialog').close();marca('filter:shell-apply');ativar()}
 }
 return true;
}

/* ---------- ficha antes do motor ---------- */
function pintarFicha(){
 const f=ficha,alvo=el('profileContent');if(!f)return;
 alvo.innerHTML=f.pronta?htmlPronta(f.pronta,f.aba):f.erro||esqueleto(f.linha,f.aba);
 alvo.setAttribute('aria-busy',String(!f.pronta&&!f.erro));
}
const temPronta=(id,liga)=>String(el('boardYear').value)==='2026'&&!restaurada&&!ficha?.recorte&&FICHAS.has(chaveFicha(id,liga));
function abrirFicha(botao){
 const {profile:id,league:liga,source:fonte,observationKey:obs}=botao.dataset,origem=vista==='profile'?ficha?.origem||'players':vista;
 historico.ir({vista:'profile',id,liga,fonte,obs,de:origem});
 exibirFicha({linha:lerLinha(botao),aba:'overview',origem});
}
function exibirFicha(f){
 const {id,liga}=f.linha;ficha=f;f.pronta=null;f.erro='';acao=null;pintarFicha();mostrar('profile');marca('ficha:imediata');
 // O motor entra depois da primeira pintura, para o toque responder antes de qualquer trabalho longo.
 const depois=()=>requestAnimationFrame(()=>setTimeout(()=>{if(ficha===f)ativar()}));
 if(!id||f.elenco||!temPronta(id,liga)){if(id&&!f.elenco)adiantarFicha(id,liga);depois();return}
 adiantarPronta(id,liga,{priority:'high'}).then(p=>{if(ficha!==f||escutas.signal.aborted)return;f.pronta=p;const topo=scrollY;pintarFicha();scrollTo(0,f.y||topo);marca('ficha:pronta')}).catch(()=>{}).finally(()=>{adiantarFicha(id,liga);depois()});
}
// Reabre a ficha de uma entrada do histórico ou de um link direto; a linha, se ainda existir, dá o que já se sabe.
function fichaDoEstado(s){
 const b=s.elenco?null:[...document.querySelectorAll('main:not([data-cortina]) [data-profile]')].find(x=>x.dataset.profile===s.id&&(!s.liga||x.dataset.league===s.liga)&&x.closest('tr,article.candidate'));
 const linha=b?lerLinha(b):{id:s.id,liga:s.liga||'',fonte:s.fonte,observacao:s.obs,nome:'',avatar:'',clube:'',divisao:'',posicao:'',numeros:{},valor:'',data:'',projecao:'',nota:'',faixa:'',rotuloNota:''};
 historico.travado=!!s.y;
 exibirFicha({linha,aba:s.aba||'overview',origem:s.de||'players',recorte:s.recorte,elenco:s.elenco,y:s.y});
}
// Voltar e avançar antes do motor. Trocar de tela cancela a ficha que estava em carga.
function aplicarEstado(s){
 if(s.vista==='profile'){if(rapido)fichaDoEstado(s);else vista='profile';return}
 ficha=null;acao=null;
 if(!rapido){vista=s.vista;return}
 mostrar(s.vista);scrollTo(0,s.y||0);if(!pronta(s.vista))ativar();
}
const sairDaFicha=()=>historico.voltar(()=>{const de=ficha?.origem||'players';historico.trocar({vista:de,id:null,liga:null,fonte:null,obs:null,elenco:null,clube:null,temporada:null,de:null,aba:null,recorte:null,y:0});aplicarEstado(historico.estado())});

/* ---------- entrega ao motor ---------- */
window.prepareLive=()=>{
 escutas.abort();motor.assumiu=true;aviseStatus('');
 if(!document.querySelector('main[data-cortina]'))cortina(rapido?null:vazio());
 y=scrollY;
 // A entrada atual do histórico manda; durante a troca, um voltar fica anotado e é aplicado no fim.
 historico.ouvir(null);
{const s=historico.estado();window.startView=s.vista==='profile'?s.de||'players':s.vista}
 if(rapido){
  foco=document.activeElement.id;
  for(const id of ['playerSearch','marketBudgetInput','boardBudget'])valores[id]=el(id).value;
  const velha=document.querySelector('main[data-cortina]');
  el('shell').innerHTML=original;el('playerSearch').value=valores.playerSearch;
  principal().after(velha);
 }
 principal().hidden=true;marca('live:render');
};
const mesmoBotao=(raiz,{id,dataset})=>id?el(id):[...raiz.querySelectorAll('button')].find(b=>Object.keys(dataset).length&&Object.keys(dataset).every(k=>b.dataset[k]===dataset[k]));
async function depoisDoMotor(){
 // O motor já desenhou a tela de origem; com ficha aberta, ela volta antes de a cortina sair.
 const a=acao;let abrindo;
 // O toque pode ter mudado de tela enquanto o motor se instalava.
 motor.escutarHistorico();const st=historico.estado(),mesma=ficha&&st.vista==='profile'&&!st.elenco&&ficha.linha.id===st.id&&(ficha.linha.liga||'')===(st.liga||''),f=mesma?ficha:null,alvoY=f?(historico.travado&&f.y||y):st.vista!=='profile'&&st.vista===motor.vista()&&!st.clube&&rapido?y:st.y||0;
 if(st.vista==='profile')abrindo=motor.restaurar(st,f?{linha:f.linha,aba:f.aba,pronta:f.pronta,rolagem:alvoY}:{});
 else if(st.vista!==motor.vista()||st.clube)abrindo=motor.restaurar(st);
 principal().hidden=false;abrirCortina();scrollTo(0,alvoY);marca('live:ready');
 if(st.vista==='profile'){
  await abrindo;
  if(a?.view==='profile'&&motor.vista()==='profile')mesmoBotao(el('profile'),a.button)?.click();
  return;
 }
 if(!rapido)return;
 for(const id of ['marketBudgetInput','boardBudget']){
  if(!valores[id]||valores[id]===el(id).defaultValue&&id!==foco)continue;
  if(id===foco||id===a?.edit){
   el(id).value=valores[id];el(id).dispatchEvent(new Event('input',{bubbles:true}));
   if(id!==foco){el(id).dispatchEvent(new Event('change'));el(id).dispatchEvent(new Event('blur'))}
  }
 }
 if(foco&&el(foco)?.matches('input'))el(foco).focus({preventScroll:true});
 if(filtroPendente){const x=filtroPendente;filtroPendente=null;if(!aplicarFiltro(x))return}
 if(a?.view===vista&&a.button){
  const b=mesmoBotao(el(vista),a.button);
  if(b)b.click();else aviseStatus('Dados atualizados. Selecione novamente.');
 }
}
function ativar(){
 if(carga)return carga;
 marca('live:start');
 if(!rapido){
  cortina(vazio());historico.ouvir(aplicarEstado);
  document.addEventListener('click',e=>{const n=e.target.closest('[data-nav],.halftime-brand');if(n){e.preventDefault();vista=n.dataset.nav||'board';historico.ir({vista})}},opts);
 }
 if(!ficha)aviseStatus('Carregando filtros e dados completos…');
 // Atribuído antes de carregar: a prioridade dos pacotes depende de haver uma ação em espera.
 carga=Promise.resolve();assumir();
 return carga=carregarMotor().then(depoisDoMotor).catch(e=>{
  console.error(e);abrirCortina();principal().hidden=false;
  if(motor.assumiu){aviseStatus('Falha ao carregar. Atualize a página para tentar novamente.');return}
  carga=modulo=null;aviseStatus('');
  if(ficha&&!ficha.pronta){ficha.erro=esqueleto(ficha.linha,ficha.aba).replace(/<div class="profile-grid[\s\S]*$/,'')+aviso('Não foi possível carregar a ficha','Confira a conexão e tente novamente.');pintarFicha()}
  else if(!rapido){principal().querySelector('.view:not(.hidden)')?.insertAdjacentHTML('afterbegin',aviso('Não foi possível carregar os dados','Confira a conexão e tente novamente.'));document.addEventListener('click',e=>{if(e.target.closest('[data-ficha-tentar]')&&!carga)location.reload()},opts)}
  else aviseStatus('Falha ao carregar. Toque novamente para tentar.');
 });
}
// Com a rede quieta, o motor calcula em segundo plano e para antes de tocar na tela.
function aquecer(){
 if(aquecido||carga||document.visibilityState==='hidden'||economia())return;
 aquecido=true;marca('prefetch:start');
 baixarPacotes().then(()=>{const ir=()=>{if(!modulo){marca('motor:aquecendo');carregarMotor().catch(()=>{modulo=null})}};globalThis.requestIdleCallback?requestIdleCallback(ir,{timeout:3000}):setTimeout(ir,200)}).catch(()=>{});
}
function mostrar(proxima){
 vista=proxima;
 if(vista==='players'&&!carga)carregarBusca();
 if(vista!=='profile'&&!prontas.has(vista)){const alvo=vista==='compare'?el('comparison'):el(vista);if(!alvo.querySelector('.skeleton')){(vista==='compare'?el(vista):alvo).setAttribute('aria-busy','true');alvo.insertAdjacentHTML('beforeend',Array.from({length:3},()=>'<div class="skeleton skeleton-card" aria-hidden="true"></div>').join(''))}}
 document.querySelectorAll('main:not([data-cortina]) .view').forEach(n=>n.classList.toggle('hidden',n.id!==vista));
 document.querySelectorAll('[data-nav]').forEach(n=>n.classList.toggle('nav-on',n.dataset.nav===vista));
 scrollTo(0,0);
}
const prontas=new Set();
const pronta=v=>prontas.has(v)||!telasPossiveis.has(v)&&v==='profile';
const telasPossiveis=new Set(['board','players','clubs','sources']);
function receber(v,html){el(v).innerHTML=html;el(v).removeAttribute('aria-busy');prontas.add(v)}
// Prévias das outras abas chegam logo depois da prancheta; até lá a aba mostra skeletons.
async function receberTelas(){
 const x=await extra(),telas=await embutido(x.TELAS);
 if(escutas.signal.aborted)return;
 telaFiltro=telas.filterDialog;delete telas.filterDialog;
 for(const [k,html] of Object.entries(telas))if(!prontas.has(k))receber(k,html);
 marca('shell:telas');
 if(ficha&&!ficha.linha.nome&&!ficha.pronta&&vista==='profile'){const f=ficha,s=historico.estado();const b=[...document.querySelectorAll('[data-profile]')].find(n=>n.dataset.profile===s.id&&n.dataset.league===s.liga&&n.closest('tr,article.candidate'));if(b){f.linha=lerLinha(b);pintarFicha()}}
}
async function iniciar(){
 marca('shell:start');
 const inicial=historico.estado(),personalizado=nomes.some(k=>localStorage.getItem(k)!==null&&localStorage.getItem(k)!==SALVO[k]);
 if(vista==='compare'||inicial.clube&&vista==='clubs'||personalizado&&vista==='profile')return ativar();
 if(personalizado){
  baixarPacotes().catch(()=>{});
  if(vista!=='board'||!await retomarPrancheta(preferencias()))return ativar();
  prontas.add('board');telasPossiveis.clear();
 }else receber('board',await embutido(PRANCHETA));
 window.addEventListener('storage',e=>{if(e.key===null||nomes.includes(e.key)){principal().hidden=true;location.reload()}},opts);
 rapido=true;
 document.addEventListener('error',e=>{const a=e.target;if(!(a instanceof HTMLImageElement))return;if(a.dataset.fallback){const b=document.createElement('span');b.className='avatar fallback';b.textContent=a.dataset.fallback;a.replaceWith(b)}else if(a.dataset.crest)a.style.visibility='hidden'},{...opts,capture:true});
 historico.ouvir(aplicarEstado);
 if(!personalizado)receberTelas().catch(()=>{if(!prontas.has(vista))ativar()});
 if(vista==='profile')fichaDoEstado(inicial);else{mostrar(vista);scrollTo(0,inicial.y||0)}
 document.addEventListener('click',e=>{
  const link=e.target.closest('[data-nav],.halftime-brand');
  if(link){
   e.preventDefault();const proxima=link.dataset.nav||'board';acao=null;ficha=null;
   historico.ir({vista:proxima});mostrar(proxima);if(!telasPossiveis.has(proxima)&&!prontas.has(proxima))ativar()
   return;
  }
  const b=e.target.closest('button');if(!b)return;
  if(cliqueNoFiltro(e,b))return;
  e.preventDefault();
  if(['openFilter','marketFilter'].includes(b.id)&&abrirFiltro())return;
  if(b.dataset.profile)return abrirFicha(b);
  if(ficha&&vista==='profile'){
   if(b.id==='backProfile')return sairDaFicha();
   if(b.dataset.profileTab){ficha.aba=b.dataset.profileTab;historico.trocar({aba:ficha.aba});if(!ficha.erro)pintarFicha();return}
   if(b.matches('.bio-toggle')){const aberto=b.getAttribute('aria-expanded')==='true';b.setAttribute('aria-expanded',String(!aberto));el('athleteBio').classList.toggle('bio-expanded',!aberto);return}
   if('fichaTentar' in b.dataset){ficha.erro='';pintarFicha();ativar();return}
  }
  acao={...acao,view:vista,button:b};ativar();
 },opts);
 // Intenção: tocar sempre adianta; passar o mouse respeita Save-Data.
 let espera;
 const adiantar=b=>{const {profile:id,league:liga}=b.dataset;if(temPronta(id,liga))adiantarPronta(id,liga,{priority:'high'}).catch(()=>{});else adiantarFicha(id,liga)};
 document.addEventListener('pointerover',e=>{clearTimeout(espera);const b=e.pointerType==='mouse'&&!economia()&&e.target.closest('[data-profile]');if(b)espera=setTimeout(adiantar,90,b)},{...opts,passive:true});
 document.addEventListener('pointerdown',e=>{const b=e.target.closest('[data-profile]');if(b)adiantar(b)},{...opts,passive:true});
 document.addEventListener('focusin',e=>{if(e.target.matches('input:not(#playerSearch)')&&!e.target.closest('#filterDialog'))ativar()},opts);
 document.addEventListener('input',e=>{
  const t=e.target;
  if(t.closest('#filterDialog')){if(t.id==='budget')marcarAtalhos();if(t.id==='customWeights')pesos();if(t.closest('#leagueOptions'))contarLigas();if(/^w[0-2]$/.test(t.id))el(t.id+'v').value=t.value+'%';return}
  if(t.id==='playerSearch'&&!carga)return buscarNome();
  acao={view:vista,edit:t.id};ativar();
 },opts);
 document.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.matches('input'))e.target.blur()},opts);
 principal().hidden=false;marca('shell:interactive');
 if(restaurada)ativar();else setTimeout(aquecer,400);
}
iniciar().catch(()=>ativar());
