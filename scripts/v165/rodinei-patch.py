from pathlib import Path
import json,math
P=Path(__file__).parent;H=P.parent;V=H/'ht165rodinei/new';W=H/'ht165rodinei/wire-src'
q=json.load(open(P/'candidate.json'));raw=json.load(open(P/'stats.json'));s={z['name']:z.get('value')for c in raw['splits']['categories']for z in c['stats']}
mp={'games':'appearances','minutes':'minutes','goals':'totalGoals','assists':'goalAssists','starts':'starts','shots':'totalShots','shotsOnTarget':'shotsOnTarget','yellows':'yellowCards','reds':'redCards','passes':'totalPasses','accuratePasses':'accuratePasses','duels':'duels','duelsWon':'duelsWon','recoveries':'recoveries','progressiveCarries':'progressiveCarries','touches':'touches','touchesInOppBox':'touchesInOppBox','tackles':'totalTackles','interceptions':'interceptions','blocks':'blockedShots','clearances':'effectiveClearance','shotAssists':'shotAssists','crosses':'totalCrosses','accurateCrosses':'accurateCrosses','longBalls':'totalLongBalls','accurateLongBalls':'accurateLongBalls','foulsCommitted':'foulsCommitted','foulsSuffered':'foulsSuffered','bigChancesCreated':'bigChanceCreated','bigChancesMissed':'bigChanceMissed'}
a={k:s[x]for k,x in mp.items()if isinstance(s.get(x),(int,float))and math.isfinite(s[x])and s[x]>=0}
for num,den in [('accuratePasses','passes'),('duelsWon','duels'),('accurateCrosses','crosses'),('accurateLongBalls','longBalls'),('shotsOnTarget','shots')]:
 if num in a and (den not in a or a[num]>a[den]):a.pop(num,None)
a.update(dict(season=2026,valid=True,espnId='182187',league='BRA1',clubId='221',source=q['source'],microSource=q['source'],scope='ESPN · 2026 · observação integral da liga',identityEvidence='CBF exact DOB/legal name and current club; ESPN historic and current roster durable ID/date; FotMob exact DOB and complete 13 games/1049min/0G/1A. CBF 13 games/1088min/0G preserved separately; reason for minutes difference not inferred.'))
q['stats']=a
# League leaderboard counts from previously stored exact provider recorte.
import csv
z=next(z for z in csv.DictReader(open('/tmp/opta-v101/fotmob_agent/current-fotmob-census.csv'))if z['leaguePhase']=='BRA1'and z['playerId']=='400256')
fm={}
for k,m in [('goals','goals_p90'),('goal_assist','assists_p90'),('expected_goals','xg_p90'),('expected_assists','xa_p90'),('expected_goalsontarget','xgot_p90'),('total_att_assist','chances_created_p90'),('big_chance_created','big_chances_created_p90'),('big_chance_missed','big_chances_missed_p90'),('error_lead_to_shot','errors_lead_to_shot_p90'),('penalty_won','penalties_won_p90'),('penalty_conceded','penalties_conceded_p90')]:
 if z.get(k):
  v=float(z[k]);assert v>=0 and math.isfinite(v);fm[m]={'v':v*90/1049,'unit':'/90'}
