"""Enrich already verified CBF–ESPN identities with coherent ESPN Core metrics.
Never divide ESPN events by CBF minutes; compare appearances, goals and assists first.
"""
from pathlib import Path
import json,urllib.request,concurrent.futures as cf,datetime,collections
ROOT=Path(__file__).resolve().parents[1];src=json.loads((ROOT/'dist/espn-observations-2026-verified.json').read_text())
p=Path('/tmp/halftime-espn-verified-micro-v74.jsonl');cache={}
if p.exists():
 for line in p.read_text().splitlines():
  try:
   r=json.loads(line);cache[r['key']]=r
  except ValueError:pass
jobs=[(key,r) for key,r in src.items() if key not in cache and r.get('espnId') and not all(isinstance(r.get(k),(int,float)) for k in ('minutes','passes','touches','duelsWon','recoveries'))]
def get(pair):
 key,r=pair;club,year,league,pid=key.split('|');eid=str(r['espnId'])
 url=f'https://sports.core.api.espn.com/v2/sports/soccer/leagues/bra.{league[-1]}/seasons/2026/types/1/athletes/{eid}/statistics'
 out={'key':key,'espnId':eid,'source':url,'valid':False,'collectedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  req=urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'Halftime academic source reconciliation'})
  with urllib.request.urlopen(req,timeout=18) as f:d=json.load(f)
  s={m['name']:m.get('value') for c in d['splits']['categories'] for m in c['stats']}
  if any(s.get(k)!=r.get(v) for k,v in [('appearances','games'),('totalGoals','goals'),('goalAssists','assists')]):raise ValueError('scope mismatch')
  if not isinstance(s.get('minutes'),(float,int)) or not 0<s['minutes']<=130*r['games']:raise ValueError('invalid ESPN minutes')
  out.update(valid=True,stats=s,identityEvidence=r.get('identityEvidence'))
 except Exception as e:out['error']=str(e)
 return out
print('pending',len(jobs),'cached',len(cache),flush=True)
with p.open('a') as f,cf.ThreadPoolExecutor(max_workers=5) as e:
 for i,r in enumerate(e.map(get,jobs),1):
  f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n');f.flush();cache[r['key']]=r
  if i%50==0:print(i,'/',len(jobs),sum(v['valid'] for v in cache.values()),flush=True)
print('valid',sum(v['valid'] for v in cache.values()),'errors',collections.Counter(v.get('error') for v in cache.values() if not v['valid']).most_common(10),flush=True)
