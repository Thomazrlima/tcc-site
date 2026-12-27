"""Collect season team metrics from ESPN for BRA A/B, strict scope validation.
No raw response persistence; retain aggregate fields, date, endpoint, and exclusions."""
from pathlib import Path
import json, concurrent.futures as cf, urllib.request, datetime, runpy
ROOT=Path(__file__).resolve().parents[1]
# Explicit club crosswalk verified through ESPN team lists and CBF club names.
A={'2462':'3445','210':'6273','537':'6086','609':'2022','585':'2026','614':'819','199':'874','10010':'9967','3876':'9169','978':'3454','330':'7632','1023':'2029','6600':'1936','679':'3458','776':'3456','8793':'6079','2125':'3457','10997':'4936','17776':'9318','221':'2674'}
B={'9030':'10281','10870':'6272','37474':'18127','1693':'17333','64918':'20851','1134':'3459','27214':'18187','15172':'10357','2029':'9969','16439':'11268','3197':'3395','2863':'6154','2035':'9966','10492':'6270','2646':'7633','7178':'9971','28022':'17313','8718':'7635','5677':'9973','11449':'9970'}
BASE='https://sports.core.api.espn.com/v2/sports/soccer/leagues/'
def f(j):
 lg,club,eid=j;url=BASE+'bra.'+lg[-1]+'/seasons/2026/types/1/teams/'+eid+'/statistics'
 try:
  d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':'application/json'}),timeout=15))
  x={s['name']:s.get('value') for c in d['splits']['categories'] for s in c['stats']}
  n=x.get('appearances')
  fields=['possessionPct','totalShots','shotsFaced','totalGoals','accuratePasses','totalPasses']
  if not isinstance(n,(int,float)) or n!=38 or not all(isinstance(x.get(k),(int,float)) for k in fields) or not (15<=x['possessionPct']<=85 and x['totalShots']>0 and x['shotsFaced']>0 and x['totalPasses']>0 and 0<=x['accuratePasses']<=x['totalPasses']):raise ValueError('escopo/denominador inválido: appearances='+str(n))
  raw={'possession':x['possessionPct'],'shots':x['totalShots']/n,'shotsAgainst':x['shotsFaced']/n,'finishing':100*x['totalGoals']/x['totalShots'],'passAccuracy':100*x['accuratePasses']/x['totalPasses'],'goalsFor':x['totalGoals']/n,'goalsAgainst':x['goalsConceded']/n if x.get('goalsConceded') is not None else None,'shotsOn':x['shotsOnTarget']/n if x.get('shotsOnTarget') is not None else None,'shotAccuracy':100*x['shotsOnTarget']/x['totalShots'] if x.get('shotsOnTarget') is not None else None}
  for name,k in [('passes','totalPasses'),('recoveries','recoveries'),('duelsWon','duelsWon'),('interceptions','interceptions'),('tackles','effectiveTackles'),('crosses','totalCrosses'),('longBalls','totalLongBalls'),('bigChances','bigChanceCreated')]:
   raw[name]=x[k]/n if isinstance(x.get(k),(int,float)) else None
  return {'clubId':club,'league':lg,'season':2026,'matches':int(n),'raw':raw,'source':'ESPN Core','sourceUrl':url,'period':['2026-01-01','2026-12-26'],'formations':{},'formationMatches':0,'scope':'Regular season · 38 games','sourceRef':d.get('$ref')}
 except Exception as e:return {'clubId':club,'league':lg,'sourceUrl':url,'error':str(e)}
jobs=[('BRA1',k,v) for k,v in A.items()]+[('BRA2',k,v) for k,v in B.items()]
observations=[]
with cf.ThreadPoolExecutor(max_workers=5) as ex:
 for future in cf.as_completed([ex.submit(f,j) for j in jobs]):
  v=future.result();observations.append(v);print(v['clubId'],v['league'],v.get('matches'),v.get('error',''),flush=True)
  (ROOT/'docs/espn-team-style-audit-2026.json').write_text(json.dumps({'collectedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'results':observations},ensure_ascii=False,indent=2)+'\n')
ok=[p for p in observations if 'raw' in p];out={}
for g in ('BRA1','BRA2'):
 peers=[p for p in ok if p['league']==g]
 for p in peers:
  metrics={}
  for k,v in p['raw'].items():
   values=[q['raw'][k] for q in peers if q['raw'].get(k) is not None]
   if v is None or len(values)<16: pct=None
   else:pct=100*(sum(x<v for x in values)+.5*sum(x==v for x in values))/len(values)
   metrics[k]={'value':round(v,3) if v is not None else None,'n':p['matches'],'percentile':round(pct,2) if pct is not None else None,'peers':len(values)}
  out[p['clubId']+'|2026|'+g]={k:v for k,v in p.items() if k!='raw'}|{'metrics':metrics}
(ROOT/'dist/espn-team-style-2026.json').write_text(json.dumps({'profiles':out,'source':'ESPN Core; 38-game regular season only. Percentiles within competition; metrics normalized per game; no manufactured values.'},ensure_ascii=False,separators=(',',':'))+'\n')
print('accepted',len(out),flush=True)
