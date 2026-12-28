// Pacotes de inicialização da V178.
// O build troca coleções homogêneas por colunas (menos bytes e menos JSON.parse) e só aceita a troca
// quando JSON.stringify(abrir(fechar(x))) === JSON.stringify(x), inclusive na ordem das chaves.
const VAZIO='\u0001';
const objeto=v=>v!==null&&typeof v==='object'&&!Array.isArray(v);
const mesmaForma=(x,chaves)=>{let i=0;for(const k of Object.keys(x)){while(i<chaves.length&&chaves[i]!==k)i++;if(i++>=chaves.length)return false}return true};
function colunas(linhas){
 const chaves=[...new Set(linhas.flatMap(Object.keys))];
 if(!chaves.length||chaves.length>200||linhas.some(x=>!mesmaForma(x,chaves)))return null;
 const cheias=linhas.reduce((n,x)=>n+Object.keys(x).length,0);
 return cheias<.3*chaves.length*linhas.length?null:chaves;
}
export function fechar(v){
 if(Array.isArray(v)){
  if(v.length>=4&&v.every(x=>objeto(x)&&Object.keys(x).length)){const k=colunas(v);if(k)return {$c:v.length,k,v:k.map(c=>fechar(v.map(x=>Object.hasOwn(x,c)?x[c]:VAZIO)))}}
  return v.map(fechar);
 }
 if(!objeto(v))return v;
 const linhas=Object.values(v);
 if(linhas.length>=4&&linhas.every(x=>objeto(x)&&Object.keys(x).length)){const k=colunas(linhas);if(k)return {$m:Object.keys(v),k,v:k.map(c=>fechar(linhas.map(x=>Object.hasOwn(x,c)?x[c]:VAZIO)))}}
 return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,fechar(x)]));
}
function linhas(n,chaves,cols){
 const abertas=cols.map(abrir),out=new Array(n);
 for(let i=0;i<n;i++){const o={};for(let j=0;j<chaves.length;j++){const x=abertas[j][i];if(x!==VAZIO)o[chaves[j]]=x}out[i]=o}
 return out;
}
export function abrir(v){
 if(v===null||typeof v!=='object')return v;
 if(Array.isArray(v)){for(let i=0;i<v.length;i++){const x=v[i];if(x!==null&&typeof x==='object')v[i]=abrir(x)}return v}
 if(v.$c)return linhas(v.$c,v.k,v.v);
 if(v.$m){const rs=linhas(v.$m.length,v.k,v.v),o={};for(let i=0;i<rs.length;i++)o[v.$m[i]]=rs[i];return o}
 for(const k in v){const x=v[k];if(x!==null&&typeof x==='object')v[k]=abrir(x)}
 return v;
}
