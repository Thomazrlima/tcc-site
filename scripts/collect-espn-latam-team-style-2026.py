"""Capture team style in explicitly identified regular phase(s).
Do not treat missing phases as annual totals, exclude playoffs and never mix league peers."""
import json,collections,urllib.request,concurrent.futures as cf,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
catalog=json.loads((ROOT/'dist/current-club-catalog-2026.json').read_text())['clubs']
spec={'ARG':('arg.1',['1','6'],'Apertura + Clausura regulares'),
      'PER1':('per.1',['1','2'],'Apertura + Clausura regulares'),
      'MEX1':('mex.1',['1','5'],'Apertura + Clausura regulares na edição ESPN 2026'),
      'CLPD':('chi.1',['1'],'Fase regular 2026'),
      'COL1':('col.1',['1'],'Apertura regular; escopo parcial'),
      'ECU1':('ecu.1',['1'],'Primeira fase; escopo parcial')}
out=Path('/tmp/halftime-espn-latam-team-style-2026.jsonl');seen=set()
if out.exists():
 for line in out.read_text().splitlines():
  try:r=json.loads(line);seen.add(r['clubId'])
  except:pass
def phase(code,tid,p):
 u=f'https://sports.core.api.espn.com/v2/sports/soccer/leagues/{code}/seasons/2026/types/{p}/teams/{tid}/statistics'
 try:
  req=urllib.request.Request(u,headers={'Accept':'application/json','User-Agent':'Halftime team style research'})
  with urllib.request.urlopen(req,timeout=18) as f:d=json.load(f)
  s={x['name']:x.get('value')for c in d.get('splits',{}).get('categories',[]) for x in c.get('stats',[])}
  n=s.get('appearances');metrics=['possessionPct','totalShots','shotsFaced','totalGoals','accuratePasses','totalPasses']
  if not isinstance(n,(int,float)) or not 8<=n<=50 or not all(isinstance(s.get(k),(int,float)) for k in metrics) or not 15<=s['possessionPct']<=85 or not s['totalShots']>0 or not s['shotsFaced']>0 or not s['totalPasses']>0 or not 0<=s['accuratePasses']<=s['totalPasses']:raise ValueError('insufficient metrics or phase scope')
  return {'phase':p,'source':u,'valid':True,'stats':s}
 except Exception as e:return {'phase':p,'source':u,'valid':False,'error':str(e)}
def run(item):
 cid,c=item;lg=c['league'];code,ph,scope=spec[lg]
 phases=[phase(code,c['teamId'],p)for p in ph]
 r={'clubId':cid,'league':lg,'season':2026,'source':'ESPN Core','scope':scope,'phases':phases,'teamId':c['teamId']}
 if not all(p['valid']for p in phases):return r
 s=[p['stats'] for p in phases];n=sum(x['appearances']for x in s)
 def total(k):return sum(x[k]for x in s)if all(isinstance(x.get(k),(int,float))for x in s)else None
 def per(k):v=total(k);return v/n if v is not None else None
 r['matches']=n;r['raw']={'possession':sum(x['possessionPct']*x['appearances']for x in s)/n,'shots':per('totalShots'),'shotsAgainst':per('shotsFaced'),'finishing':100*total('totalGoals')/total('totalShots'),'passAccuracy':100*total('accuratePasses')/total('totalPasses'),'goalsFor':per('totalGoals'),'goalsAgainst':per('goalsConceded')}
 for name,key in [('passes','totalPasses'),('recoveries','recoveries'),('duelsWon','duelsWon'),('interceptions','interceptions'),('tackles','effectiveTackles'),('crosses','totalCrosses'),('longBalls','totalLongBalls'),('bigChances','bigChanceCreated')]:r['raw'][name]=per(key)
 return r
jobs=[(cid,c)for cid,c in catalog.items()if c['league']in spec and cid not in seen]
# Boca and fellow ARG peers first; percentile only after full peer set is available.
jobs.sort(key=lambda j:(j[1]['league']!='ARG', j[0]!='189',j[1]['league']))
with out.open('a') as f,cf.ThreadPoolExecutor(max_workers=5)as e:
 for i,r in enumerate(e.map(run,jobs),1):
  f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if i%10==0:print(i,'/',len(jobs),flush=True)
