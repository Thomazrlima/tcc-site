// V178, correções de cálculo e a nova nota do goleiro:
// 1. gols, assistências, chances e grandes chances valem 0 quando a fonte cobre o atleta e ele não tem nenhuma.
//    A fonte só lista quem tem 1 ou mais; até a V177 quem não aparecia era tratado como "sem dado".
//    Sem cobertura da medida na fase ou sem minutos do atleta na fonte, o dado continua ausente.
// 2. a nota geral do goleiro deixa de contar bolas longas certas, que a fonte não traz, e divide o
//    peso de gols evitados com a % de defesas (ver fotmob-ranking-v178.mjs).
import {correcoes178} from './correcoes-v178-data.mjs';
import {rankingTechnicalRecords as registros} from './profile-ranking-evidence-v178.mjs';
const igual=(a,b)=>Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<1e-6;
const METRICAS={g:'goals_p90',a:'assists_p90',c:'chances_created_p90',b:'big_chances_created_p90'};
export function installCorrecoes178(index,overlay,season){
 let aplicadas=0,recusadas=0;
 for(const [k,a] of Object.entries(correcoes178.candidatos)){
  const c=index.candidates[k];
  if(!c||!igual(c.general,a.antes)||a.funcoes&&!Object.entries(a.funcoes).every(([f,[antes]])=>igual(c.roles[f]?.general,antes))){recusadas++;continue}
  const values={...c.detail.values};for(const [m,v] of Object.entries(a.valores))if(!Number.isFinite(values[m]))values[m]=v;
  const n={...c,detail:{...c.detail,values}};
  if(a.funcoes){
   n.detail.roles=Object.fromEntries(Object.entries(c.detail.roles).map(([f,p])=>[f,a.pct[f]?{...p,...a.pct[f]}:p]));
   n.roles=Object.fromEntries(Object.entries(c.roles).map(([f,z])=>[f,a.funcoes[f]?{...z,general:a.funcoes[f][1],...(z.neutralCorrection!==undefined?{neutralCorrection:a.funcoes[f][2]}:{})}:z]));
   n.general=a.depois;
   if(c.neutralCorrection!==undefined){const l=Object.values(a.funcoes);n.neutralCorrection=l.reduce((s,x)=>s+x[2],0)/l.length}
  }
  index.candidates[k]=n;if(overlay?.candidates?.[k])overlay.candidates[k]=n;aplicadas++;
 }
 for(const [k,[antes,depois]] of Object.entries(correcoes178.temporada))if(season?.[k]&&igual(season[k].general,antes)){season[k]={...season[k],general:depois};aplicadas++}else recusadas++;
 if(recusadas)console.warn('Correções V178: '+recusadas+' registros divergentes foram mantidos como estavam');
 return {aplicadas,recusadas};
}
// % de defesas de quem só tem o total da competição (dois clubes na mesma liga), no formato que a janela lê.
export function goleiroTemporada178(r){
 const g=correcoes178.temporadaGoleiro?.[[r.league,r.season,r.id].join('|')];if(!g)return null;
 const p={savePct:g.percentil},v={savePct:g.savePct};return {roles:{GK:{}},detail:{values:v,roles:{GK:p}}};
}
// Gols e assistências do cartão, da lista, da comparação e da ficha.
export function zerosCartao178(r,d){
 const z=correcoes178.cartao[r.league+'|'+r.id];if(!z||!d)return d;
 const falta=z.filter(m=>!Number.isFinite(d[m]));return falta.length?{...d,...Object.fromEntries(falta.map(m=>[m,0]))}:d;
}
// Painel "Desempenho técnico": completa só as quatro medidas, no mesmo recorte da fonte.
export function zerosPerfil178(x){
 const z=correcoes178.perfil[x?.phase+'|'+x?.providerId+'|'+x?.minutes];if(!z)return x;
 const falta=[...z].map(k=>METRICAS[k]).filter(m=>!Number.isFinite(x.metrics?.[m]?.v));
 return falta.length?{...x,metrics:{...x.metrics,...Object.fromEntries(falta.map(m=>[m,{v:0,unit:'/90'}]))}}:x;
}
export function rankingTechnicalRecords(id,h,...resto){
 const p=registros(id,h,...resto),k=h.league+'|'+String(id),l=p?.[k];if(h.season!==2026||!l)return p;
 const n=l.map(zerosPerfil178);return n.some((x,i)=>x!==l[i])?{...p,[k]:n}:p;
}
