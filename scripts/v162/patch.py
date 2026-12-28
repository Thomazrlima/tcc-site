from pathlib import Path
import json,math
P=Path(__file__).parent;H=P.parent;V=H/'ht162iago/new';W=H/'ht162iago/wire-src'
q=json.load(open(P/'candidate.json'));raw=json.load(open(P/'stats.json'));s={z['name']:z.get('value')for c in raw['splits']['categories']for z in c['stats']}
mapping={'games':'appearances','minutes':'minutes','goals':'totalGoals','assists':'goalAssists','starts':'starts','shots':'totalShots','shotsOnTarget':'shotsOnTarget','yellows':'yellowCards','reds':'redCards','passes':'totalPasses','accuratePasses':'accuratePasses','duels':'duels','duelsWon':'duelsWon','recoveries':'recoveries','progressiveCarries':'progressiveCarries','touches':'touches','touchesInOppBox':'touchesInOppBox','tackles':'totalTackles','interceptions':'interceptions','blocks':'blockedShots','clearances':'totalClearance','shotAssists':'shotAssists','crosses':'totalCrosses','accurateCrosses':'accurateCrosses','longBalls':'totalLongBalls','accurateLongBalls':'accurateLongBalls','foulsCommitted':'foulsCommitted','foulsSuffered':'foulsSuffered','bigChancesCreated':'bigChanceCreated','bigChancesMissed':'bigChanceMissed'}
stats={k:s[p]for k,p in mapping.items()if isinstance(s.get(p),(int,float))and math.isfinite(s[p])and s[p]>=0}
for num,den in [('accuratePasses','passes'),('duelsWon','duels'),('accurateCrosses','crosses'),('accurateLongBalls','longBalls'),('shotsOnTarget','shots')]:
 if num in stats and (den not in stats or stats[num]>stats[den]):stats.pop(num,None)
