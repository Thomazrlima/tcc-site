"""Historical roster census: enumerate season-specific ESPN Core teams, never the
site teams endpoint (that endpoint ignored season=2020 in the control test).
Then request each team's actual season roster; do not claim whole-season stats before phase audit.
Raw records/URL provenance are frozen only into the private TCC repository."""
import collections,json,re,urllib.request,concurrent.futures as cf,datetime,sys
from pathlib import Path
spec={'BRA1':'bra.1','BRA2':'bra.2','ARG':'arg.1','CLPD':'chi.1','PER1':'per.1','MEX1':'mex.1','COL1':'col.1','ECU1':'ecu.1','BOL1':'bol.1','URU1':'uru.1'}
brazil='--only-brazil' in sys.argv
if brazil:spec={k:v for k,v in spec.items() if k.startswith('BRA')}
else:spec={k:v for k,v in spec.items() if not k.startswith('BRA')}
suffix='-brazil' if brazil else ''
index=Path('/tmp/halftime-espn-historical-team-index'+suffix+'.jsonl');out=Path('/tmp/halftime-espn-historical-rosters'+suffix+'.jsonl')
def get(u):
 req=urllib.request.Request(u,headers={'User-Agent':'Halftime academic season coverage','Accept':'application/json'})
 with urllib.request.urlopen(req,timeout=22) as f:return json.load(f)
def records(p):
 if p.exists():
  for l in p.read_text().splitlines():
   try:yield json.loads(l)
   except:pass
def fetchindex(j):
 lg,y=j;code=spec[lg];u=f'https://sports.core.api.espn.com/v2/sports/soccer/leagues/{code}/seasons/{y}/teams?limit=100';d={'league':lg,'year':y,'source':u}
 try:
  r=get(u);teams=[re.search(r'/teams/(\d+)\?',x['$ref']).group(1) for x in r['items']];assert r['count']==len(teams) and len(teams)==len(set(teams));d.update(teamIds=teams,expected=len(teams))
 except Exception as e:d['error']=str(e)
 return d
cache={(r['league'],r['year']):r for r in records(index) if 'teamIds'in r}
jobs=[(lg,y)for lg in spec for y in range(2020,2026)if (lg,y)not in cache]
with index.open('a') as f,cf.ThreadPoolExecutor(max_workers=4)as e:
 for r in e.map(fetchindex,jobs):
  f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
  if 'teamIds'in r:cache[r['league'],r['year']]=r
  print('index',r['league'],r['year'],r.get('expected',r.get('error')),flush=True)
keys={(r['league'],r['year'],r['teamId'])for r in records(out)if r.get('valid')}
jobs=[(lg,y,tid)for (lg,y),r in cache.items()for tid in r['teamIds']if (lg,y,tid)not in keys]
print('season indexes',len(cache),'historical team rosters pending',len(jobs),flush=True)
def fetchroster(j):
 lg,y,tid=j;code=spec[lg];u=f'https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/teams/{tid}/roster?season={y}'
 d={'league':lg,'year':y,'teamId':tid,'source':u,'valid':False}
 try:
  r=get(u);s=r.get('season',{});assert s.get('year')==y, f'season mismatch {s.get("year")}'
  d.update(valid=True,phase=s,team=r.get('team',{}).get('displayName'),players=[{'id':str(a['id']),'name':a.get('displayName'),'fullName':a.get('fullName'),'dob':(a.get('dateOfBirth')or '')[:10],'position':a.get('position'),'metrics':{m['name']:m.get('value')for c in a.get('statistics',{}).get('splits',{}).get('categories',[])for m in c.get('stats',[])}}for a in r.get('athletes',[])])
 except Exception as e:d['error']=str(e)
 return d
with out.open('a') as f,cf.ThreadPoolExecutor(max_workers=5)as e:
 for j,r in enumerate(e.map(fetchroster,jobs),1):
  f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if j%20==0:print('rosters',j,'/',len(jobs),flush=True)
