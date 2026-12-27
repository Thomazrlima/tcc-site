export const productionRows=rows=>rows.slice().sort((a,b)=>a.season-b.season||String(a.league).localeCompare(String(b.league))).filter(h=>h.minutes>0&&(Number.isFinite(h.goals)||Number.isFinite(h.assists)));
export const completeTotal=h=>Number.isFinite(h.goals)&&Number.isFinite(h.assists)?h.goals+h.assists:null;
export const observedTotal=h=>(Number.isFinite(h.goals)?h.goals:0)+(Number.isFinite(h.assists)?h.assists:0);
export function career2026(history,rows){
 const current=rows.filter(r=>r.season===2026&&r.games>0&&r.minutes>0).map(r=>({season:2026,league:r.league,clubs:r.clubIds,club:r.club,macro:r.macro,role:r.role,profilePosition:r.role?{role:r.role}:null,positionObserved:r.roleEvidence==='observed'?r.role:null,games:r.games,minutes:r.minutes,starts:r.starts,goals:r.goals,assists:r.assists,yellows:r.yellows??null,reds:r.reds??null,cardSources:r.cardSources,espnAlternate:r.espnAlternate,cbfPrimary:r.cbfPrimary??null,fotmobAlternate:r.fotmobAlternate??null,displayScope:r.displayScope??null,keeper2026:r.keeper2026,value:r.marketReference?.value??null,valuationDate:r.marketReference?.date??null,scope:r.displayScope==='ESPN · 2026'?'ESPN · recorte coerente da temporada':r.displayScope||r.scope,valid:true,observed2026:true,source:r.source,fotmobPhase:r.fotmobPhase??null,fotmobProviderSeason:r.fotmobProviderSeason??null}));
 const retained=current.filter(r=>!r.fotmobPhase||!history.some(h=>h.season===2026&&h.league===r.league&&h.minutes>0&&h.games>0&&!h.fotmobPhase));
 return [...history.filter(h=>!(h.season===2026&&retained.some(r=>r.league===h.league))),...retained].sort((a,b)=>b.season-a.season||String(a.league).localeCompare(String(b.league)));
}
export function rateSegments(rows,metric){
 const out=[];let segment=[];rows.forEach((r,i)=>{if(Number.isFinite(r[metric])&&r.minutes>0)segment.push({i,value:90*r[metric]/r.minutes});else if(segment.length){out.push(segment);segment=[]}});if(segment.length)out.push(segment);return out;
}
