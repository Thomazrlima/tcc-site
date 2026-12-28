from pathlib import Path
import json
P=Path(__file__).resolve().parent;H=P.parent;V=H/'ht166dm/new';W=H/'ht166dm/wire-src'
q=json.load(open(P/'candidates.json'))
# Only publish model parameters, aggregate validation, and verified derived displayed fields.
out={'model':{'features':q['model']['features'],'coef':q['model']['coef'],'intercept':q['model']['intercept']},'records':q['records']}
code="""import {data166 as data} from './dm-equivalence-v166-data.mjs';
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>String(x)===String(b[i]));
const lookup=r=>data.records[r?.league+'|'+r?.id];
function identity(r,q){return r?.season===2026&&r.current&&r.league===q.league&&r.id===q.id&&r.name===q.name&&r.role===q.role&&same(r.clubIds,[q.clubId])&&same(r.sourceIds,q.sourceIds)&&(!r.dateOfBirth||r.dateOfBirth===q.dob);}
function primary(r,q){return r.games===q.siteGames&&r.minutes===q.siteMinutes&&r.goals===q.siteGoals;}
function alternate(s,q){return s&&s.espnId===q.espnId&&s.games===q.providerGames&&s.minutes===q.providerMinutes&&s.goals===q.providerGoals&&s.assists===q.providerAssists;}
export function applyDM166(r){
 const q=lookup(r);if(!q||!identity(r,q)||!primary(r,q)||r.espnAlternate&&!alternate(r.espnAlternate,q)||r.assists!==q.providerAssists||['shots','shotsOnTarget','yellows','reds'].some(k=>r[k]!=null&&r[k]!==q.stats[k]))return r;
 const old=r.espnAlternate||{};if(Object.keys(q.stats).some(k=>typeof q.stats[k]==='number'&&typeof old[k]==='number'&&q.stats[k]!==old[k]))return r;
 return {...r,dateOfBirth:q.dob,roleEvidence:'observed',roleSource:'FotMob · '+q.dmAppearances+'/'+q.providerGames+' aparições como volante',roleReference:'https://www.fotmob.com/players/'+q.fmId+'/',espnAlternate:{...old,...q.stats},espnResidual160:true,espnResidualProof:q.espnProof,dmVerified166:true};
}
export function dmIndex166(rows){
 const all={};for(const r of rows){const q=lookup(r);if(q&&r.dmVerified166&&identity(r,q)&&primary(r,q)&&alternate(r.espnAlternate,q))all[q.clubId+'|2026|'+q.league+'|'+q.id]=r.espnAlternate;}return all;
}
export function dmBridgeOnly166(index,r,opt={}){
 const q=lookup(r);if(!q||opt.role||opt.mode&&opt.mode!=='general'||!r.dmVerified166||!identity(r,q)||r.dateOfBirth!==q.dob||!alternate(r.espnAlternate,q)||index.candidates[q.league+'|'+q.id+'|'+q.clubId])return null;
 if(r.cbfPrimary){if(r.cbfPrimary.games!==q.siteGames||r.cbfPrimary.minutes!==q.siteMinutes||r.cbfPrimary.goals!==q.siteGoals||r.displayScope!=='ESPN · 2026'||r.games!==q.providerGames||r.minutes!==q.providerMinutes||r.goals!==q.providerGoals||r.assists!==q.providerAssists)return null;}else if(!primary(r,q))return null;
 const {features,coef,intercept}=data.model;if(features.some(k=>!Number.isFinite(q.values[k])))return null;
 const score=Math.max(0,Math.min(100,intercept+features.reduce((n,k)=>n+coef[k]*q.values[k],0)));if(Math.abs(score-q.general)>1e-6)return null;
 const names={totalTackles:'Desarmes',interceptions:'Interceptações',accuratePasses:'Passes certos',passSuccess:'Acerto de passes',accurateLongBalls:'Bolas longas certas',longSuccess:'Acerto de bolas longas'};
 return {score,minutes:q.providerMinutes,games:q.providerGames,role:'DM',bridgeOnly:true,dmBridge166:true,sourcePhase:q.league,verifiedPhase:q.league,source:'ESPN · modelo de equivalência para volantes',bridgeValues:features.map(k=>({label:names[k],value:q.values[k]*(k.endsWith('Success')?100:1),unit:k.endsWith('Success')?'%':'/90'})),comparison:null,scopeNote:'ESPN e FotMob: '+q.providerGames+' jogos, '+q.providerMinutes+' min, '+q.providerGoals+' G/'+q.providerAssists+' A, '+q.dmAppearances+' aparições como volante. CBF: '+q.siteGames+' jogos, '+q.siteMinutes+' min e '+q.siteGoals+' G; observações separadas.'};
}
"""
for d in [V,W]:
 (d/'dm-equivalence-v166.mjs').write_text(code)
 (d/'dm-equivalence-v166-data.mjs').write_text('export const data166='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n')
for d,stem in [(V,'app'),(W,'return-engine'),(V,'engine-fallback-src')]:
 s=(d/f'{stem}-v165.mjs').read_text()
 s="import {applyDM166,dmIndex166,dmBridgeOnly166} from './dm-equivalence-v166.mjs';\n"+s
 s=s.replace('??christianBridgeOnly(index,row,options)}','??christianBridgeOnly(index,row,options)??dmBridgeOnly166(index,row,options)}')
 s=s.replace('.map(applyChristian165).map(verifiedPhoto)','.map(applyChristian165).map(applyDM166).map(verifiedPhoto)')
 s=s.replace('...rodineiIndex165(currentPlayers)};','...rodineiIndex165(currentPlayers),...dmIndex166(currentPlayers)};')
 s=s.replace("f.partialEquivOnly?'Score geral estimado", "(f.partialEquivOnly||f.bridgeOnly)?'Score geral estimado")
 s=s.replace("f.bridgeOnly?'<p><b>Equivalência ESPN · lateral</b>", "f.bridgeOnly?(f.dmBridge166?'<p><b>Equivalência ESPN · volante</b> · seis métricas observadas; treino retrospectivo 2025 (35 recortes), teste 2026 (41 atletas disjuntos ≥900 min). Série B: 17 no treino, 15 no teste, MAE 8,04, correlação 0,889, viés +3,84. Sem encaixe específico de clube.</p><p>'+esc(f.scopeNote)+'</p>':'<p><b>Equivalência ESPN · lateral</b>")
 s=s.replace("Nenhuma métrica FotMob ausente foi inventada.</p>'+f.bridgeValues", "Nenhuma métrica FotMob ausente foi inventada.</p>')+f.bridgeValues")
 s=s.replace("f.bridgeOnly?'<p>Equivalência ESPN para lateral:","f.bridgeOnly?(f.dmBridge166?'<p>Equivalência ESPN para volante: seis métricas observadas; treino 2025 e teste retrospectivo de 41 atletas disjuntos ≥900 min. Série B: 15 no teste, MAE 8,04; correlação 0,889. Não é encaixe por clube.</p><p>'+esc(f.scopeNote)+'</p>':'<p>Equivalência ESPN para lateral:")
 s=s.replace("1.088 min, 0G, preservado separadamente.</p>':''):'<p>Score geral da competição","1.088 min, 0G, preservado separadamente.</p>':'')):'<p>Score geral da competição")
 s=s.replace("f.bridgeOnly?'ESPN · lateral'","f.bridgeOnly?(f.dmBridge166?'ESPN · volante':'ESPN · lateral')")
 assert s.count('dmBridgeOnly166(index,row,options)')==1 and s.count('.map(applyDM166)')==1 and s.count('...dmIndex166(currentPlayers)')==1
 assert 'Equivalência ESPN · volante' in s
 (d/f'{stem}-v166.mjs').write_text(s)
for f in ['index.html','build.html']:
 p=V/f;s=p.read_text().replace('v165.mjs','v166.mjs');p.write_text(s)
