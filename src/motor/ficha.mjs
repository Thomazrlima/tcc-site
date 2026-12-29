// Ficha imediata: usada pelo shell (antes do motor) e pelo motor (enquanto busca o histórico).
// Só mostra o que já está na linha clicada; o que falta vira skeleton, nunca um valor suposto.
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const texto=n=>n?.textContent.replace(/\s+/g,' ').trim()||'';
export const ABAS=[['overview','Visão geral'],['stats','Estatísticas'],['history','Carreira'],['market','Mercado'],['injury','Afastamentos'],['method','Fontes']];
const ROTULOS={Jogos:'Jogos',JOGOS:'Jogos',Minutos:'Minutos',MINUTOS:'Minutos',Gols:'Gols',GOLS:'Gols','Assistências':'Assistências','ASSIST.':'Assistências'};
export const chaveFicha=(id,liga)=>String(id)+'|'+(liga||'');
const nomeArquivo=(id,liga)=>'./fichas-v178/'+encodeURIComponent(chaveFicha(id,liga).replace(/[^\w-]/g,'_'))+'.json.gz';

export function lerLinha(botao){
 const linha=botao.closest('tr,article.candidate,.club-row,.slot-current'),d=botao.dataset,vaga=linha?.matches('.slot-current');
 const visivel=texto(botao)||(vaga?texto(linha.querySelector('#slotHint')):'');
 const r={id:d.profile,liga:d.league||'',fonte:d.source,observacao:d.observationKey,nome:visivel,avatar:'',clube:'',divisao:'',posicao:'',numeros:{},valor:'',data:'',projecao:'',nota:'',faixa:'',rotuloNota:''};
 // O cabeçalho do comparador é uma linha com vários atletas: dela não se copia nada.
 if(!linha||vaga||linha.closest('thead'))return r;
 const html=s=>linha.querySelector(s)?.outerHTML||'';
 r.avatar=html('.avatar');
 r.clube=[...linha.querySelectorAll('.crest')].map(x=>x.outerHTML).join('')+html('.club-label');
 r.divisao=html('.league-badge');
 const nota=linha.querySelector('.score-trigger');
 if(nota){r.nota=(texto(nota.querySelector('span')).match(/\d+(?:[.,]\d+)?/)||[''])[0];r.faixa=nota.dataset.scoreBand||'';r.rotuloNota=texto(nota.querySelector(':scope > small'))}
 if(linha.matches('tr')){
  r.posicao=texto(linha.cells[2].firstChild);
  for(const c of linha.querySelectorAll('td[data-label]')){
   const k=c.dataset.label;
   if(ROTULOS[k])r.numeros[ROTULOS[k]]=texto(c);
   if(k==='Valor de mercado'){r.data=texto(c.querySelector('.market-estimate-sub'));r.valor=[...c.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('').trim()}
  }
  r.projecao=texto(linha.querySelector('.forecast-cell strong'));
 }else{
  r.posicao=texto(linha.querySelector('.candidate-evidence')).split(' · ')[0];
  for(const m of linha.querySelectorAll('.candidate-metrics > div')){const k=ROTULOS[texto(m.querySelector('small'))];if(k)r.numeros[k]=texto(m.querySelector('b'))}
  for(const m of linha.querySelectorAll('.money-line')){const k=texto(m.querySelector('span')),v=texto(m.querySelector('strong'));if(k==='Valor de mercado')r.valor=v;if(k.startsWith('Projeção'))r.projecao=v}
 }
 return r;
}
const linhaVazia=(n,largura='')=>Array.from({length:n},()=>'<span class="skeleton skeleton-line'+largura+'" aria-hidden="true"></span>').join('');
export const blocoVazio=(titulo,tipo='card')=>'<div class="panel wide" data-carregando><h3>'+esc(titulo)+'</h3><div class="skeleton skeleton-'+tipo+'" aria-hidden="true"></div></div>';
export const abas=ativa=>'<div class="profile-tabs"><div class="profile-tab-list" aria-label="Seções da ficha">'+ABAS.map(([k,v])=>'<button type="button" data-profile-tab="'+k+'" aria-pressed="'+(k===ativa)+'" class="'+(k===ativa?'on':'')+'">'+v+'</button>').join('')+'</div></div>';
export function esqueleto(r,aba='overview'){
 const n=Object.entries(r.numeros),valor=x=>x&&x!=='—'?'<b>'+esc(x)+'</b>':'';
 const temporada='<div class="panel wide season-summary"><h3>'+(n.length?'Temporada 2026':'Temporada')+'</h3><div class="season-stats">'+['Jogos','Minutos','Gols','Assistências'].slice(0,/Goleiro/.test(r.posicao)?2:4).map(k=>'<div class="stat">'+(r.numeros[k]?'<b>'+esc(r.numeros[k])+'</b>':linhaVazia(1))+'<span>'+k+'</span></div>').join('')+'</div></div>';
 const mercado='<div class="panel wide valuation-summary"><h3>Valor de mercado</h3><div class="latest-value"><small>'+esc(r.data)+'</small>'+(valor(r.valor)||linhaVazia(1))+'</div>'+(r.projecao&&r.projecao!=='—'?'<div class="money-line projected"><span>Projeção jun/27</span><strong>'+esc(r.projecao)+'</strong></div>':'')+'</div>';
 const nota=r.nota?'<section class="panel wide club-fit-profile"><div class="club-fit-primary"><b>'+esc(r.rotuloNota||'Nota')+'</b><strong data-score-band="'+esc(r.faixa)+'">'+esc(r.nota)+'</strong></div></section>':'';
 const corpo={overview:temporada+mercado+nota+blocoVazio('Desempenho técnico')+blocoVazio('Evolução da produção','chart')+blocoVazio('Histórico de temporadas'),stats:temporada+blocoVazio('Desempenho técnico'),history:blocoVazio('Gols e assistências','chart')+blocoVazio('Trajetória por temporada e liga'),market:mercado+blocoVazio('Evolução do valor de mercado','chart'),injury:blocoVazio('Lesões e afastamentos reportados'),method:blocoVazio('Procedência e cálculo')}[aba];
 return '<div class="player-hero">'+(r.avatar||'<span class="avatar skeleton skeleton-avatar" aria-hidden="true"></span>')+'<div><span class="crumb">FICHA DO JOGADOR</span><h1>'+(r.nome?esc(r.nome):'Carregando jogador')+'</h1><div class="club-line">'+(r.clube||linhaVazia(1))+'</div>'+r.divisao+(r.posicao?'<span class="role-pill">'+esc(r.posicao)+'</span>':'')+'</div><div class="hero-value"><span>RECORTE DA FICHA</span>'+linhaVazia(2)+'</div></div>'
 +'<div class="profile-meta" id="athleteBio">'+['Nascimento','Altura','Peso','Pé dominante','Nacionalidade'].map(k=>'<div><small>'+k+'</small>'+linhaVazia(1)+'</div>').join('')+'</div>'+abas(aba)+'<div class="profile-grid '+aba+'">'+corpo+'</div><p class="sr-only" role="status">Carregando a ficha completa'+(r.nome?' de '+esc(r.nome):'')+'.</p>';
}
export const aviso=(titulo,detalhe)=>'<div class="panel wide empty-result ficha-aviso" role="alert"><h3>'+esc(titulo)+'</h3><p>'+esc(detalhe)+'</p><button type="button" class="primary" data-ficha-tentar>Tentar novamente</button></div>';

// Fichas completas geradas pelo próprio motor no build, para os atletas que o shell já lista.
const fichas=new Map();
export function adiantarPronta(id,liga,opcoes){
 const k=chaveFicha(id,liga);
 if(!fichas.has(k)){
  const p=fetch(nomeArquivo(id,liga),opcoes).then(r=>{if(!r.ok)throw Error('Ficha '+r.status);return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).json()}).then(f=>{if(f.chave!==k)throw Error('Ficha divergente');return f});
  p.catch(()=>fichas.delete(k));fichas.set(k,p);
 }
 return fichas.get(k);
}
export const htmlPronta=(f,aba)=>f.antes+abas(aba).replace(/<\/div>$/,'')+f.temporada+'</div><div class="profile-grid '+aba+'">'+f.abas[aba]+'</div>';
