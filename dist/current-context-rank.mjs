// Existing 2026 exploratory ordering, extracted for reproducible audit.
// Fixed identical external candidate universe is supplied by caller.
import {adjustedOrder} from './league-calibration.mjs';
import {distinctClubCandidates} from './club-fit.mjs';
export function rankCurrentContext(ranked,calibration,weights,team,role,order='calibrated'){
 const base=adjustedOrder(ranked,calibration,weights);
 const scarce=team?.metrics?.bigChances?.percentile??team?.metrics?.shots?.percentile;
 const contextual=['clubfit','pareto'].includes(order)&&Number.isFinite(scarce)&&['Centre-Forward','Second Striker','Left Winger','Right Winger'].includes(role);
 for(const r of base){r.currentContext=contextual?(scarce<50?'conversion':'production'):null;r.contextValue=contextual?(scarce<50&&Number.isFinite(r.shots)&&r.shots>=10?r.goals/r.shots:scarce>=50&&r.assists!=null&&r.minutes>0?90*(r.goals+r.assists)/r.minutes:null):null}
 if(order==='price')base.sort((a,b)=>a.marketReference.value-b.marketReference.value||b.minutes-a.minutes);
 else if(contextual)base.sort((a,b)=>Number(Number.isFinite(b.contextValue))-Number(Number.isFinite(a.contextValue))||(b.contextValue??-1)-(a.contextValue??-1)||(b.calibrated?.score??-1)-(a.calibrated?.score??-1)||b.minutes-a.minutes);
 return distinctClubCandidates(base);
}
