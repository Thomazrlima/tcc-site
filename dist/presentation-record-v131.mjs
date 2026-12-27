import {coherentDisplayRecord} from './current-observations.mjs';
import {verifiedTechnicalCounts} from './technical-counts.mjs';
import {annualFotMobSummary} from './annual-display.mjs';
// Display projection only. All raw ranking, roster, source IDs and observed price remain unchanged.
export function presentationRecord(raw,candidate,artifact,policy){
 const base=coherentDisplayRecord(raw);if(!raw?.current||!candidate)return base;
 const p=verifiedTechnicalCounts(raw,candidate,artifact);if(!p)return base;
 if(p.mode==='fillExactFotMob')return {...base,...Object.fromEntries(Object.entries(p.fill).filter(([k])=>base[k]==null))};
 const alt=p.fotmobAlternate,withAlt={...base,fotmobAlternate:alt};
 if(Number.isFinite(base.goals)&&Number.isFinite(base.assists))return withAlt;
 const a=annualFotMobSummary(raw,candidate,artifact,policy);if(!a)return withAlt;
 return {...withAlt,games:a.games,minutes:a.minutes,goals:a.goals,assists:a.assists,starts:null,shots:null,shotsOnTarget:null,yellows:null,reds:null,cardSources:null,displayScope:a.sourceLabel,scope:a.sourceLabel,gamesAreObservedStarts:false,cbfPrimary:{games:raw.games,minutes:raw.minutes,goals:raw.goals,assists:raw.assists,starts:raw.starts},fotmobSummary:true};
}
