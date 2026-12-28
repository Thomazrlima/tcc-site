from pathlib import Path
import json
H=Path(__file__).resolve().parent.parent;P=H/'ht159scope';W=H/'halftime-ledger-residual-v159'
one=json.load(open(W/'results.json'))['accepted'];multi=json.load(open(W/'multi-results.json'))['accepted'];score=json.load(open(W/'score-calibrated.json'));assert len(one)==len(multi)==24 and len(score['candidates'])==8
# Keep exact same distinct club observations, but do not send the third-party match ledger itself.
data={'single':{k:[x[f]for f in ['name','clubId','sourceIds','games','goals','siteMinutes','providerId','dob','sha256','counts']]for k,x in one.items()},'multi':{k:[x[f]for f in ['name','clubIds','sourceIds','games','goals','siteMinutes','providerId','dob','sha256','counts','perClub']]for k,x in multi.items()},'scores':score['candidates'],'profiles':score['profiles']}
code="""// Exact registered source identities and same league-season exposure.
const data=DATA;
const single=Object.fromEntries(Object.entries(data.single).map(([k,v])=>{const [league,id]=k.split('|');const [name,clubId,sourceIds,games,goals,siteMinutes,providerId,dob,sha256,counts]=v;return [k,{league,id,name,clubIds:[clubId],sourceIds,games,goals,siteMinutes,providerId,dob,sha256,counts,perClub:{}}]}));
const multi=Object.fromEntries(Object.entries(data.multi).map(([k,v])=>{const [league,id]=k.split('|');const [name,clubIds,sourceIds,games,goals,siteMinutes,providerId,dob,sha256,counts,perClub]=v;return [k,{league,id,name,clubIds,sourceIds,games,goals,siteMinutes,providerId,dob,sha256,counts,perClub}]}));
const all={...single,...multi};const roster=new Map();
for(const x of Object.values(all))for(const clubId of x.clubIds)for(const sid of new Set(x.sourceIds))roster.set(x.league+'|'+clubId+'|'+sid,x);
const same=(a,b)=>JSON.stringify([...a].map(String).sort())===JSON.stringify([...b].map(String).sort());
function applyCounts(r,x,counts,multiple=false){const q={...r};let changed=false;for(const[k,v]of Object.entries(counts)){if(r[k]==null&&Number.isFinite(v)&&v>=0){q[k]=v;changed=true;}}
if(!changed)return r;if(q.shots!=null&&q.shotsOnTarget!=null&&q.shotsOnTarget>q.shots){q.shots=r.shots;q.shotsOnTarget=r.shotsOnTarget;}
if(q.yellows!==r.yellows||q.reds!==r.reds)q.cardSources={yellows:r.yellows!=null?r.cardSources?.yellows:'FotMob · aparições verificadas',reds:r.reds!=null?r.cardSources?.reds:'FotMob · aparições verificadas'};
if(r.assists==null&&q.assists!=null)q.scope=multiple?'CBF · total da liga em 2026; FotMob · assistências verificadas nos clubes do mesmo recorte':'CBF · jogos, minutos e gols de 2026; FotMob · assistências na lista integral de aparições';q.observedCountsSource='https://www.fotmob.com/players/'+x.providerId+'/';q.observedCountsProof=x.sha256;return q;}
export function repairResidualCounts(r){const x=all[r.league+'|'+r.id];if(!x||!r.current||r.season!==2026||r.name!==x.name||r.games!==x.games||r.minutes!==x.siteMinutes||r.goals!==x.goals||!same(r.clubIds||[],x.clubIds)||!same(r.sourceIds||[],x.sourceIds)||r.dateOfBirth&&r.dateOfBirth!==x.dob)return r;return applyCounts(r,x,x.counts,x.clubIds.length>1);}
export function repairResidualRoster(p,r){const x=roster.get(r.league+'|'+String(r.clubId)+'|'+String(p.sourceId));if(!x||r.season!==2026||p.identityQuarantined||p.profileBirth&&p.profileBirth!==x.dob)return p;
const c=x.clubIds.length===1?x:x.perClub[String(r.clubId)];if(!c||p.games!==c.games||p.minutes!==c.siteMinutes||p.goals!==c.goals)return p;return applyCounts(p,x,c.counts,false);}
export function installResidual159(index,overlay){if(overlay?.version!=='V129')return;for(const[k,c]of Object.entries(data.scores)){if(index.candidates[k]||overlay.candidates[k]||k!==c.phase+'|'+c.canonicalId+'|'+c.canonicalClubId||!c.identitySha256||!Number.isFinite(c.general)||c.minutes<(c.lowerExposure?300:c.shortExposure?450:600))continue;index.candidates[k]=c;overlay.candidates[k]=c;}}
export function mergeResidual159Profiles(records,lg){for(const [k,list]of Object.entries(data.profiles)){if(!k.startsWith(lg+'|'))continue;const cur=records[k]||[];for(const r of list){const same=cur.filter(q=>String(q.providerId)===String(r.providerId)&&String(q.clubId)===String(r.clubId)&&(q.phase||lg)===r.phase);if(!same.length){cur.push(r);continue}for(const q of same)if(q.minutes===r.minutes&&q.games===r.games)q.metrics={...r.metrics,...q.metrics};}records[k]=cur;}}
""".replace('DATA',json.dumps(data,ensure_ascii=False,separators=(',',':')))
for folder in [P/'new',P/'wire-src']:(folder/'residual-recovery-v159.mjs').write_text(code)
def patch(s):
 s="import {repairResidualCounts,repairResidualRoster,installResidual159,mergeResidual159Profiles} from './residual-recovery-v159.mjs';\n"+s
 s=s.replace('.map(repairExtendedLedger).map(verifiedPhoto)','.map(repairExtendedLedger).map(repairResidualCounts).map(verifiedPhoto)')
 s=s.replace('let q=repairExtendedRoster(repairLedgerRoster(repairObservedRoster(identity2026(currentPosition(p,key)),r),r),r);','let q=repairResidualRoster(repairExtendedRoster(repairLedgerRoster(repairObservedRoster(identity2026(currentPosition(p,key)),r),r),r),r);')
 s=s.replace('installPositionRecovery(fotmobRanking,identityOverlay);','installPositionRecovery(fotmobRanking,identityOverlay);installResidual159(fotmobRanking,identityOverlay);')
 s=s.replace('mergePositionProfiles(fotmobProfiles,k);','mergePositionProfiles(fotmobProfiles,k);mergeResidual159Profiles(fotmobProfiles,k);')
 assert s.count('.map(repairResidualCounts)')==1 and s.count('let q=repairResidualRoster')==1 and s.count('installResidual159(fotmobRanking,identityOverlay)')==1 and s.count('mergeResidual159Profiles(fotmobProfiles,k)')==2
 return s
(P/'new/app-v159.mjs').write_text(patch((P/'new/app-v158.mjs').read_text()))
(P/'wire-src/return-engine-v159.mjs').write_text(patch((P/'wire-src/return-engine-v158.mjs').read_text()))
(P/'new/engine-fallback-src-v159.mjs').write_text(patch((P/'new/engine-fallback-src-v158.mjs').read_text()))
