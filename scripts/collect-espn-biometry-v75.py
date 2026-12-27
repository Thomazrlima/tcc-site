"""Current ESPN roster biographies; convert explicitly labelled inches/pounds only."""
from pathlib import Path
import json,urllib.request,concurrent.futures as cf,collections,datetime
R=Path(__file__).resolve().parents[1];codes={'BRA1':'bra.1','BRA2':'bra.2','ARG':'arg.1','CLPD':'chi.1','PER1':'per.1','MEX1':'mex.1','COL1':'col.1','ECU1':'ecu.1','BOL1':'bol.1','URU1':'uru.1'}
jobs={}
for l in open('/tmp/halftime-espn-brazil-rosters-2026.jsonl'):
 a=json.loads(l);jobs[(a['league'],str(a['espnClubId']))]=str(a['clubId'])
for cid,a in json.loads((R/'dist/current-club-catalog-2026.json').read_text())['clubs'].items():
 if a.get('teamId') and a['league'] in codes:jobs[(a['league'],str(a['teamId']))]=cid
p=Path('/tmp/halftime-espn-biometry-v75.jsonl');seen={}
if p.exists():
 for l in p.read_text().splitlines():
  try:a=json.loads(l);seen[(a['league'],a['teamId'])]=a
  except ValueError:pass
def fetch(job):
 (lg,tid),cid=job;u=f'https://site.api.espn.com/apis/site/v2/sports/soccer/{codes[lg]}/teams/{tid}/roster?season=2026'
 out={'league':lg,'teamId':tid,'clubId':cid,'source':u,'valid':False,'collectedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  req=urllib.request.Request(u,headers={'Accept':'application/json','User-Agent':'Halftime academic roster biometry'})
  with urllib.request.urlopen(req,timeout=18) as f:d=json.load(f)
  if d.get('season',{}).get('year')!=2026:raise ValueError('season mismatch')
  rows=[]
  for a in d.get('athletes',[]):
   height=a.get('height');weight=a.get('weight');ht=str(a.get('displayHeight',''));wt=str(a.get('displayWeight',''))
   # ESPN US display explicitly gives feet/inches or pounds; do not guess units.
   h=round(height*2.54) if isinstance(height,(int,float)) and 54<=height<=90 and "'" in ht and '"' in ht else None
   w=round(weight/2.20462262,1) if isinstance(weight,(int,float)) and 90<=weight<=300 and 'lb' in wt.lower() else None
   rows.append({'espnId':str(a['id']),'dob':(a.get('dateOfBirth') or '')[:10] or None,'heightCm':h,'weightKg':w,'citizenship':a.get('citizenship') or None,'heightSource':ht or None,'weightSource':wt or None})
  out.update(valid=True,athletes=rows)
 except Exception as e:out['error']=str(e)
 return out
pending=[(k,v) for k,v in jobs.items() if k not in seen]
print('teams',len(jobs),'pending',len(pending),flush=True)
with p.open('a') as f,cf.ThreadPoolExecutor(max_workers=4) as e:
 for i,a in enumerate(e.map(fetch,pending),1):
  seen[(a['league'],a['teamId'])]=a;f.write(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if i%30==0:print(i,'/',len(pending),sum(r['valid'] for r in seen.values()),flush=True)
print('done',collections.Counter((a['league'],a['valid']) for a in seen.values()),flush=True)
