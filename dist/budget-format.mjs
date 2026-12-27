// Exact euro amounts internally; pt-BR compact display, including custom values.
export function parseBudget(input){
 if(typeof input==='number')return Number.isFinite(input)&&input>=0?Math.round(input):null;
 const raw=String(input??'').trim().toLowerCase().replace(/^€\s*/,'').replace(/\s+/g,' ').normalize('NFD').replace(/[\u0300-\u036f]/g,'');
 const m=raw.match(/^([0-9]+(?:[.,][0-9]+)*)(?:\s*(milhoes|milhao|mil|mi|m|k))?$/);
 if(!m)return null;
 let s=m[1],mult=m[2]?(['mil','k'].includes(m[2])?1000:1000000):1;
 if(s.includes(','))s=s.replace(/\./g,'').replace(',','.');
 else if(/^\d{1,3}(?:\.\d{3})+$/.test(s))s=s.replace(/\./g,'');
 else if(!m[2]&&s.includes('.'))return null;
 const value=Number(s)*mult;return Number.isSafeInteger(Math.round(value))&&value>=0?Math.round(value):null;
}
export function formatBudget(input){
 const n=parseBudget(input);if(n===null)return '';
 const fmt=v=>v.toLocaleString('pt-BR',{maximumFractionDigits:3});
 if(n>=1000000&&n%1000===0)return fmt(n/1000000)+(n===1000000?' milhão':' milhões');
 if(n>=1000&&n%1000===0)return fmt(n/1000)+' mil';
 return n.toLocaleString('pt-BR');
}
export const presets=[100000,300000,500000,1000000,2000000,5000000];
