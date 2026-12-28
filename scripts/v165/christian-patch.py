from pathlib import Path
import json
P=Path(__file__).parent;H=P.parent;V=H/'ht165rodinei/new';W=H/'ht165rodinei/wire-src'
q=json.load(open(P/'candidate.json'));d={'goals':'goals_p90','xg':'xg_p90','assists':'assists_p90','xa':'xa_p90','chances':'chances_created_p90'}
fm={d[k]:{'v':v,'unit':'/90'}for k,v in q['values'].items()};fm.update({'xgot_p90':{'v':3*90/1257,'unit':'/90'},'big_chances_created_p90':{'v':2*90/1257,'unit':'/90'},'big_chances_missed_p90':{'v':1*90/1257,'unit':'/90'}})
q['profile']={'providerId':'1053842','clubId':'609','phase':'BRA1','phaseLabel':'2026','minutes':1257,'games':17,'link':'https://www.fotmob.com/players/1053842/','exactExposure':True,'metrics':fm}
json.dump(q,open(P/'derived.json','w'),ensure_ascii=False,indent=2)
code="""import {evidence as q} from './christian-equivalence-v165-data.mjs';
const same=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((x,i)=>String(x)===String(b[i]));
function identity(r){return r?.season===2026&&r.current&&r.league===q.league&&r.id===q.id&&r.name===q.nameExpected&&same(r.clubIds,[q.clubId])&&same(r.sourceIds,q.sourceIds)&&r.dateOfBirth===q.dob;}
function espn(r){const x=r.espnAlternate;return x&&x.espnId===q.espnId&&x.minutes===q.providerMinutes&&x.games===q.providerGames&&x.goals===q.providerGoals&&x.assists===q.providerAssists;}
function primary(r){return r.games===q.siteGames&&r.minutes===q.siteMinutes&&r.goals===q.siteGoals;}
export function applyChristian165(r){
 if(!identity(r)||r.role!==q.priorRole||!primary(r)||!espn(r))return r;
 return {...r,historicalRole165:r.role,historicalMacro165:r.macro,role:q.observedRole,macro:'atacante',roleEvidence:'observed',roleSource:'FotMob · 9 PE, 5 PD e 1 MD em 17 aparições; 2 sem posição. Família ponta em 15/17.',roleReference:q.profile.link,espnResidual160:true,espnResidualProof:q.espnProof,christianVerified165:true};
}
export function christianBridgeOnly(index,r,opt={}){
 if(opt.role||opt.mode&&opt.mode!=='general'||!r?.christianVerified165||!identity(r)||r.role!==q.observedRole||!espn(r)||index.candidates[q.league+'|'+q.id+'|'+q.clubId])return null;
 if(r.cbfPrimary){if(r.cbfPrimary.minutes!==q.siteMinutes||r.cbfPrimary.games!==q.siteGames||r.cbfPrimary.goals!==q.siteGoals||r.displayScope!=='ESPN · 2026'||r.minutes!==q.providerMinutes||r.games!==q.providerGames||r.goals!==q.providerGoals||r.assists!==q.providerAssists)return null;}else if(!primary(r))return null;
 const c=q.model.coefficients,fs=q.model.features.filter(k=>k!=='BRA2');if(fs.some(k=>!Number.isFinite(q.percentiles[k])))return null;
 const score=Math.max(0,Math.min(100,q.model.intercept+fs.reduce((n,k)=>n+c[k]*q.percentiles[k],0)));
 if(Math.abs(score-q.general)>1e-6)return null;
 const names={goals:'Gols',xg:'xG',assists:'Assistências',xa:'xA',chances:'Chances criadas'};
 return {score,minutes:q.providerMinutes,games:q.providerGames,role:'W',partialEquivOnly:true,sourcePhase:q.league,verifiedPhase:q.league,source:'FotMob · equivalência de score geral para pontas',bridgeValues:fs.map(k=>({label:names[k],value:q.values[k],percentile:q.percentiles[k],unit:'/90'})),comparison:null};
}
export function mergeChristian165(records,lg){
 if(lg!==q.league)return;const k=q.league+'|'+q.id,old=records[k]||[];
 if(old.some(x=>String(x.clubId)===q.clubId&&(x.phase||lg)===lg))return;
 records[k]=[...old,{...q.profile,partialCensus161:true,originalMetricCount161:0}];
}
"""
for d0 in [V,W]:
 (d0/'christian-equivalence-v165.mjs').write_text(code)
 (d0/'christian-equivalence-v165-data.mjs').write_text('export const evidence='+json.dumps(q,ensure_ascii=False,separators=(',',':'))+';\n')
for d0,stem in [(V,'app'),(W,'return-engine'),(V,'engine-fallback-src')]:
 f=d0/f'{stem}-v165.mjs';s=f.read_text();s="import {applyChristian165,christianBridgeOnly,mergeChristian165} from './christian-equivalence-v165.mjs';\n"+s
 s=s.replace('??rodineiBridgeOnly(index,row,options)}','??rodineiBridgeOnly(index,row,options)??christianBridgeOnly(index,row,options)}')
 s=s.replace('.map(applyRodinei165).map(verifiedPhoto)','.map(applyRodinei165).map(applyChristian165).map(verifiedPhoto)')
 s=s.replace('mergeRodinei165(fotmobProfiles,k);','mergeRodinei165(fotmobProfiles,k);mergeChristian165(fotmobProfiles,k);')
 s=s.replace("A checagem por outro modelo ESPN diverge em cerca de 10 pontos; use como triagem. O recorte ESPN e FotMob coincide (13 jogos, 1.036 min, 3 gols e 3 assistências); o registro CBF de 1.030 min e 2 gols permanece separado.</p>'+f.bridgeValues", "Use como triagem.</p>'+(r.iagoBridge162?'<p>Checagem ESPN diverge em cerca de 10 pontos. ESPN/FotMob: 13j/1.036min/3G/3A; CBF 1.030min/2G separado.</p>':r.christianVerified165?'<p>Posição observada: 9 PE, 5 PD, 1 MD, 2 desconhecidas. ESPN/FotMob: 17j/1.257min/5G/3A; CBF 1.249min/gols ausentes preservado.</p>':'')+f.bridgeValues")
 s=s.replace("A checagem ESPN difere cerca de 10 pontos. ESPN e FotMob confirmam 13 jogos, 1.036 min, 3G/3A. O registro CBF de 1.030 min/2G permanece separado.</p>':f.bridgeOnly","</p>'+(row.iagoBridge162?'<p>Checagem ESPN difere cerca de 10 pontos. ESPN/FotMob 13j/1.036min/3G/3A; CBF 1.030min/2G separado.</p>':row.christianVerified165?'<p>Posição atual observada: 9 PE, 5 PD, 1 MD, 2 desconhecidas. ESPN/FotMob 17j/1.257min/5G/3A; CBF 1.249min/gols ausentes preservado.</p>':''):f.bridgeOnly")
 assert s.count('christianBridgeOnly(index,row,options)')==1 and s.count('.map(applyChristian165)')==1 and s.count('mergeChristian165(fotmobProfiles,k)')==2 and '9 PE, 5 PD, 1 MD' in s
 f.write_text(s)
