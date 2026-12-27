"""Collect ESPN A/B roster and documented statistics for ID reconciliation."""
import ast,json,urllib.request,concurrent.futures as cf,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
tree=ast.parse((ROOT/'scripts/enrich-espn-2026-crosswalk.py').read_text())
maps={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('A','B')}
out=Path('/tmp/halftime-espn-brazil-rosters-2026.jsonl')
def fetch(job):
 lg,club,tid=job;url=f'https://site.api.espn.com/apis/site/v2/sports/soccer/bra.{lg[-1]}/teams/{tid}/roster?season=2026'
 d={'league':lg,'clubId':club,'espnClubId':tid,'source':url,'collectedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'Halftime academic identity reconciliation'}),timeout=25) as f:r=json.load(f)
  assert r.get('season',{}).get('year')==2026
  d['athletes']=[{'id':str(x['id']),'name':x.get('displayName'),'fullName':x.get('fullName'),'dob':(x.get('dateOfBirth') or '')[:10],'position':x.get('position'),'photo':x.get('headshot'),'metrics':{s['name']:s.get('value') for c in x.get('statistics',{}).get('splits',{}).get('categories',[]) for s in c.get('stats',[])}}for x in r.get('athletes',[])]
 except Exception as e:d['error']=str(e)
 return d
jobs=[('BRA'+str(i),k,v) for i,l in [(1,'A'),(2,'B')]for k,v in maps[l].items()]
with out.open('w') as f,cf.ThreadPoolExecutor(max_workers=5)as e:
 for r in e.map(fetch,jobs):
  f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  print(r['league'],r['clubId'],len(r.get('athletes',[])),r.get('error',''),flush=True)
