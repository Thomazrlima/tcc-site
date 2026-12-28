from pathlib import Path
import json,math
P=Path(__file__).parent;H=P.parent;V=H/'ht163luca/new';W=H/'ht163luca/wire-src'
q=json.load(open(P/'candidate.json'));raw=json.load(open(P/'stats.json'));s={z['name']:z.get('value')for c in raw['splits']['categories']for z in c['stats']}
mp={'games':'appearances','minutes':'minutes','goals':'totalGoals','assists':'goalAssists','starts':'starts','shots':'totalShots','shotsOnTarget':'shotsOnTarget','yellows':'yellowCards','reds':'redCards','passes':'totalPasses','accuratePasses':'accuratePasses','duels':'duels','duelsWon':'duelsWon','recoveries':'recoveries','progressiveCarries':'progressiveCarries','touches':'touches','touchesInOppBox':'touchesInOppBox','tackles':'totalTackles','interceptions':'interceptions','blocks':'blockedShots','clearances':'effectiveClearance','shotAssists':'shotAssists','crosses':'totalCrosses','accurateCrosses':'accurateCrosses','longBalls':'totalLongBalls','accurateLongBalls':'accurateLongBalls','foulsCommitted':'foulsCommitted','foulsSuffered':'foulsSuffered','bigChancesCreated':'bigChanceCreated','bigChancesMissed':'bigChanceMissed'}
a={k:s[x]for k,x in mp.items()if isinstance(s.get(x),(int,float))and math.isfinite(s[x])and s[x]>=0}
for num,den in [('accuratePasses','passes'),('duelsWon','duels'),('accurateCrosses','crosses'),('accurateLongBalls','longBalls'),('shotsOnTarget','shots')]:
 if num in a and (den not in a or a[num]>a[den]):a.pop(num,None)
a.update(dict(season=2026,valid=True,espnId='202294',league='BRA2',clubId='2863',source='https://sports.core.api.espn.com/v2/sports/soccer/leagues/bra.2/seasons/2026/types/1/athletes/202294/statistics',microSource='https://sports.core.api.espn.com/v2/sports/soccer/leagues/bra.2/seasons/2026/types/1/athletes/202294/statistics',scope='ESPN · 2026 · recorte de competição',identityEvidence='CBF DOB + ESPN roster DOB and current athlete exact club + FotMob full current league ledger 13 games/1012 minutes/0G/0A. CBF minutes1011 preserved.'))
q['stats']=a;json.dump(q,open(P/'derived.json','w'),ensure_ascii=False,indent=2)
code="""import {evidence as q} from './luca-recovery-v163-data.mjs';
const c=q.candidate,k='BRA2|421718|2863';
function exact(r){
 return r?.current&&r.season===2026&&r.league==='BRA2'&&r.id==='421718'&&r.name==='Luca Sosa'&&r.role==='Centre-Back'&&r.clubIds?.length===1&&String(r.clubIds[0])==='2863'&&r.sourceIds?.length===1&&r.sourceIds[0]==='cbf:972544'&&(!r.dateOfBirth||r.dateOfBirth===q.dob)&&r.games===q.cbfGames&&r.minutes===q.cbfMinutes&&r.goals===q.cbfGoals&&r.assists===0;
}
export function applyLuca163(r){
 if(!exact(r)||r.espnAlternate)return r;
 return {...r,dateOfBirth:q.dob,roleEvidence:'observed',roleSource:'FotMob · zagueiro em 12 das 13 aparições; 1 sem posição',roleReference:'https://www.fotmob.com/players/585911/',espnAlternate:q.stats,espnResidual160:true,espnResidualProof:q.espnProof,lucaVerified163:true};
}
export function lucaIndex163(rows){
 const r=rows.find(r=>exact(r)&&r.lucaVerified163&&r.espnAlternate===q.stats);
 return r?{'2863|2026|BRA2|421718':q.stats}:{};
}
export function installLuca163(index,overlay){
 if(overlay?.version!=='V129'||index.candidates[k]||overlay.candidates[k]||c.canonicalId!=='421718'||c.canonicalClubId!=='2863'||c.phase!=='BRA2'||c.minutes!==1012||c.games!==13||!c.identitySha256||!Number.isFinite(c.general)||!c.neutralMissing||!c.detail.roles.CB)return;
 index.candidates[k]=c;overlay.candidates[k]=c;
}
"""
for d in [V,W]:
 (d/'luca-recovery-v163.mjs').write_text(code)
 (d/'luca-recovery-v163-data.mjs').write_text('export const evidence='+json.dumps(q,ensure_ascii=False,separators=(',',':'))+';\n')
for d,stem in [(V,'app'),(W,'return-engine'),(V,'engine-fallback-src')]:
 s=(d/f'{stem}-v162.mjs').read_text();s="import {applyLuca163,lucaIndex163,installLuca163} from './luca-recovery-v163.mjs';\n"+s
 s=s.replace('.map(applyIago162).map(verifiedPhoto)','.map(applyIago162).map(applyLuca163).map(verifiedPhoto)')
 s=s.replace('...verifiedESPNIndex(currentPlayers)};','...verifiedESPNIndex(currentPlayers),...lucaIndex163(currentPlayers)};')
 s=s.replace('installResidual159(fotmobRanking,identityOverlay);','installResidual159(fotmobRanking,identityOverlay);installLuca163(fotmobRanking,identityOverlay);')
 assert s.count('.map(applyLuca163)')==1 and s.count('...lucaIndex163(currentPlayers)')==1 and s.count('installLuca163(fotmobRanking,identityOverlay)')==1
 (d/f'{stem}-v163.mjs').write_text(s)
for f in ['index.html','build.html']:
 s=(V/f).read_text().replace('v162.mjs','v163.mjs');(V/f).unlink();(V/f).write_text(s)
