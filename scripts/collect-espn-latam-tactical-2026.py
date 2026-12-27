"""Target only current proven comparable-league players with known position and exposure.
Argentina/Peru: two verified disjoint regular phases, no playoffs. Chile: regular phase.
Market price does not gate peer-reference data; player identity and scope do.
"""
from pathlib import Path
import json,collections,urllib.request,concurrent.futures as cf,datetime
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist/latam-data'
spec={'ARG':('arg.1',['1','6']),'PER1':('per.1',['1','2']),'CLPD':('chi.1',['1'])}
index=json.loads((D/'index.json').read_text());jobs={}
for e in index['coverage']:
 lg=e['league']
 if e['year']!=2026 or lg not in spec:continue
 rows=json.loads((D/e['file']).read_text());ids=collections.Counter(str(r[0]) for r in rows if len(r)>3 and isinstance(r[3],(int,float)) and r[3]>0)
 for r in rows:
  if len(r)<19 or not str(r[0]).startswith('espn:') or ids[str(r[0])]!=1 or not r[15] or not r[16] or not r[18] or not isinstance(r[3],(int,float)) or r[3]<900:continue
  if not all(isinstance(r[i],(float,int)) for i in (4,6,7)):continue
  if lg in ('ARG','PER1') and (len(r)<20 or r[19]!='regular_league_complete'):continue
  jobs[(lg,str(r[0]).split(':')[1])]=r
p=Path('/tmp/halftime-latam-tactical-v75.jsonl');seen={}
if p.exists():
 for l in p.read_text().splitlines():
  try:x=json.loads(l);seen[(x['league'],x['espnId'])]=x
  except ValueError:pass
def fetch(job):
 (lg,eid),r=job;code,phases=spec[lg];out={'league':lg,'espnId':eid,'tmId':str(r[16]),'expected':dict(minutes=r[3],games=r[4],goals=r[6],assists=r[7]),'valid':False,'observations':[],'collectedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  for ph in phases:
   u=f'https://sports.core.api.espn.com/v2/sports/soccer/leagues/{code}/seasons/2026/types/{ph}/athletes/{eid}/statistics'
   req=urllib.request.Request(u,headers={'Accept':'application/json','User-Agent':'Halftime academic scope validation'})
   with urllib.request.urlopen(req,timeout=18) as f:d=json.load(f)
   s={m['name']:m.get('value') for c in d['splits']['categories'] for m in c['stats']}
   if not isinstance(s.get('minutes'),(int,float)) or not isinstance(s.get('appearances'),(int,float)) or not 0<=s['minutes']<=130*s['appearances']:raise ValueError('invalid exposure')
   out['observations'].append({'phase':ph,'source':u,'stats':s})
  ss=[x['stats'] for x in out['observations']]
  keys=set.intersection(*(set(s) for s in ss))
  totals={k:sum(s[k] for s in ss) for k in keys if all(isinstance(s[k],(int,float)) for s in ss)}
  if [totals.get(k) for k in ['minutes','appearances','totalGoals','goalAssists']]!=[r[i] for i in [3,4,6,7]]:raise ValueError('scope mismatch')
  out.update(valid=True,totals=totals)
 except Exception as e:out['error']=str(e)
 return out
pending=[x for x in jobs.items() if x[0] not in seen]
print('eligible',len(jobs),'by league',collections.Counter(k[0] for k in jobs),'pending',len(pending),flush=True)
with p.open('a') as f,cf.ThreadPoolExecutor(max_workers=4) as e:
 for i,x in enumerate(e.map(fetch,pending),1):
  seen[(x['league'],x['espnId'])]=x;f.write(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if i%30==0:print(i,'/',len(pending),collections.Counter((r['league'],r['valid']) for r in seen.values()),flush=True)
print('done',collections.Counter((r['league'],r['valid']) for r in seen.values()),flush=True)
