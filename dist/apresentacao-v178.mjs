// V178: dados prontos para a tela. Só lê o que o motor já tem; não calcula nem altera nota, valor ou projeção.
// Formato e textos combinados no canal entre dados e desenvolvimento; exemplos em scripts/v178/dados/test-apresentacao.mjs.
export const FUNCOES={GK:'Goleiro',FB:'Lateral',CB:'Zagueiro',DM:'Volante',CM:'Meia central',AM:'Meia ofensivo',W:'Ponta',CF:'Centroavante'};
const PLURAL={GK:'goleiros',FB:'laterais',CB:'zagueiros',DM:'volantes',CM:'meias centrais',AM:'meias ofensivos',W:'pontas',CF:'centroavantes'};
const CADASTRO={'Centre-Forward':'CF','Right Winger':'W','Left Winger':'W','Right Midfield':'W','Left Midfield':'W','Attacking Midfield':'AM','Central Midfield':'CM','Defensive Midfield':'DM','Centre-Back':'CB','Left-Back':'FB','Right-Back':'FB','Goalkeeper':'GK'};
export const funcaoDoCadastro=r=>FUNCOES[r]?r:CADASTRO[r]??null;
const milhar=n=>n.toLocaleString('pt-BR'),plural=(n,um,varios)=>milhar(n)+' '+(n===1?um:varios);

// Nota da posição de cadastro ao lado da nota geral. candidato = resolveCandidate(indice,jogador); geral = nota geral já exibida.
export function notaDaFuncao178(jogador,candidato,geral){
 const f=funcaoDoCadastro(jogador?.role),notas=Object.entries(candidato?.roles||{}).filter(([,x])=>Number.isFinite(x.general)).map(([k,x])=>({funcao:k,rotulo:FUNCOES[k],nota:x.general})).sort((a,b)=>b.nota-a.nota);
 const principal=notas.find(x=>x.funcao===f)??null,outras=notas.filter(x=>x!==principal),base={geral:Number.isFinite(geral)?geral:null,cadastro:f,principal,outras};
 if(!Number.isFinite(geral))return {...base,mostrar:false,texto:null};
 if(!notas.length)return {...base,mostrar:false,texto:f?'Sem nota separada como '+FUNCOES[f].toLowerCase()+'. O número é a nota geral.':null};
 if(!f)return {...base,mostrar:false,texto:'Posição de cadastro não confirmada. O número é a média das funções em que ele foi avaliado.'};
 if(!principal)return {...base,mostrar:true,texto:'Sem nota como '+FUNCOES[f].toLowerCase()+'. A nota geral vem de outras funções: '+outras.map(x=>x.rotulo.toLowerCase()).join(', ')+'.'};
 return {...base,mostrar:outras.length>0,texto:outras.length?'A nota geral é a média das '+notas.length+' funções em que ele foi avaliado.':null};
}

// Janela da nota do goleiro. cartao = {savePct,source} do resumo mostrado (keeperCardSummary), quando houver.
export function defesasNaNota178(candidato,cartao=null){
 if(!candidato?.roles?.GK)return null;
 const v=candidato.detail?.values?.savePct,p=candidato.detail?.roles?.GK?.savePct;
 if(Number.isFinite(p)&&Number.isFinite(v))return {usada:true,valor:v,percentil:p,texto:null};
 const c=Number.isFinite(cartao?.savePct)&&cartao.source!=='FotMob';
 return {usada:false,valor:null,percentil:null,texto:'Falta a % de defesas deste goleiro na fonte da nota. Por isso, gols evitados vale sozinho o peso que os dois dividiriam.'+(c?' O cartão mostra '+cartao.savePct.toLocaleString('pt-BR',{maximumFractionDigits:2})+'%, da '+cartao.source+'. A conta é a mesma, mas as duas fontes nem sempre contam o mesmo número de defesas; a nota não mistura fontes.':'')};
}

// Somente para dentro do "?" da projeção. O dono decidiu não mostrar margem na lista, no cartão nem na ficha.
const METODOS={
 'V91-H1-exploratory':{rotulo:'Valor, idade, liga e desempenho',usaDesempenho:true,texto:'A conta usa o último valor de mercado, a idade, a liga, a posição e também minutos, gols e assistências.'},
 'V122-H1-market-only-exploratory':{rotulo:'Histórico de valores, idade e liga',usaDesempenho:false,texto:'A conta usa a evolução dos valores de mercado, a idade e a liga. O desempenho em campo não entra.'},
 'H1-2027-reduced-market-age-partial-pooling':{rotulo:'Valor, idade e liga',usaDesempenho:false,texto:'A conta usa o último valor de mercado, a idade e a liga. O desempenho em campo não entra.'},
 'H1-2027-held-out-BOL-regional':{rotulo:'Valor e idade, com base nas ligas vizinhas',usaDesempenho:false,texto:'Há poucos casos na Bolívia, então a conta foi aprendida em outras ligas da região. O desempenho em campo não entra.'},
 'V98-H1-market-transfer-exploratory':{rotulo:'Valor, idade e liga principal, para quem trocou de liga',usaDesempenho:false,texto:'Ele jogou em mais de uma liga. A conta usa o valor, a idade e a liga em que mais atuou. O desempenho em campo não entra, e há poucos casos parecidos para conferir.'}};
