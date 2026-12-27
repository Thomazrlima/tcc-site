"""Prioritized historical official ESPN fixture and boxscore recovery.
Calendar year explicitly separated from ESPN season identifier, including Mexico split seasons.
Use existing verified team indexes and fixture IDs; no guessing missing data.
"""
from pathlib import Path
import json,urllib.request,concurrent.futures as cf,collections,sys
Y=int(sys.argv[1]) if len(sys.argv)>1 else 2025
spec={'COL1':'col.1','ECU1':'ecu.1','BOL1':'bol.1','MEX1':'mex.1'}
schedule_only='--schedule-only' in sys.argv
selected={x for x in sys.argv[2:] if not x.startswith('--')} or set(spec)
separate='--separate' in sys.argv
P=Path('/tmp');schedule=P/f'halftime-historical-v77-schedule-{Y}.jsonl';result=P/f'halftime-historical-v77-matches-{Y}.jsonl'
def read(p):
 if p.exists():
  for line in p.read_text().splitlines():
   try:yield json.loads(line)
   except ValueError:pass
teams={}
for x in read(P/'halftime-espn-historical-team-index.jsonl'):
 if x['league'] not in selected:continue
 if x['year']==Y or (x['league']=='MEX1' and x['year']==Y-1):
  teams[x['league'],x['year']]=set(map(str,x['teamIds']))
def get(u):
 with urllib.request.urlopen(urllib.request.Request(u,headers={'Accept':'application/json','User-Agent':'Halftime historical match exposure research'}),timeout=20)as f:return json.load(f)
def sched(j):
 lg,season,tid=j;u=f'https://site.api.espn.com/apis/site/v2/sports/soccer/{spec[lg]}/teams/{tid}/schedule?season={season}'
 a={'league':lg,'year':Y,'providerSeason':season,'teamId':tid,'source':u}
 try:
  x=get(u);events=[]
  if x.get('requestedSeason',{}).get('year')!=season:raise ValueError('requested season mismatch')
  for e in x.get('events',[]):
   c=e['competitions'][0];ids=[str(r['id'])for r in c['competitors']]
   if e.get('season',{}).get('year')!=season or not str(e.get('date','')).startswith(str(Y)) or not (e.get('status')or c.get('status',{})).get('type',{}).get('completed'):continue
   if tid not in ids or any(i not in teams[lg,season] for i in ids):continue
   events.append({'league':lg,'year':Y,'providerSeason':season,'id':str(e['id']),'date':e['date'],'teams':ids,'boxscoreAvailable':c.get('boxscoreAvailable'),'scheduleSource':u})
  a['events']=events
 except Exception as e:a['error']=str(e)
 return a
done={};attempts=collections.Counter()
for a in read(schedule):
 k=a['league'],a['providerSeason'],a['teamId'];attempts[k]+=1
 if k not in done or 'events' in a or 'events' not in done[k]:done[k]=a
def retryable(k):
 a=done.get(k);return a is None or ('events' not in a and 'timed out' in str(a.get('error','')).lower() and attempts[k]<2)
jobs=[(l,y,t)for(l,y),ts in teams.items()for t in sorted(ts)if retryable((l,y,t))]
print('schedule pending',len(jobs),flush=True)
with schedule.open('a')as f,cf.ThreadPoolExecutor(max_workers=5)as e:
 for i,a in enumerate(e.map(sched,jobs),1):
  done[a['league'],a['providerSeason'],a['teamId']]=a;f.write(json.dumps(a,separators=(',',':'))+'\n');f.flush()
  if i%20==0:print('schedules',i,'/',len(jobs),flush=True)
if schedule_only:raise SystemExit(0)
events={}
for k,a in done.items():
 if a['league'] not in selected:continue
 for e in a.get('events',[]):events[e['league'],e['id']]=e
def match(a):
 u=f'https://site.api.espn.com/apis/site/v2/sports/soccer/{spec[a["league"]]}/summary?event={a["id"]}';r={**a,'source':u,'valid':False}
 try:
  d=get(u);h=d.get('header',{});c=h.get('competitions',[{}])[0];ids=[str(x['id'])for x in c.get('competitors',[])]
  if str(c.get('id'))!=a['id']or set(ids)!=set(a['teams'])or not c.get('status',{}).get('type',{}).get('completed'):raise ValueError('summary match mismatch')
  rosters={}
  for x in d.get('rosters',[]):
   i=str(x.get('team',{}).get('id'));p=x.get('roster')or []
   if i in ids and p:rosters[i]=[{'id':str(q['athlete']['id']),'name':q['athlete'].get('displayName'),'starter':q.get('starter'),'active':q.get('active'),'position':q.get('position'),'subbedIn':q.get('subbedIn'),'subbedOut':q.get('subbedOut'),'stats':{k['name']:k.get('value')for k in q.get('stats',[])}}for q in p if q.get('athlete',{}).get('id')]
  ev=[{'id':x.get('id'),'type':x.get('type'),'clock':x.get('clock'),'period':x.get('period'),'teamId':str(x.get('team',{}).get('id')),'participants':[str(p['athlete']['id'])for p in x.get('participants',[])if p.get('athlete',{}).get('id')],'scoringPlay':x.get('scoringPlay')}for x in d.get('keyEvents',[])]
  r.update(valid=len(rosters)==2,rosters=rosters,events=ev,format=d.get('format'),score=[{'id':str(x['id']),'score':x.get('score')}for x in c.get('competitors',[])])
 except Exception as e:r['error']=str(e)
 return r
output=result if not separate else P/('halftime-historical-v77-matches-'+str(Y)+'-'+'-'.join(sorted(selected))+'-extra.jsonl')
seen={(a['league'],a['id']):a for a in read(result)}
if separate:seen.update({(a['league'],a['id']):a for a in read(output)})
pending=[a for k,a in events.items()if k not in seen]
print('fixtures',collections.Counter(k[0]for k in events),'pending',len(pending),'prior',len(seen),flush=True)
with output.open('a')as f,cf.ThreadPoolExecutor(max_workers=3 if separate else 5)as e:
 for i,a in enumerate(e.map(match,pending),1):
  seen[a['league'],a['id']]=a;f.write(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if i%50==0:print('matches',i,'/',len(pending),collections.Counter((a['league'],a['valid'])for a in seen.values()),flush=True)
print('done',collections.Counter((a['league'],a['valid'])for a in seen.values()),flush=True)
