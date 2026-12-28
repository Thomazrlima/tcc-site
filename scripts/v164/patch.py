from pathlib import Path
import json,math
P=Path(__file__).parent;H=P.parent;V=H/'ht164britez/new';W=H/'ht164britez/wire-src'
q=json.load(open(P/'candidate.json'));raw=json.load(open(P/'stats.json'));s={z['name']:z.get('value')for c in raw['splits']['categories']for z in c['stats']}
mp={'games':'appearances','minutes':'minutes','goals':'totalGoals','assists':'goalAssists','starts':'starts','shots':'totalShots','shotsOnTarget':'shotsOnTarget','yellows':'yellowCards','reds':'redCards','passes':'totalPasses','accuratePasses':'accuratePasses','duels':'duels','duelsWon':'duelsWon','recoveries':'recoveries','progressiveCarries':'progressiveCarries','touches':'touches','touchesInOppBox':'touchesInOppBox','tackles':'totalTackles','interceptions':'interceptions','blocks':'blockedShots','clearances':'effectiveClearance','shotAssists':'shotAssists','crosses':'totalCrosses','accurateCrosses':'accurateCrosses','longBalls':'totalLongBalls','accurateLongBalls':'accurateLongBalls','foulsCommitted':'foulsCommitted','foulsSuffered':'foulsSuffered','bigChancesCreated':'bigChanceCreated','bigChancesMissed':'bigChanceMissed'}
a={k:s[x]for k,x in mp.items()if isinstance(s.get(x),(int,float))and math.isfinite(s[x])and s[x]>=0}
for num,den in [('accuratePasses','passes'),('duelsWon','duels'),('accurateCrosses','crosses'),('accurateLongBalls','longBalls'),('shotsOnTarget','shots')]:
 if num in a and (den not in a or a[num]>a[den]):a.pop(num,None)
a.update(dict(season=2026,valid=True,espnId='200206',league='BRA2',clubId='10870',source='https://sports.core.api.espn.com/v2/sports/soccer/leagues/bra.2/seasons/2026/types/1/athletes/200206/statistics',microSource='https://sports.core.api.espn.com/v2/sports/soccer/leagues/bra.2/seasons/2026/types/1/athletes/200206/statistics',scope='ESPN · 2026 · recorte de competição',identityEvidence='CBF DOB + ESPN roster DOB and current athlete exact club + FotMob complete league ledger 12 games/1073 minutes/0G/1A. CBF observed 11 games/982 min, club roster 38/40 preserved separately; cause of discrepancy not inferred.'))
q['stats']=a;q['candidate']['scopeGuard164']=True
json.dump(q,open(P/'derived.json','w'),ensure_ascii=False,indent=2)
code="""import {evidence as q} from './britez-recovery-v164-data.mjs';
const c=q.candidate,k='BRA2|262851|10870';
function exact(r){
 return r?.current&&r.season===2026&&r.league==='BRA2'&&r.id==='262851'&&r.name==='Emanuel Brítez'&&r.role==='Centre-Back'&&r.clubIds?.length===1&&String(r.clubIds[0])==='10870'&&r.sourceIds?.length===1&&r.sourceIds[0]==='cbf:775569'&&(!r.dateOfBirth||r.dateOfBirth===q.dob)&&r.games===q.cbfGames&&r.minutes===q.cbfMinutes&&r.goals===q.cbfGoals&&r.assists==null;
}
export function applyBritez164(r){
 if(!exact(r)||r.espnAlternate)return r;
 return {...r,dateOfBirth:q.dob,roleEvidence:'observed',roleSource:'FotMob · zagueiro em 12/12 aparições',roleReference:'https://www.fotmob.com/players/427614/',espnAlternate:q.stats,espnResidual160:true,espnResidualProof:q.espnProof,britezVerified164:true};
}
export function britezScope164(r){
 if(!r?.britezVerified164||r.season!==2026||!r.current||r.id!=='262851'||r.league!=='BRA2'||r.role!=='Centre-Back'||r.name!=='Emanuel Brítez'||r.clubIds?.length!==1||String(r.clubIds[0])!=='10870'||r.sourceIds?.length!==1||r.sourceIds[0]!=='cbf:775569'||r.dateOfBirth!==q.dob)return false;
 const s=r.espnAlternate;if(!s||s.espnId!=='200206'||s.games!==12||s.minutes!==1073||s.goals!==0||s.assists!==1)return false;
 if(r.cbfPrimary)return r.cbfPrimary.games===11&&r.cbfPrimary.minutes===982&&r.cbfPrimary.goals===0&&r.displayScope==='ESPN · 2026'&&r.games===12&&r.minutes===1073&&r.goals===0&&r.assists===1;
 return exact(r);
}
export function britezIndex164(rows){
 const r=rows.find(r=>britezScope164(r)&&r.espnAlternate===q.stats);
 return r?{'10870|2026|BRA2|262851':q.stats}:{};
}
export function installBritez164(index,overlay){
 if(overlay?.version!=='V129'||index.candidates[k]||overlay.candidates[k]||c.canonicalId!=='262851'||c.canonicalClubId!=='10870'||c.phase!=='BRA2'||c.minutes!==1073||c.games!==12||!c.identitySha256||!Number.isFinite(c.general)||!c.neutralMissing||!c.detail.roles.CB)return;
 index.candidates[k]=c;overlay.candidates[k]=c;
}
"""
for d in [V,W]:
 (d/'britez-recovery-v164.mjs').write_text(code)
 (d/'britez-recovery-v164-data.mjs').write_text('export const evidence='+json.dumps(q,ensure_ascii=False,separators=(',',':'))+';\n')
 z=(d/'fotmob-ranking-v150.mjs').read_text()
 z="import {britezScope164} from './britez-recovery-v164.mjs';\n"+z
 z=z.replace(".filter(Boolean);\n if(row.fotmobPhase)",".filter(Boolean).filter(c=>!c.scopeGuard164||britezScope164(row));\n if(row.fotmobPhase)",1)
 assert 'britezScope164(row)' in z
 (d/'fotmob-ranking-v164.mjs').write_text(z)