fm['goals_p90']={'v':0,'unit':'/90'};fm['assists_p90']={'v':90/1049,'unit':'/90'}
q['profile']={'providerId':'400256','clubId':'221','phase':'BRA1','phaseLabel':'2026','minutes':1049,'games':13,'link':'https://www.fotmob.com/players/400256/','exactExposure':True,'metrics':fm}
json.dump(q,open(P/'derived.json','w'),ensure_ascii=False,indent=2)
code="""import {evidence as q} from './rodinei-equivalence-v165-data.mjs';
const same=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((x,i)=>String(x)===String(b[i]));
function primary(r){return r?.season===2026&&r.current&&r.league===q.league&&r.id===q.id&&r.name===q.nameExpected&&r.role===q.registeredRole&&same(r.clubIds,[q.clubId])&&same(r.sourceIds,q.sourceIds)&&(!r.dateOfBirth||r.dateOfBirth===q.dob)&&r.games===q.siteGames&&r.minutes===q.siteMinutes&&r.goals===q.siteGoals;}
export function applyRodinei165(r){
 if(!primary(r)||r.espnAlternate||(r.assists!=null&&r.assists!==q.providerAssists)||['shots','shotsOnTarget','yellows','reds'].some(k=>r[k]!=null&&r[k]!==q.stats[k]))return r;
 return {...r,dateOfBirth:q.dob,roleEvidence:'observed',roleSource:'FotMob · 13/13 aparições como lateral-direito',roleReference:q.profile.link,espnAlternate:q.stats,espnResidual160:true,espnResidualProof:q.espnProof,rodineiVerified165:true};
}
export function rodineiIndex165(rows){const r=rows.find(r=>primary(r)&&r.rodineiVerified165&&r.espnAlternate===q.stats);return r?{'221|2026|BRA1|185966':q.stats}:{};}
export function rodineiBridgeOnly(index,r,opt={}){
 if(opt.role||opt.mode&&opt.mode!=='general'||!r?.rodineiVerified165||r.season!==2026||!r.current||r.id!==q.id||r.league!==q.league||r.role!==q.registeredRole||r.name!==q.nameExpected||!same(r.clubIds,[q.clubId])||!same(r.sourceIds,q.sourceIds)||r.dateOfBirth!==q.dob||index.candidates[q.league+'|'+q.id+'|'+q.clubId])return null;
 if(r.cbfPrimary){if(r.cbfPrimary.minutes!==q.siteMinutes||r.cbfPrimary.games!==q.siteGames||r.cbfPrimary.goals!==q.siteGoals||r.displayScope!=='ESPN · 2026'||r.minutes!==q.providerMinutes||r.games!==q.providerGames||r.goals!==q.providerGoals||r.assists!==q.providerAssists)return null;}else if(!primary(r))return null;
 const s=r.espnAlternate;if(!s||s.espnId!==q.espnId||s.minutes!==q.providerMinutes||s.goals!==q.providerGoals||s.assists!==q.providerAssists)return null;
 const c=q.coefficients,fs=Object.keys(c);if(fs.some(k=>!Number.isFinite(q.values[k])))return null;
 const score=Math.max(0,Math.min(100,q.intercept+fs.reduce((n,k)=>n+c[k]*q.values[k],0)));
 if(Math.abs(score-q.general)>1e-6)return null;
 const names={totalTackles:'Desarmes',interceptions:'Interceptações',shotAssists:'Passes para finalização',accurateCrosses:'Cruzamentos certos',crossSuccess:'Acerto de cruzamentos',accuratePasses:'Passes certos',passSuccess:'Acerto de passes',accurateLongBalls:'Bolas longas certas'};
 return {score,minutes:q.providerMinutes,games:q.providerGames,role:'FB',bridgeOnly:true,sourcePhase:q.league,verifiedPhase:q.league,source:'ESPN · modelo de equivalência de score por função',bridgeValues:fs.map(k=>({label:names[k],value:q.values[k]*(k.endsWith('Success')?100:1),unit:k.endsWith('Success')?'%':'/90'})),comparison:null};
}
export function mergeRodinei165(records,lg){
 if(lg!==q.league)return;const k=q.league+'|'+q.id,old=records[k]||[];
 if(old.some(x=>String(x.clubId)===q.clubId&&(x.phase||lg)===lg))return;
 records[k]=[...old,{...q.profile,partialCensus161:true,originalMetricCount161:0}];
}
"""
for d in [V,W]:
 (d/'rodinei-equivalence-v165.mjs').write_text(code)
 (d/'rodinei-equivalence-v165-data.mjs').write_text('export const evidence='+json.dumps(q,ensure_ascii=False,separators=(',',':'))+';\n')
for d,stem in [(V,'app'),(W,'return-engine'),(V,'engine-fallback-src')]:
 s=(d/f'{stem}-v164.mjs').read_text();s="import {applyRodinei165,rodineiBridgeOnly,mergeRodinei165,rodineiIndex165} from './rodinei-equivalence-v165.mjs';\n"+s
 s=s.replace('??iagoBridgeOnly(index,row,options)}','??iagoBridgeOnly(index,row,options)??rodineiBridgeOnly(index,row,options)}')
 s=s.replace('.map(applyBritez164).map(verifiedPhoto)','.map(applyBritez164).map(applyRodinei165).map(verifiedPhoto)')
 s=s.replace('...britezIndex164(currentPlayers)};','...britezIndex164(currentPlayers),...rodineiIndex165(currentPlayers)};')
 s=s.replace('mergeIago162(fotmobProfiles,k);','mergeIago162(fotmobProfiles,k);mergeRodinei165(fotmobProfiles,k);')
 s=s.replace("+(r.britezVerified164?'<p>Recorte técnico","+(r.rodineiVerified165?'<p>ESPN e FotMob coincidem em 13 jogos, 1.049 min, 0 G/1 A. CBF registra 13 jogos e 1.088 min/0 G; observações preservadas separadamente sem presumir a causa da diferença.</p>':'')+(r.britezVerified164?'<p>Recorte técnico")
 # The score card keeps the standard verified bridge explanation; add recorte as separate help only.
 s=s.replace("A estimação por clube não passou no teste incremental; não é apresentada.</p>':'<p>Score geral","A estimação por clube não passou no teste incremental; não é apresentada.</p>'+(row.rodineiVerified165?'<p>ESPN e FotMob: 13 jogos, 1.049 min, 0G/1A. CBF: 13 jogos, 1.088 min, 0G, preservado separadamente.</p>':''):'<p>Score geral")
 assert s.count('rodineiBridgeOnly(index,row,options)')==1 and s.count('.map(applyRodinei165)')==1 and s.count('mergeRodinei165(fotmobProfiles,k)')==2
 (d/f'{stem}-v165.mjs').write_text(s)
for f in ['index.html','build.html']:
 s=(V/f).read_text().replace('v164.mjs','v165.mjs');(V/f).unlink();(V/f).write_text(s)
