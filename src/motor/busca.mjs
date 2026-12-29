// Leitura de arquivos sob demanda, compartilhada pelo shell e pelo motor.
// Usa a cópia gzip gerada no build quando existe; qualquer falha volta ao arquivo original.
const COMPACTOS=/^\.\/(?:historical-rosters\/[^/]+|athlete-details-v133\/\d+|fotmob-profile-[a-z0-9]+-v115|player-history-2026|auf-identity-reconciliation-v117|historical-display-names-v117|player-style)\.json$/;
const nativo=(...a)=>globalThis.fetch(...a);
const pedidos=window.motorBusca??=new Map(); // caminho -> Promise<string>
async function texto(caminho,opcoes){
 try{
  const r=await nativo('./sob-demanda-v178/'+caminho.slice(2)+'.gz',opcoes);
  if(r.ok)return await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).text();
 }catch(e){if(e?.name==='AbortError')throw e}
 const r=await nativo(caminho,opcoes);
 if(!r.ok)throw Object.assign(Error(caminho+' HTTP '+r.status),{status:r.status});
 return r.text();
}
export function adiantar(caminho,opcoes={}){
 if(!pedidos.has(caminho)){const p=texto(caminho,opcoes);p.catch(()=>pedidos.delete(caminho));pedidos.set(caminho,p)}
 return pedidos.get(caminho);
}
export async function buscar(caminho,opcoes){
 if(typeof caminho!=='string'||!COMPACTOS.test(caminho)||opcoes?.cache==='reload'||typeof DecompressionStream!=='function')return nativo(caminho,opcoes);
 try{const t=await adiantar(caminho,opcoes);pedidos.delete(caminho);return new Response(t,{headers:{'content-type':'application/json'}})}
 catch(e){if(e?.status)return new Response(null,{status:e.status});throw e}
}
const conexao=()=>navigator.connection||{};
export const economia=()=>!!conexao().saveData||/^(slow-2g|2g)$/.test(conexao().effectiveType||'');
export const parte=id=>{let n=0;for(const ch of String(id))n=(n*31+ch.charCodeAt(0))>>>0;return n%64};
const TECNICAS=new Set(['BRA1','BRA2','ARG','MEX1','COL1','CLPD','PER1','ECU1','BOL1']);
// Tudo que a ficha vai pedir, em paralelo. O elenco depende do índice, então vai na segunda volta.
export function adiantarFicha(id,liga){
 const quieto=p=>p.catch(()=>{});
 quieto(adiantar('./athlete-details-v133/'+String(parte(id)).padStart(2,'0')+'.json'));
 if(TECNICAS.has(liga))quieto(adiantar('./fotmob-profile-'+liga.toLowerCase()+'-v115.json'));
 quieto(adiantar('./auf-identity-reconciliation-v117.json'));quieto(adiantar('./historical-display-names-v117.json'));
 quieto(adiantar('./player-history-2026.json').then(t=>Promise.all([...new Set((JSON.parse(t)[String(id)]||[]).map(k=>k.split('|')[0]))].map(c=>adiantar('./historical-rosters/'+encodeURIComponent(c)+'.json')))));
}
