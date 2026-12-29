// Mesmo percentil de sempre: 100*(menores + 0,5*iguais)/n.
// O grupo é ordenado uma vez e consultado por busca binária: O(n log n) no lugar de O(n²).
const primeiro=(a,x,inclusive)=>{let i=0,j=a.length;while(i<j){const m=(i+j)>>1;if(inclusive?a[m]<=x:a[m]<x)i=m+1;else j=m}return i};
export function percentilDe(valores){
 const a=Float64Array.from(valores).sort();
 return x=>{const menores=primeiro(a,x,false),iguais=primeiro(a,x,true)-menores;return 100*(menores+.5*iguais)/a.length};
}