stats.update(dict(season=2026,valid=True,espnId=q['espnId'],league=q['league'],clubId=q['clubId'],source=q['source'],microSource=q['source'],scope='ESPN · 2026 · observação integral da liga',identityEvidence='DOB/identidade CBF-TM, ESPN atleta histórico e atual + clube e recorte; FotMob DOB, mesmo clube, 13 aparições/1036 min/3G/3A. CBF 1030 min/2G preservada separadamente.'))
q['stats']=stats
# Approved observed metrics for technical card, not score-derived metrics.
d={'goals':'goals_p90','xg':'xg_p90','assists':'assists_p90','xa':'xa_p90','chances':'chances_created_p90'}
fm={d[k]:{'v':v,'unit':'/90'}for k,v in q['values'].items()};fm.update({'xgot_p90':{'v':3.1*90/1036,'unit':'/90'},'big_chances_created_p90':{'v':2*90/1036,'unit':'/90'},'big_chances_missed_p90':{'v':1*90/1036,'unit':'/90'},'penalties_won_p90':{'v':1*90/1036,'unit':'/90'}})
q['profile']={'providerId':q['fotmobId'],'clubId':q['clubId'],'phase':'BRA2','phaseLabel':'2026','minutes':1036,'games':13,'link':'https://www.fotmob.com/players/1340807/','exactExposure':True,'metrics':fm}
json.dump(q,open(P/'derived.json','w'),ensure_ascii=False,indent=2)
code="""import {evidence as q} from './iago-equivalence-v162-data.mjs';
const same=(a,b)=>Array.isArray(a)&&a.length===b.length&&a.every((x,i)=>String(x)===String(b[i]));
function primary(r){return r?.season===2026&&r.current&&r.league===q.league&&r.id===q.id&&r.name===q.nameExpected&&r.role===q.registeredRole&&same(r.clubIds,[q.clubId])&&same(r.sourceIds,q.sourceIds)&&(!r.dateOfBirth||r.dateOfBirth===q.dob)&&r.games===q.siteGames&&r.minutes===q.siteMinutes&&r.goals===q.siteGoals;}
export function applyIago162(r){
 if(!primary(r)||r.espnAlternate||r.assists!=null)return r;
 return {...r,dateOfBirth:q.dob,identityAliases:[...new Set([...(r.identityAliases||[]),q.name])],roleEvidence:'observed',roleSource:'FotMob · 13/13 aparições como ponta-esquerda',roleReference:q.profile.link,espnAlternate:q.stats,espnResidual160:true,espnResidualProof:q.espnProof,iagoBridge162:true};
}
export function iagoBridgeOnly(index,r,opt={}){
 if(opt.role||opt.mode&&opt.mode!=='general'||!r?.iagoBridge162||r.season!==2026||!r.current||r.id!==q.id||r.league!==q.league||r.role!==q.registeredRole||r.name!==q.nameExpected||!same(r.clubIds,[q.clubId])||!same(r.sourceIds,q.sourceIds)||r.dateOfBirth!==q.dob||index.candidates[q.league+'|'+q.id+'|'+q.clubId])return null;
 if(r.cbfPrimary){if(r.cbfPrimary.minutes!==q.siteMinutes||r.cbfPrimary.games!==q.siteGames||r.cbfPrimary.goals!==q.siteGoals||r.displayScope!=='ESPN · 2026'||r.minutes!==q.providerMinutes||r.games!==q.providerGames||r.goals!==q.providerGoals||r.assists!==q.providerAssists)return null;}else if(!primary(r))return null;
 const s=r.espnAlternate;if(!s||s.espnId!==q.espnId||s.minutes!==q.providerMinutes||s.goals!==q.providerGoals||s.assists!==q.providerAssists)return null;
 const c=q.model.coefficients,fs=q.model.features.filter(k=>k!=='BRA2');
 if(fs.some(k=>!Number.isFinite(q.percentiles[k])))return null;
 const score=Math.max(0,Math.min(100,q.model.intercept+c.BRA2+fs.reduce((n,k)=>n+c[k]*q.percentiles[k],0)));
 if(Math.abs(score-q.general)>1e-6)return null;
 const names={goals:'Gols',xg:'xG',assists:'Assistências',xa:'xA',chances:'Chances criadas'};
 return {score,minutes:q.providerMinutes,games:q.providerGames,role:'W',partialEquivOnly:true,sourcePhase:q.league,verifiedPhase:q.league,source:'FotMob · equivalência de score geral para pontas',bridgeValues:fs.map(k=>({label:names[k],value:q.values[k],percentile:q.percentiles[k],unit:'/90'})),comparison:null};
}
export function mergeIago162(records,lg){
 if(lg!==q.league)return;const k=q.league+'|'+q.id,old=records[k]||[];
 if(old.some(x=>String(x.clubId)===q.clubId&&(x.phase||lg)===lg))return;
 records[k]=[...old,{...q.profile,partialCensus161:true,originalMetricCount161:0}];
}
"""
for d0 in [V,W]:
 (d0/'iago-equivalence-v162.mjs').write_text(code)
 (d0/'iago-equivalence-v162-data.mjs').write_text('export const evidence='+json.dumps(q,ensure_ascii=False,separators=(',',':'))+';\n')
 z=(d0/'profile-technical-v161.mjs').read_text()
 z=z.replace("if(richer){for(const x of sources.filter(q=>q.label==='FotMob'&&q.partialCensus161))","if(richer){for(const x of sources.filter(q=>q.label==='FotMob'&&(q.partialCensus161||summary.residualVerified)))")
 z=z.replace("if(!advanced.length)advanced.push(summary);","if(!advanced.length)advanced.push(summary);if(!richer&&espn?.residualVerified&&!advanced.some(x=>x.id==='espn')){const used=new Set(advanced.flatMap(x=>Object.keys(x.metrics||{})));const extras=Object.fromEntries(Object.entries(espn.metrics||{}).filter(([k,m])=>!used.has(k)&&Number.isFinite(m?.v)));if(Object.keys(extras).length)advanced.push({...espn,id:'espn',label:'ESPN',period:'2026',metrics:extras,supplemental161:true});}")
 z=z.replace("(x.supplemental161?' · FotMob':'')","(x.supplemental161?' · '+esc(x.label):'')")
 (d0/'profile-technical-v162.mjs').write_text(z)
