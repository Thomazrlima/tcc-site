"""Collect Argentine regular fixtures from each club schedule, deduplicate by event ID,
then summary boxscore (both teams). Core team phase endpoint returned only 3 Boca games;
do not use that partial aggregate for the annual context. All raw data private TCC."""
import json,collections,concurrent.futures as cf,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];C=json.loads((ROOT/'dist/current-club-catalog-2026.json').read_text())['clubs']
clubs={x['teamId']:k for k,x in C.items()if x['league']=='ARG'and x['source']=='ESPN'}
idx=Path('/tmp/halftime-arg-2026-schedules.jsonl');out=Path('/tmp/halftime-arg-2026-boxscores.jsonl')
def data(p):
 if p.exists():
  for l in p.read_text().splitlines():
   try:yield json.loads(l)
   except:pass
def get(u):
 with urllib.request.urlopen(urllib.request.Request(u,headers={'Accept':'application/json','User-Agent':'Halftime team style research'}),timeout=22)as f:return json.load(f)
def schedule(tid):
 u=f'https://site.api.espn.com/apis/site/v2/sports/soccer/arg.1/teams/{tid}/schedule?season=2026';r={'teamId':tid,'source':u}
 try:
  d=get(u);assert d.get('season',{}).get('year')==2026
  r['events']=[{'id':str(a['id']),'date':a['date'],'phase':a['seasonType']['id'],'teams':[{'id':str(x['id']),'score':x.get('score')}for x in a['competitions'][0]['competitors']]}for a in d['events']if a.get('seasonType',{}).get('id')in ['1','6'] and (a.get('status') or a['competitions'][0].get('status',{})).get('type',{}).get('completed')]
 except Exception as e:r['error']=str(e)
 return r
got={r['teamId']:r for r in data(idx)if r.get('events')}
with idx.open('a')as f,cf.ThreadPoolExecutor(max_workers=4)as e:
 for r in e.map(schedule,[t for t in clubs if t not in got]):
  f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
  if 'events'in r:got[r['teamId']]=r
  print('schedule',r['teamId'],len(r.get('events',[])),r.get('error',''),flush=True)
events={}
for r in got.values():
 for a in r['events']:events.setdefault(a['id'],a)
print('unique events',len(events),'team schedules',len(got),flush=True)
seen={r['id']for r in data(out)}
def collect(e):
 u=f'https://site.api.espn.com/apis/site/v2/sports/soccer/arg.1/summary?event={e["id"]}';a={**e,'source':u,'valid':False}
 try:
  d=get(u);b=d.get('boxscore',{}).get('teams',[])
  def val(s):
   try:return float(s.replace('%','').replace(',',''))
   except:return None
  stats={str(t['team']['id']):{s['name']:val(s.get('displayValue',''))for s in t.get('statistics',[])}for t in b}
  if set(stats)!={t['id']for t in e['teams']}:raise ValueError('team identity disagreement')
  required=['possessionPct','totalShots','totalPasses','accuratePasses']
  if not all(all(isinstance(s.get(k),(int,float))for k in required) and s['totalPasses']>0 and s['totalShots']>=0 for s in stats.values()):raise ValueError('required statistic absent')
  a.update(valid=True,stats=stats)
 except Exception as ex:a['error']=str(ex)
 return a
pending=[v for k,v in events.items()if k not in seen]
with out.open('a')as f,cf.ThreadPoolExecutor(max_workers=5)as e:
 for i,r in enumerate(e.map(collect,pending),1):
  f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
  if i%20==0:print('boxscores',i,'/',len(pending),flush=True)
