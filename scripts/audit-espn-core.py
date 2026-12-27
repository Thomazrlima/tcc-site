"""Coverage sample; ESPN endpoints are undocumented. Preserve query and scope."""
import json, concurrent.futures as cf, datetime, urllib.request
from pathlib import Path
import runpy
a=runpy.run_path(str(Path(__file__).with_name('audit-espn-coverage.py')))
get=a['get'];base=a['BASE'];leagues=a['LEAGUES'];clubs=a['clubs']
CORE='https://sports.core.api.espn.com/v2/sports/soccer/leagues/'
def sample(league,team,name,year):
 url=base+league+'/teams/'+team+'/roster?season='+str(year)
 z=dict(league=league,team=team,name=name,requested=year,source=url)
 try:
  d=get(url);players=d.get('athletes',[]);z.update(actual=d.get('season',{}).get('year'),athletes=len(players),position=sum(bool(p.get('position')) for p in players),dob=sum(bool(p.get('dateOfBirth')) for p in players))
  def flat(p):return {s['name']:s.get('value') for c in p.get('statistics',{}).get('splits',{}).get('categories',[]) for s in c.get('stats',[])}
  p=[(x,flat(x)) for x in players]
  z['rosterCoverage']={k:sum(s.get(k) is not None for _,s in p) for k in ['appearances','goalAssists','totalGoals','totalShots','minutes','saves']}
  selected=next(((x,s) for x,s in p if s.get('appearances',0)>=5 and x.get('position',{}).get('abbreviation')!='G'),None)
  if selected and z['actual']==year:
   x,s=selected; z['samplePlayer']=x['displayName'];z['espnId']=x['id']
   coreurl=CORE+league+'/seasons/'+str(year)+'/types/1/athletes/'+x['id']+'/statistics'
   z['coreSource']=coreurl
   try:
    r=get(coreurl);z['coreRef']=r.get('$ref');stats={s['name']:s.get('value') for c in r.get('splits',{}).get('categories',[]) for s in c.get('stats',[])};z['coreFields']=[k for k,v in stats.items() if v is not None];z['coreSample']={k:stats.get(k) for k in ['appearances','minutes','starts','goalAssists','totalGoals','totalShots','totalPasses','accuratePasses','touches','duelsWon','recoveries','progressiveCarries','saves','shotsFaced','cleanSheet']}
   except Exception as e:z['coreError']=str(e)
 except Exception as e:z['error']=str(e)
 return z
out=Path('docs/espn-core-audit.json')
data={'collectedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'leagueEndpoints':[],'samples':[]}
def save():out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
with cf.ThreadPoolExecutor(max_workers=6) as ex:
 for r in ex.map(clubs,leagues):data['leagueEndpoints'].append(r);save()
 print('COMPETITIONS',[(r['league'],r['clubs']) for r in data['leagueEndpoints']],flush=True)
 jobs=[]
 for r in data['leagueEndpoints']:
  for t in r['sample']:
   jobs.append((r['league'],t['id'],t['name'],2026))
   jobs.append((r['league'],t['id'],t['name'],2020))
 jobs+= [('bra.1' if y in (2020,2021,2025) else 'bra.2','7635','Sport',y) for y in range(2020,2027)]
 jobs += [('bra.1','819','Flamengo',y) for y in [2005,2010,2015,2018,2019,2023,2026]]
 futures={ex.submit(sample,*j):j for j in jobs}
 for f in cf.as_completed(futures):
  z=f.result();data['samples'].append(z);save();print(z['league'],z['name'],z['requested'],z.get('athletes'),z.get('rosterCoverage',{}).get('goalAssists'),z.get('coreSample',{}).get('minutes'),z.get('error',z.get('coreError','')),flush=True)
