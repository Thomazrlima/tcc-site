from pathlib import Path
import json
H=Path(__file__).resolve().parent.parent;P=H/'ht158ledger'
d=json.load(open(H/'halftime-ledger-extended-v158/results.json'))['accepted'];assert len(d)==209
code="""// Complete observed list + career and exact independent CBF/FotMob census.
const data=Object.fromEntries(Object.entries(DATA).map(([key,v])=>{const [league,id]=key.split('|');const [name,clubId,sourceIds,games,goals,siteMinutes,providerId,dob,sha256,counts]=v;return [key,{league,id,name,clubId,sourceIds,games,goals,siteMinutes,providerId,dob,sha256,counts,sourceUrl:'https://www.fotmob.com/players/'+providerId+'/'}]}));
const bySource=new Map();
for(const x of Object.values(data))for(const s of x.sourceIds){const key=x.league+'|'+s;if(bySource.has(key))bySource.set(key,null);else bySource.set(key,x);}
function observed(x,r){const q={...r};let changed=false;
 for(const [k,v]of Object.entries(x.counts)){if(r[k]==null&&Number.isFinite(v)&&v>=0){q[k]=v;changed=true;}}
 if(!changed)return r;
 if(q.shotsOnTarget!=null&&q.shots!=null&&q.shotsOnTarget>q.shots){q.shots=r.shots;q.shotsOnTarget=r.shotsOnTarget;}
 if(q.yellows!==r.yellows||q.reds!==r.reds)q.cardSources={yellows:r.yellows!=null?r.cardSources?.yellows:'FotMob · aparições verificadas',reds:r.reds!=null?r.cardSources?.reds:'FotMob · aparições verificadas'};
 q.observedCountsSource=x.sourceUrl;q.observedCountsProof=x.sha256;
 if(r.assists==null&&q.assists!=null)q.scope='CBF · jogos, minutos e gols de 2026; FotMob · assistências na lista integral de aparições';
 return q;
}
export function repairExtendedLedger(r){const x=data[r.league+'|'+r.id];if(!x||!r.current||r.season!==2026||r.name!==x.name||r.games!==x.games||r.minutes!==x.siteMinutes||r.goals!==x.goals||r.clubIds?.length!==1||String(r.clubIds[0])!==x.clubId||!x.sourceIds.every(s=>r.sourceIds?.includes(s))||r.dateOfBirth&&r.dateOfBirth!==x.dob)return r;return observed(x,r);}
export function repairExtendedRoster(p,r){const x=bySource.get(r.league+'|'+String(p.sourceId));if(!x||r.season!==2026||String(r.clubId)!==x.clubId||p.games!==x.games||p.minutes!==x.siteMinutes||p.goals!==x.goals||p.identityQuarantined||p.profileBirth&&p.profileBirth!==x.dob)return p;return observed(x,p);}
""".replace('DATA',json.dumps({k:[x[f]for f in ['name','clubId','sourceIds','games','goals','siteMinutes','providerId','dob','sha256','counts']]for k,x in d.items()},ensure_ascii=False,separators=(',',':')))
for folder in [P/'new',P/'wire-src']:(folder/'ledger-recovery-v158.mjs').write_text(code)
def patch(s):
 s="import {repairExtendedLedger,repairExtendedRoster} from './ledger-recovery-v158.mjs';\n"+s
 s=s.replace('.map(repairLedgerCounts).map(verifiedPhoto)','.map(repairLedgerCounts).map(repairExtendedLedger).map(verifiedPhoto)')
 s=s.replace('let q=repairLedgerRoster(repairObservedRoster(identity2026(currentPosition(p,key)),r),r);','let q=repairExtendedRoster(repairLedgerRoster(repairObservedRoster(identity2026(currentPosition(p,key)),r),r),r);')
 assert s.count('.map(repairExtendedLedger)')==1 and s.count('let q=repairExtendedRoster')==1
 return s
(P/'new/app-v158.mjs').write_text(patch((P/'new/app-v157.mjs').read_text()))
(P/'wire-src/return-engine-v158.mjs').write_text(patch((P/'wire-src/return-engine-v157.mjs').read_text()))
(P/'new/engine-fallback-src-v158.mjs').write_text(patch((P/'new/engine-fallback-src-v157.mjs').read_text()))