export function projecaoNaAjuda178(p,{dinheiro,data}){
 if(!p||![p.lower90EUR,p.upper90EUR,p.priorMarketEUR,p.forecastMedianEUR].every(Number.isFinite))return null;
 const m=METODOS[p.method]??{rotulo:'Método não identificado',usaDesempenho:null,texto:''};
 const contem=p.lower90EUR<=p.priorMarketEUR&&p.priorMarketEUR<=p.upper90EUR,meses=Math.round((Date.parse(p.targetCutoff)-Date.parse(p.priorMarketDate))/2629800000);
 const [a,b,v]=[p.lower90EUR,p.upper90EUR,p.priorMarketEUR].map(dinheiro),dia=data(p.priorMarketDate);
 return {dataValor:p.priorMarketDate,valor:p.priorMarketEUR,projecao:p.forecastMedianEUR,faixa:[p.lower90EUR,p.upper90EUR],faixaContemValor:contem,meses,metodo:p.method,rotuloMetodo:m.rotulo,usaDesempenho:m.usaDesempenho,
  paragrafos:[
   'Partimos do valor de mercado de '+dia+' ('+v+') e projetamos até '+data(p.targetCutoff)+', cerca de '+meses+' meses depois.',
   'O valor pode ficar entre '+a+' e '+b+'. '+(contem?'O valor de hoje está dentro dessa faixa: não dá para cravar que ele vai subir ou cair.':'O valor de hoje fica fora dessa faixa, o que é raro nesta base.'),
   'Essa faixa foi testada em prazos de cerca de 6 meses. Em '+meses+' meses o mercado muda mais, então a margem de erro real é maior.',
   m.texto,'É uma estimativa de valor de mercado, não o preço da negociação, e não entra na nota.'].filter(Boolean)};
}

// Aviso para o destino escolhido. opta = tabela de força usada pela nota.
export function forcaNoDestino178(ligaDestino,opta,ligas){
 const to=opta[ligaDestino];if(!Number.isFinite(to))return null;
 const descontos=ligas.filter(l=>Number.isFinite(opta[l])&&opta[l]<to).map(l=>({liga:l,fator:opta[l]/to})).sort((a,b)=>a.fator-b.fator);
 return {semDesconto:!descontos.length,descontos,texto:descontos.length?null:'Para clubes desta liga, a nota não dá desconto por nível do campeonato: ir bem na Bolívia vale o mesmo que ir bem na Série A. Leve isso em conta na comparação.'};
}

// Empate técnico: só para encaixes da mesma função e do mesmo clube, já em ordem.
// Mexendo até 20% nos pesos de cada medida, distâncias de 1,5 ponto ou mais trocam de ordem em menos de 5% das vezes.
export const MARGEM_EMPATE=1.5;
export function empates178(notas){
 const saida=[];let i=0,grupo=0;
 while(i<notas.length){let j=i;while(j<notas.length&&Number.isFinite(notas[i])&&notas[i]-notas[j]<MARGEM_EMPATE-1e-9)j++;j=Math.max(j,i+1);grupo++;
  for(let k=i;k<j;k++)saida.push({posicao:k+1,grupo,empatado:j-i>1,primeiroDoGrupo:k===i,tamanho:j-i});i=j}
 return saida;
}
export const TEXTO_EMPATE='Empate técnico: menos de 1,5 ponto do primeiro do grupo. A ordem entre eles pode mudar com um pequeno ajuste no peso das medidas.';

// Matriz liga × função. jogadores = lista atual; resolver = jogador => candidato do índice (ou null).
export function coberturaPorFuncao178(jogadores,resolver,ligas){
 const m=Object.fromEntries(ligas.map(l=>[l,Object.fromEntries(Object.keys(FUNCOES).map(f=>[f,{jogadores:0,comNota:0}]))]));
 for(const r of jogadores){const f=funcaoDoCadastro(r.role);if(!f||!m[r.league])continue;m[r.league][f].jogadores++;if(Number.isFinite(resolver(r)?.roles?.[f]?.general))m[r.league][f].comNota++}
 return m;
}
export function textoCobertura178({elegiveis,comEncaixe,funcao}){
 const n=elegiveis-comEncaixe;if(!elegiveis)return null;
 return plural(elegiveis,'jogador atende','jogadores atendem')+' aos filtros, '+milhar(comEncaixe)+' com encaixe calculado.'+(n?' '+(n===1?'O outro aparece com a nota geral, que vem de outra função.':'Os outros '+milhar(n)+' aparecem com a nota geral, que vem de outras funções, ou sem nota.'):'')+(funcao==='CF'||funcao==='GK'?' Chile, Equador, Peru e Bolívia não têm encaixe para '+PLURAL[funcao]+': a fonte não traz '+(funcao==='CF'?'os gols esperados':'os gols evitados')+' dessas ligas.':'');
}
