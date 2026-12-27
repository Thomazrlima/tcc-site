// Lossless wire-format packing; decoded observations retain exact dates, values and provenance.
export function decodePackedMarket(payload){
 if(payload?.version!=='market-history-packed-v135'||!Array.isArray(payload.strings)||!Array.isArray(payload.sets)||!payload.players||!Number.isInteger(payload.rows))throw Error('Índice financeiro compactado inválido');
 const {strings,sets}=payload;
 const string=i=>{if(!Number.isInteger(i)||i<0||i>=strings.length||typeof strings[i]!=='string')throw Error('Referência financeira inválida');return strings[i]};
 const sourceSet=i=>{if(!Number.isInteger(i)||!Array.isArray(sets[i]))throw Error('Fontes financeiras inválidas');return sets[i].map(string)};
 if(strings.some(s=>typeof s!=='string')||sets.some(set=>!Array.isArray(set)||set.some(i=>!Number.isInteger(i)||i<0||i>=strings.length)))throw Error('Dicionário financeiro inválido');
 const validString=i=>Number.isInteger(i)&&i>=0&&i<strings.length;
 const validSet=i=>Number.isInteger(i)&&i>=0&&i<sets.length;
 const decoded=Object.create(null);
 let rows=0;
 for(const [id,rs] of Object.entries(payload.players)){
  if(!Array.isArray(rs))throw Error('Histórico financeiro inválido');
  rows+=rs.length;
  if(rs.some(r=>!Array.isArray(r)||r.length!==5||!validString(r[0])||!Number.isFinite(r[1])||!validString(r[2])||(r[3]!==-1&&!validSet(r[3]))||(r[4]!==-1&&!validString(r[4]))))throw Error('Registros financeiros incompletos');
  // Materialize and cache only the individual accessed (score, profile, roster or filter).
  let value;
  Object.defineProperty(decoded,id,{enumerable:true,configurable:true,get(){if(value===undefined)value=rs.map(r=>{
   if(!Array.isArray(r)||r.length!==5||!Number.isFinite(r[1]))throw Error('Avaliação financeira inválida');
   const z={date:string(r[0]),value:r[1],source:string(r[2])};
   if(r[3]!==-1)z.sources=sourceSet(r[3]);if(r[4]!==-1)z.sourceUrl=string(r[4]);return z;
  });return value},set(v){value=v}});
 }
 if(rows!==payload.rows||rows!==31091||Object.keys(decoded).length!==7247)throw Error('Índice financeiro incompleto');
 return {players:decoded,aliases:payload.aliases,method:payload.method,cutoff:payload.cutoff};
}