for d,stem in [(V,'app'),(W,'return-engine'),(V,'engine-fallback-src')]:
 s=(d/f'{stem}-v163.mjs').read_text();s="import {applyBritez164,britezIndex164,installBritez164} from './britez-recovery-v164.mjs';\n"+s
 s=s.replace("from './fotmob-ranking-v150.mjs'","from './fotmob-ranking-v164.mjs'")
 s=s.replace('.map(applyLuca163).map(verifiedPhoto)','.map(applyLuca163).map(applyBritez164).map(verifiedPhoto)')
 s=s.replace('...lucaIndex163(currentPlayers)};','...lucaIndex163(currentPlayers),...britezIndex164(currentPlayers)};')
 s=s.replace('installLuca163(fotmobRanking,identityOverlay);','installLuca163(fotmobRanking,identityOverlay);installBritez164(fotmobRanking,identityOverlay);')
 # Precise source discrepancy in the score explanation, not a visible clutter label.
 s=s.replace("+(f.source?'<p>Fonte: '+esc(f.source)+'</p>':'')","+(r.britezVerified164?'<p>Recorte técnico Série B: ESPN e FotMob concordam em 12 jogos, 1.073 min, 0 G/1 A. CBF preservada à parte com 11 jogos, 982 min e assistência ausente; elenco CBF cobre 38/40 partidas previstas. A causa da diferença não foi presumida.</p>':'')+(f.source?'<p>Fonte: '+esc(f.source)+'</p>':'')")
 s=s.replace("+(c.provisional?'<p>Recorte FotMob de '+fmt(c.minutes)+' minutos; maior incerteza por exposição reduzida.</p>':''))","+(c.scopeGuard164?'<p>ESPN e FotMob: 12 jogos, 1.073 minutos, 0 G/1 A. A observação CBF de 11 jogos/982 minutos é preservada separadamente; causa da diferença não presumida.</p>':'')+(c.provisional?'<p>Recorte FotMob de '+fmt(c.minutes)+' minutos; maior incerteza por exposição reduzida.</p>':''))")
 assert s.count('.map(applyBritez164)')==1 and s.count('...britezIndex164(currentPlayers)')==1 and s.count('installBritez164(fotmobRanking,identityOverlay)')==1 and 'Recorte técnico Série B: ESPN' in s
 (d/f'{stem}-v164.mjs').write_text(s)
for f in ['index.html','build.html']:
 s=(V/f).read_text().replace('v163.mjs','v164.mjs');(V/f).unlink();(V/f).write_text(s)
