"""Reconcile CBF official profiles and ESPN club rosters; preserve provider IDs.
Identity evidence is independent of metric-scope evidence. Never match solely by name.
Input checkpoints are exclusively retained in the private academic repository."""
import collections,json,unicodedata,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist'
def norm(n):return ' '.join(re.findall('[a-z0-9]+',unicodedata.normalize('NFKD',n or '').encode('ascii','ignore').decode().lower()))
def names(*v):
 o=set()
 for x in v:
  n=norm(x)
  if n:
   o.add(n);s=n.split()
   if len(s)>2:o.add(s[0]+' '+s[-1])
 return o
def rows(p):
 for l in Path(p).read_text().splitlines():
  try:yield json.loads(l)
  except:pass
profiles={x['cbfId']:x for x in rows('/tmp/halftime-cbf-profiles-2026.jsonl')if x.get('dob')}
ids=json.loads((D/'identity-2026.json').read_text());official=ids['officialProfiles'];links=ids['links'];bios=json.loads((D/'biographies.json').read_text())['players']
bydob=collections.defaultdict(list)
for k,b in bios.items():
 if b.get('dateOfBirth'):bydob[b['dateOfBirth'][:10]].append((k,b))
existing=json.loads((D/'espn-observations-2026-verified.json').read_text())
previous=collections.defaultdict(set)
for z in existing.values():previous[str(z['espnId'])].add(str(z['cbfId']))
for id,z in official.items():
 if z.get('dob') and not z.get('dobConflict'):profiles.setdefault(id,{'cbfId':id,'dob':z['dob'],'alias':z.get('alias'),'fullName':z.get('fullName'),'source':z.get('url')})
found=[]
for club in rows('/tmp/halftime-espn-brazil-rosters-2026.jsonl'):
 if 'athletes' not in club:continue
 lg,cid=club['league'],club['clubId'];k=f'{cid}|2026|{lg}';path=D/'historical-rosters'/f'{cid}.json'
 if not path.exists():continue
 roster=json.loads(path.read_text()).get(k,{}).get('players',[])
 for p in roster:
  cbf=str(p['sourceId']).removeprefix('cbf:');o=profiles.get(cbf)
  if not o or official.get(cbf,{}).get('dobConflict'):continue
  alias=names(o.get('alias'),o.get('fullName'),p.get('sourceName'),p.get('name'),links.get(cbf,{}).get('name'))
  matches=[a for a in club['athletes']if a.get('dob')==o['dob'] and names(a.get('name'),a.get('fullName')) & alias]
  if len(matches)!=1:continue
  a=matches[0];eid=str(a['id']);s=a['metrics']
  if previous[eid] and previous[eid]!={cbf}:continue
  tmatch=[(tid,b) for tid,b in bydob.get(o['dob'],[]) if names(b.get('name')) & alias]
  tid=str(links.get(cbf,{}).get('tm')or '') or (tmatch[0][0]if len(tmatch)==1 else None)
  matched=s.get('appearances')==p.get('games') and (p.get('goals') is None or s.get('totalGoals')==p.get('goals')) and isinstance(s.get('goalAssists'),(int,float)) and isinstance(s.get('totalGoals'),(int,float))
  found.append({'cbfId':cbf,'espnId':eid,'tmId':tid,'league':lg,'clubId':cid,'season':2026,'name':a['name'],'cbfSource':o['source'],'espnSource':club['source'],'dob':o['dob'],'alias':o.get('alias'),'fullName':o.get('fullName'),'scopeMatched':matched,'CBFgames':p.get('games'),'CBFgoals':p.get('goals'),'espnMetrics':s,'previouslyVerified':any(str(q['cbfId'])==cbf and str(q['espnId'])==eid for q in existing.values()),'identityEvidence':'Official CBF DOB + exact official/derived alias, unique ESPN club roster in season'})
byE=collections.defaultdict(set);byC=collections.defaultdict(set)
for r in found:byE[r['espnId']].add(r['cbfId']);byC[r['cbfId']].add(r['espnId'])
for r in found:r['conflict']=len(byE[r['espnId']])>1 or len(byC[r['cbfId']])>1
summary={}
for lg in ('BRA1','BRA2'):
 rr=[r for r in found if r['league']==lg and not r['conflict']];summary[lg]={'verifiedScopeRows':sum(r['scopeMatched']for r in rr),'newScopeRows':sum(r['scopeMatched']and not r['previouslyVerified']for r in rr),'newIdentityRows':sum(not r['previouslyVerified']for r in rr),'totalIdentityRows':len(rr),'conflictRows':sum(r['league']==lg and r['conflict']for r in found)}
print(json.dumps(summary,ensure_ascii=False))
Path('/tmp/halftime-cbf-espn-official-2026.json').write_text(json.dumps({'summary':summary,'records':found},ensure_ascii=False,separators=(',',':')))