for d0,stem in [(V,'app'),(W,'return-engine'),(V,'engine-fallback-src')]:
 s=(d0/f'{stem}-v161.mjs').read_text();s="import {applyIago162,iagoBridgeOnly,mergeIago162} from './iago-equivalence-v162.mjs';\n"+s
 s=s.replace('??espnBridgeOnly(index,row,options)}','??espnBridgeOnly(index,row,options)??iagoBridgeOnly(index,row,options)}')
 s=s.replace('.map(applyESPN160).map(verifiedPhoto)','.map(applyESPN160).map(applyIago162).map(verifiedPhoto)')
 s=s.replace("from './profile-technical-v161.mjs'","from './profile-technical-v162.mjs'")
 s=s.replace("const fresh=q?.identityEvidence?.startsWith('CBF DOB + ESPN historical roster durable ID')===true;","const residualVerified=r.espnResidual160===true&&q===r.espnAlternate&&q?.valid&&q.season===2026;const fresh=q?.identityEvidence?.startsWith('CBF DOB + ESPN historical roster durable ID')===true||residualVerified;")
 s=s.replace('verifiedAdvanced:fresh,link:','verifiedAdvanced:fresh,residualVerified,link:')
 s=s.replace('mergePartial161(fotmobProfiles,k);','mergePartial161(fotmobProfiles,k);mergeIago162(fotmobProfiles,k);')
 s=s.replace("r.fotmobMode==='club'?'Encaixe por função no clube selecionado.':'Score geral: média dos encaixes, equilibrada por liga e clube.'","r.fotmobMode==='club'?'Encaixe por função no clube selecionado.':f.partialEquivOnly?'Score geral estimado por equivalência; não se trata de encaixe por clube.':'Score geral: média dos encaixes, equilibrada por liga e clube.'")
 s=s.replace("+(f.bridgeOnly?'<p><b>Equivalência ESPN · lateral</b>","+(f.partialEquivOnly?'<p><b>Equivalência ofensiva · ponta</b> · modelo treinado em 101 recortes de 2025 e testado em 77 atletas distintos na temporada 2026 (≥900 min). MAE 6,98 pontos, correlação 0,803. O cálculo usa cinco métricas observadas; não inventa desarmes, dribles ou outras métricas, nem calcula encaixe de clube. A checagem por outro modelo ESPN diverge em cerca de 10 pontos; use como triagem. O recorte ESPN e FotMob coincide (13 jogos, 1.036 min, 3 gols e 3 assistências); o registro CBF de 1.030 min e 2 gols permanece separado.</p>'+f.bridgeValues.map(x=>'<div class=\"current-score-row\"><b>'+esc(x.label)+'</b><b>'+fmt(x.value)+' /90 · P'+fmt(x.percentile)+'</b></div>').join(''):'')+(f.bridgeOnly?'<p><b>Equivalência ESPN · lateral</b>")
 s=s.replace("f.bridgeOnly?'<p>Equivalência ESPN para lateral", "f.partialEquivOnly?'<p>Equivalência de score geral para ponta: cinco métricas reais; 101 recortes no treino 2025, 77 atletas disjuntos no teste 2026. MAE 6,98, rho 0,803. Não é encaixe por clube. A checagem ESPN difere cerca de 10 pontos. ESPN e FotMob confirmam 13 jogos, 1.036 min, 3G/3A. O registro CBF de 1.030 min/2G permanece separado.</p>':f.bridgeOnly?'<p>Equivalência ESPN para lateral")
 s=s.replace("f.bridgeOnly?'ESPN · lateral':'Geral da competição'","f.partialEquivOnly?'Equivalência · ponta':f.bridgeOnly?'ESPN · lateral':'Geral da competição'")
 assert s.count('iagoBridgeOnly(index,row,options)')==1 and s.count('.map(applyIago162)')==1 and s.count('mergeIago162(fotmobProfiles,k)')==2 and 'Equivalência ofensiva · ponta' in s
 (d0/f'{stem}-v162.mjs').write_text(s)
for f in ['index.html','build.html']:
 s=(V/f).read_text().replace('v161.mjs','v162.mjs');(V/f).unlink();(V/f).write_text(s)
