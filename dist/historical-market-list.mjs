import {asOfMarket,rowValuation} from './asof-market.mjs';
export function historicalMarketRows(bios,markets,year,query,histories={}){
 const rows=[];
 const roleToMacro=query.roleMacro||null,search=String(query.search||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
 for(const [id,p] of Object.entries(bios||{})){
  if(search&&!String(p.name||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().includes(search))continue;
  for(const h of p.history||[]){
   if(h.season!==Number(year)||!query.leagues.includes(h.league)||!Number.isFinite(h.age)||h.age<query.minAge||h.age>query.maxAge||!Number.isFinite(h.minutes)||h.minutes<query.minutes||roleToMacro&&h.macro!==roleToMacro||query.excludeClub&&(h.clubs||[]).includes(query.excludeClub))continue;
   const evidence=[...(markets?.[id]?.market||[]),...(histories[id]||[])];
   const v=asOfMarket(year,[rowValuation(h),...evidence]);
   if(!v||v.value>query.budget)continue;
   rows.push({...h,id,name:p.name,photo:p.photo,clubIds:h.clubs||[],marketReference:v,source:'historical-descriptive',role:null});
  }
 }
 return rows.sort((a,b)=>b.minutes-a.minutes||a.name.localeCompare(b.name));
}
