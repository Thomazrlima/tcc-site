"""Small, reproducible coverage audit of ESPN public site JSON; no bulk replication.
Results are observations, not league-wide completeness. Missing never becomes zero."""
import concurrent.futures as cf, json, urllib.request, datetime, sys
from pathlib import Path
BASE='https://site.api.espn.com/apis/site/v2/sports/soccer/'
LEAGUES=['bra.1','bra.2','bra.3','bra.4','arg.1','arg.2','chi.1','chi.2','per.1','per.2','col.1','col.2','uru.1','uru.2','ecu.1','ecu.2','bol.1','par.1','ven.1','mex.1','mex.2']
def get(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'Halftime research coverage audit'}),timeout=15) as r:return json.load(r)
def clubs(league):
 url=BASE+league+'/teams'
 try:
  d=get(url);ts=d['sports'][0]['leagues'][0].get('teams',[])
  return dict(league=league,source=url,clubs=len(ts),sample=[{'id':x['team']['id'],'name':x['team']['displayName']} for x in ts[:1]])
 except Exception as e:return dict(league=league,source=url,error=str(e),clubs=None,sample=[])
def roster(args):
 league,team,name,year=args;url=BASE+league+'/teams/'+team+'/roster?season='+str(year)
 try:
  d=get(url);a=d.get('athletes',[]);actual=d.get('season',{}).get('year')
  s=[{x['name']:x.get('value') for c in p.get('statistics',{}).get('splits',{}).get('categories',[]) for x in c.get('stats',[])} for p in a]
  cov={k:sum(p.get(k) is not None for p in s) for k in ['appearances','totalGoals','goalAssists','minutesPlayed','totalShots','shotsOnTarget','saves','shotsFaced','foulsCommitted','yellowCards']}
  return dict(league=league,team=team,name=name,requested=year,actual=actual,stage=d.get('season',{}).get('name'),athletes=len(a),position=sum(bool(p.get('position')) for p in a),dob=sum(bool(p.get('dateOfBirth')) for p in a),coverage=cov,source=url,valid=actual==year and bool(a))
 except Exception as e:return dict(league=league,team=team,name=name,requested=year,error=str(e),source=url,valid=False)
def run():
 with cf.ThreadPoolExecutor(max_workers=5) as e: leagues=list(e.map(clubs,LEAGUES))
 print('TEAM ENDPOINTS',[(x['league'],x['clubs']) for x in leagues],flush=True)
 jobs=[]
 for r in leagues:
  for t in r['sample']:
   for y in (2020,2023,2026):jobs.append((r['league'],t['id'],t['name'],y))
 jobs += [('bra.1' if y in [2020,2021,2025] else 'bra.2','7635','Sport',y) for y in range(2020,2027)]
 # Historical boundary probe for long-established club; league membership is checked by response.
 jobs += [('bra.1','819','Flamengo',y) for y in (2005,2010,2015,2018,2019,2020,2026)]
 with cf.ThreadPoolExecutor(max_workers=5) as e:
  rows=[]
  for x in e.map(roster,jobs):
   rows.append(x);print(x['league'],x['name'],x['requested'],x.get('actual'),x.get('athletes'),x.get('coverage',{}).get('goalAssists'),x.get('error',''),flush=True)
 out={'collectedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'leagueEndpoints':leagues,'rosterSamples':rows,'note':'One club per league, three sampled seasons plus Sport / Flamengo; not league-wide coverage. No missing value imputation.'}
 Path(sys.argv[1] if len(sys.argv)>1 else 'docs/espn-coverage-audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':run()
