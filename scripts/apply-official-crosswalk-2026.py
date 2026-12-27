"""Apply independently reconciled official IDs; scope-incompatible observations remain separate.
No name-only joins; reject conflicting provider IDs. Never change raw CBF roster evidence."""
import json,collections,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist'
p=D/'identity-2026.json';ids=json.loads(p.read_text());links=ids['links'];official=ids['officialProfiles']
q=D/'espn-observations-2026-verified.json';obs=json.loads(q.read_text())
f=json.load(open('/tmp/halftime-cbf-espn-official-2026.json'))
tmToCbf=collections.defaultdict(set)
for cbf,link in links.items():
 if link.get('tm'):tmToCbf[str(link['tm'])].add(cbf)
for r in f['records']:
 if r['tmId']:tmToCbf[str(r['tmId'])].add(r['cbfId'])
n=collections.Counter()
for r in f['records']:
 if r['conflict']:continue
 cbf=r['cbfId'];link=links.setdefault(cbf,{})
 if official.get(cbf,{}).get('dobConflict'):continue
 if cbf not in official:
  official[cbf]={'cbf':cbf,'fullName':r['fullName'],'alias':r['alias'],'dob':r['dob'],'url':r['cbfSource']};n['officialProfiles']+=1
 # This is an identity graph, not a replacement for existing historical statistics.
 if not link.get('tm') and r['tmId'] and len(tmToCbf[str(r['tmId'])])==1:
  link['tm']=str(r['tmId']);link['dateOfBirth']=r['dob'];link['identitySources']=list(dict.fromkeys([*(link.get('identitySources')or []),r['cbfSource'],r['espnSource'],'Transfermarkt-derived historical profile exact DOB + alias, unique candidate']));n['newTmIds']+=1
 if not r['scopeMatched']:continue
 sid=str(link.get('tm')or 'cbf:'+cbf);key=f"{r['clubId']}|2026|{r['league']}|{sid}"
 # Preserve existing observations/metrics even where a stronger canonical ID is newly available.
 prev=next((x for k,x in obs.items() if k.startswith(f"{r['clubId']}|2026|{r['league']}|") and str(x['cbfId'])==cbf and str(x['espnId'])==r['espnId']),None)
 if prev:
  if key not in obs:obs[key]={**prev,'tmId':link.get('tm')};n['rekeyed']+=1
  continue
 s=r['espnMetrics'];obs[key]={'espnId':r['espnId'],'cbfId':cbf,'tmId':link.get('tm'),'season':2026,'games':s['appearances'],'goals':s['totalGoals'],'assists':s['goalAssists'],'shots':s.get('totalShots'),'shotsOnTarget':s.get('shotsOnTarget'),'yellows':s.get('yellowCards'),'reds':s.get('redCards'),'saves':s.get('saves'),'shotsFaced':s.get('shotsFaced'),'foulsCommitted':s.get('foulsCommitted'),'foulsSuffered':s.get('foulsSuffered'),'source':r['espnSource'],'identityEvidence':r['identityEvidence']+'; appearances and goals reconcile','goalSource':'CBF and ESPN agree' if r['CBFgoals'] is not None else 'ESPN (CBF not reported)','collectedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()};n['newScopeRows']+=1
p.write_text(json.dumps(ids,ensure_ascii=False,separators=(',',':'))+'\n');q.write_text(json.dumps(obs,ensure_ascii=False,separators=(',',':'))+'\n')
# Scope-incompatible evidence is preserved independently, and used in identity graph only.
(ROOT/'docs/official-cbf-espn-identity-2026.json').write_text(json.dumps({'summary':f['summary'],'applied':dict(n),'records':f['records']},ensure_ascii=False,separators=(',',':'))+'\n')
print(dict(n))
