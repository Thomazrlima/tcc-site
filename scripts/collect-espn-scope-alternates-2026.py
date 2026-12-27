"""Recover coherent ESPN regular-season observations for verified player identities where CBF differs.
No mixing minutes/goals/assists across providers; expose the separate source recorte.
"""
import json,collections,urllib.request,concurrent.futures as cf
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
records=json.loads((ROOT/'docs/official-cbf-espn-identity-2026.json').read_text())['records']
p=Path('/tmp/halftime-espn-alternate-2026.jsonl');cached=set()
if p.exists():
 for l in p.read_text().splitlines():
  try:r=json.loads(l);cached.add((r['league'],r['espnId']))
  except:pass
current=json.loads((ROOT/'dist/current-players-2026.json').read_text())['players'];coh={(sid.removeprefix('cbf:'),r['league']):r for r in current for sid in r['sourceIds']}
jobs={}
for r in records:
 k=r['league'],str(r['espnId']);a=coh.get((r['cbfId'],r['league']))
 if not r['conflict'] and not r['scopeMatched'] and a and len(a['clubIds'])==1 and k not in cached:jobs[k]=r
def run(r):
 lg=r['league'];eid=str(r['espnId']);u=f'https://sports.core.api.espn.com/v2/sports/soccer/leagues/bra.{lg[-1]}/seasons/2026/types/1/athletes/{eid}/statistics'
 v={'cbfId':r['cbfId'],'espnId':eid,'league':lg,'clubId':r['clubId'],'tmId':r.get('tmId'),'name':r['name'],'source':u,'rosterSource':r['espnSource'],'valid':False}
 try:
  req=urllib.request.Request(u,headers={'Accept':'application/json','User-Agent':'Halftime alternate scope reconciliation'})
  with urllib.request.urlopen(req,timeout=18) as f:d=json.load(f)
  s={m['name']:m.get('value')for c in d['splits']['categories']for m in c['stats']}
  a,g,m=s.get('appearances'),s.get('totalGoals'),s.get('minutes')
  roster=r['espnMetrics']
  if a!=roster.get('appearances')or g!=roster.get('totalGoals')or not isinstance(m,(float,int)) or not isinstance(a,(float,int))or not 0<a<=38 or not 0<m<=130*a or s.get('goalAssists')!=roster.get('goalAssists'):raise ValueError('ESPN core and roster scope mismatch')
  v.update(valid=True,games=a,goals=g,minutes=m,assists=s['goalAssists'],starts=s.get('starts'),shots=s.get('totalShots'),shotsOnTarget=s.get('shotsOnTarget'),yellows=s.get('yellowCards'),reds=s.get('redCards'),passes=s.get('totalPasses'),accuratePasses=s.get('accuratePasses'),touches=s.get('touches'),duelsWon=s.get('duelsWon'),recoveries=s.get('recoveries'),scope='ESPN Core regular season type 1; alternate observation; not CBF minutes',identityEvidence=r['identityEvidence'])
 except Exception as e:v['error']=str(e)
 return v
j=sorted(jobs.values(),key=lambda r:r['league']!='BRA2')
print('pending',len(j),flush=True)
with p.open('a') as f,cf.ThreadPoolExecutor(max_workers=4)as e:
 for i,r in enumerate(e.map(run,j),1):
  f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if i%20==0:print(i,'/',len(j),flush=True)
