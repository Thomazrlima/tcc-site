// Entrega ao motor os documentos já baixados pelo shell (window.motor.documentos).
// Sem pacote (fallback), cada documento vem do arquivo individual original.
import {abrir} from './pacote.mjs';
const INDIVIDUAIS=INDIVIDUAIS_DO_BUILD; // preenchido só no motor de fallback
const adiantados=new Map();
const individual=async file=>{const r=await fetch('./'+file);if(!r.ok)throw Error(file+' HTTP '+r.status);return r.json()};
export function startPack(){for(const f of INDIVIDUAIS){const p=individual(f);p.catch(()=>{});adiantados.set(f,p)}}
export async function fetchStartup(file){
 const docs=MOTOR_COM_PACOTES?window.motor?.documentos:null;
 if(docs?.has(file)){const v=docs.get(file);docs.delete(file);return abrir(v)}
 const p=adiantados.get(file);if(p){adiantados.delete(file);return p}
 return individual(file);
}
// Devolve a vez ao navegador entre etapas longas: toques e pintura não esperam o motor terminar.
export const respiro=()=>globalThis.scheduler?.yield?scheduler.yield():new Promise(ok=>{const c=new MessageChannel();c.port1.onmessage=()=>{c.port1.close();ok()};c.port2.postMessage(0)});
