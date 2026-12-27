"""Permanent identity graph; names are display only after adjudicated provider links.
The graph uses verified source IDs and retains the evidence/season and conflicts."""
import json,collections,gzip
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'dist';ROOT=D.parent
ids=json.loads((D/'identity-2026.json').read_text());obs=json.loads((D/'espn-observations-2026-verified.json').read_text());market=json.loads((ROOT/'docs/market-profiles-2026-BRA2.json').read_text())['observations'];by=collections.defaultdict(list)
for key,r in obs.items():by[str(r['cbfId'])].append(r)
alts=json.loads((ROOT/'docs/current-alternate-espn-2026.json').read_text());
for key,r in alts.items():by[str(r['cbfId'])].append(r)
independent=collections.defaultdict(set)
extra=ROOT/'docs/official-cbf-espn-identity-2026.json'
if extra.exists():
 for r in json.loads(extra.read_text())['records']:
  if not r['conflict']:independent[str(r['cbfId'])].add(str(r['espnId']))
rows=[];e2cbf=collections.defaultdict(set);tm2cbf=collections.defaultdict(set)
for cbf in sorted(set(ids['links'])|set(ids['officialProfiles'])|set(by)|set(independent)):
 link=ids['links'].get(cbf,{});official=ids['officialProfiles'].get(cbf,{});rec=by.get(cbf,[]);tm=str(link['tm']) if link.get('tm') else None;espns=sorted({str(r['espnId'])for r in rec}|independent[cbf]);other_tm={str(r['tmId'])for r in rec if r.get('tmId')};conflict=bool(official.get('dobConflict') or len(espns)>1 or len(other_tm)>1 or tm and other_tm and tm not in other_tm)
 if not tm and len(other_tm)==1:tm=next(iter(other_tm))
 for espn in espns:e2cbf[espn].add(cbf)
 if tm:tm2cbf[tm].add(cbf)
 rows.append({'canonicalId':'tm:'+tm if tm and not conflict else 'cbf:'+cbf,'cbfId':cbf,'transfermarktId':tm,'espnIds':espns,'apiFootballId':link.get('api'),'name':link.get('name')or official.get('alias'),'dateOfBirth':None if official.get('dobConflict')else official.get('dob')or link.get('dateOfBirth'),'identityEvidence':link.get('identitySources')or ['historical verified linkage'] if link.get('tm') else ['CBF official ID'],'sourceObservations':[{'season':r['season'],'clubLeagueScope':k,'source':r['source'],'games':r['games'],'goals':r['goals'],'identityEvidence':r.get('identityEvidence')}for k,r in obs.items()if str(r['cbfId'])==cbf]+[{'season':r['season'],'source':r['source'],'scopeMatched':False,'identityEvidence':r['identityEvidence']}for r in alts.values()if str(r['cbfId'])==cbf],'conflict':conflict,'market2026':market.get(tm) if tm else None})
# Flag shared IDs; leave existing records unchanged, no automatic merge of conflicting athletes.
for r in rows:
 if any(len(e2cbf[e])>1 for e in r['espnIds'])or r['transfermarktId'] and len(tm2cbf[r['transfermarktId']])>1:r['conflict']=True;r['canonicalId']='cbf:'+r['cbfId']
summary={'total':len(rows),'tmLinked':sum(bool(r['transfermarktId'])and not r['conflict']for r in rows),'espnLinked':sum(bool(r['espnIds'])and not r['conflict']for r in rows),'threeWay':sum(bool(r['transfermarktId'] and r['espnIds'])and not r['conflict']for r in rows),'conflicts':sum(r['conflict']for r in rows)}
with gzip.open('/tmp/halftime-player-identity-crosswalk-2026.json.gz','wt',encoding='utf8') as f:json.dump({'summary':summary,'links':rows,'rule':'Only verified IDs drive joins; evidence includes same club/year and games/goals. Conflicts are quarantined; no name-only merges.'},f,ensure_ascii=False,separators=(',',':'))
(ROOT/'docs/player-identity-crosswalk-summary-2026.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary)
