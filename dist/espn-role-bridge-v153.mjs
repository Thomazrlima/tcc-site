import {bridge} from './espn-role-bridge-v153-data.mjs';
const by=new Map(bridge.candidates.map(x=>[x.league+'|'+x.id,x]));
const names={totalTackles:'Desarmes',interceptions:'Interceptações',shotAssists:'Passes para finalização',accurateCrosses:'Cruzamentos certos',crossSuccess:'Acerto de cruzamentos',accuratePasses:'Passes certos',passSuccess:'Acerto de passes',accurateLongBalls:'Bolas longas certas'};
export function espnBridgeOnly(index,row,options={}){
 if(options.role||options.mode&&options.mode!=='general'||row.season!==2026||!row.current||!Array.isArray(row.clubIds)||row.clubIds.length!==1)return null;
 const q=by.get(row.league+'|'+row.id);const raw=row.cbfPrimary??row,displayOk=!row.cbfPrimary||(row.displayScope==='ESPN · 2026'&&row.minutes===q?.minutes&&row.games===q?.providerGames&&row.goals===q?.providerGoals);if(!q||!displayOk||q.minutes<900||q.registeredRole!==row.role||q.siteMinutes!==raw.minutes||q.siteGames!==raw.games||q.siteGoals!==raw.goals||q.clubIds[0]!==row.clubIds[0]||!q.sourceIds.every(x=>row.sourceIds?.includes(x))||index.candidates[row.league+'|'+row.id+'|'+row.clubIds[0]])return null;
 const coeff=bridge.coefficients;const fields=Object.keys(coeff);if(fields.some(k=>!Number.isFinite(q.values[k])))return null;
 const estimate=Math.max(0,Math.min(100,bridge.intercept+fields.reduce((s,k)=>s+q.values[k]*coeff[k],0)));if(Math.abs(estimate-q.general)>1e-6)return null;
 return {score:estimate,minutes:q.minutes,games:q.siteGames,role:'FB',bridgeOnly:true,sourcePhase:q.league,verifiedPhase:q.league,source:'ESPN · modelo de equivalência de score por função',bridgeValues:fields.map(k=>({label:names[k]||k,value:q.values[k]*(k.endsWith('Success')?100:1),unit:k.endsWith('Success')?'%':'/90'})),comparison:null};
}
