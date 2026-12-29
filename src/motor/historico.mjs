// Histórico do navegador, um só para shell e motor (fica em window.motor.historico e atravessa a troca).
// Cada tela é uma entrada {ht,n,vista,y,...}. Diálogo aberto também é, para que voltar feche o diálogo.
const VISTAS=['board','players','clubs','compare','sources','profile'];
// campo do estado -> parâmetro da URL
const CAMPOS={vista:'view',id:'id',liga:'liga',fonte:'fonte',obs:'obs',elenco:'elenco',clube:'clube',temporada:'temporada',de:'de',aba:'aba',recorte:'recorte'};
const chave=s=>s.vista==='profile'?['profile',s.id,s.liga,s.fonte,s.obs,s.elenco,s.elenco?s.clube+'|'+s.temporada:''].map(x=>x??'').join('~'):s.vista;
function criar(){
 let ouvinte=null,relogio=null,voltando=false,perdido=false;const fila=[],dialogos=new Map();
 const daUrl=()=>{const q=new URLSearchParams(location.search),s={};for(const [k,p] of Object.entries(CAMPOS))if(q.get(p))s[k]=q.get(p);
  if(!VISTAS.includes(s.vista)||s.vista==='profile'&&!s.id)return {vista:'board'};
  if(s.vista==='profile'&&!VISTAS.slice(0,4).includes(s.de))s.de=s.elenco?'clubs':'players';return s};
 const url=s=>{const q=new URLSearchParams(location.search);for(const [k,p] of Object.entries(CAMPOS)){if(s[k]!=null&&s[k]!=='')q.set(p,s[k]);else q.delete(p)}return location.pathname+'?'+q+location.hash};
 const ler=()=>history.state?.ht?history.state:{ht:1,n:0,y:0,...daUrl()};
 const gravar=(s,nova)=>{
  // Um objeto que não possa ser clonado nunca impede a navegação.
  try{history[nova?'pushState':'replaceState'](s,'',url(s))}catch{const {linhaObs,registro,meta,...leve}=s;try{history[nova?'pushState':'replaceState'](leve,'',url(leve))}catch{}}
  atual=ler();
 };
 let atual=ler();history.scrollRestoration='manual';
 {const {dialogo,...s}=atual;history.replaceState(s,'');atual=s}
 const h={
  travado:false,estado:()=>atual,chave,
  ir(s){
   if(voltando){fila.push(()=>h.ir(s));return}
   clearTimeout(relogio);h.travado=false;
   if(!atual.dialogo&&chave(s)===chave(atual)){h.trocar(s);return}
   // Diálogo aberto no topo: a tela nova ocupa a entrada dele.
   if(atual.dialogo)gravar({ht:1,n:atual.n,y:0,...s});
   else{gravar({...atual,y:Math.round(scrollY)});gravar({ht:1,n:atual.n+1,y:0,...s},true)}
  },
  trocar(s){if(voltando){fila.push(()=>h.trocar(s));return}if(Object.keys(s).some(k=>(typeof s[k]!=='object'||s[k]===null)&&(atual[k]??null)!==(s[k]??null)))gravar({...atual,...s})},
  voltar(semHistorico){if(atual.n>0)history.back();else semHistorico()},
  ouvir(f){ouvinte=f;if(f&&perdido){perdido=false;return true}return false},
 };
 addEventListener('popstate',()=>{
  clearTimeout(relogio);const antes=atual;atual=ler();
  const mesma=atual.n===antes.n&&chave(atual)===chave(antes);
  // O que foi escolhido dentro do diálogo (temporada, clube) passa para a tela de baixo.
  if(mesma&&antes.dialogo){const {dialogo,y,...resto}=antes;gravar({...atual,...resto})}
  if(voltando){voltando=false;for(const f of fila.splice(0))f();return}
  // Avançar para um diálogo que já não existe: volta à tela dele.
  if(mesma&&atual.dialogo&&!antes.dialogo){voltando=true;history.back();return}
  for(const [d,n] of [...dialogos].reverse())if(n>(atual.dialogo||0)){dialogos.delete(d);if(d.open)d.close()}
  if(mesma)return; // só um diálogo mudou
  if(ouvinte)ouvinte(atual);else perdido=true;
 });
 const salvar=()=>{if(!h.travado&&!voltando)h.trocar({y:Math.round(scrollY)})};
 addEventListener('scroll',()=>{clearTimeout(relogio);relogio=setTimeout(salvar,250)},{passive:true});
 for(const e of ['wheel','touchmove','keydown'])addEventListener(e,()=>{h.travado=false},{passive:true});
 // Recarregar ou sair: a posição da última rolagem precisa estar na entrada.
 addEventListener('pagehide',()=>{clearTimeout(relogio);salvar()});
 const abrir=HTMLDialogElement.prototype.showModal;let serie=0;
 HTMLDialogElement.prototype.showModal=function(){
  abrir.call(this);if(dialogos.has(this))return;
  const n=++serie+(atual.dialogo||0);serie=n;dialogos.set(this,n);
  const registrar=()=>{const topo=atual.dialogo,vivo=[...dialogos].some(([d,k])=>k===topo&&d.open);if(this.open&&dialogos.has(this))gravar({...atual,y:Math.round(scrollY),dialogo:n},!topo||vivo)};
  if(voltando)fila.push(registrar);else registrar();
  this.addEventListener('close',()=>{
   if(!dialogos.delete(this))return; // fechado pelo próprio voltar
   if(atual.dialogo===n&&!voltando){voltando=true;history.back()}
  },{once:true});
 };
 return h;
}
export const historico=(window.motor??={}).historico??=criar();
