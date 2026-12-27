"""Use the V72 verified event-clock reconstruction, but audit complete schedule census too."""
from pathlib import Path
import json,collections,sys
R=Path(__file__).resolve().parents[1];Y=int(sys.argv[1]) if len(sys.argv)>1 else 2025;P=Path('/tmp')
def read(p):
 if p.exists():
  for l in p.read_text().splitlines():
   try:yield json.loads(l)
   except ValueError:pass
src=(R/'scripts/audit-espn-historical-match-minutes.py').read_text()
ns={'collections':collections,'json':json,'re':__import__('re')}
exec('def minute(e):'+src.split('def minute(e):',1)[1].split('rows=[];audit=',1)[0],ns)
reconstruct=ns['reconstruct'];scheduleBy={}
for a in read(P/f'halftime-historical-v77-schedule-{Y}.jsonl'):
 k=a['league'],a['providerSeason'],a['teamId']
 if k not in scheduleBy or 'events' in a or 'events' not in scheduleBy[k]:scheduleBy[k]=a
schedules=list(scheduleBy.values());events={(a['league'],a['id']):a for a in read(P/f'halftime-historical-v77-matches-{Y}.jsonl')}
for extra in P.glob(f'halftime-historical-v77-matches-{Y}-*-extra.jsonl'):
 for a in read(extra):events.setdefault((a['league'],a['id']),a)
expected={};teamCount=collections.defaultdict(collections.Counter)
for a in schedules:
 c=teamCount[a['league']];c['schedules_read']+=1;c['schedules_valid']+='events' in a
 for x in a.get('events',[]):expected[x['league'],x['id']]=x
clubExpected=collections.Counter();clubValid=collections.Counter();audit=collections.defaultdict(collections.Counter);rows=[]
for (lg,e),a in expected.items():
 for t in a['teams']:clubExpected[lg,t]+=1
for (lg,e),a in events.items():
 try:
  if (lg,e)not in expected:raise ValueError('event not in season schedule')
  obs=reconstruct(a)
  rows.extend({**x,'league':lg,'year':Y,'eventId':e}for x in obs)
  audit[lg]['valid']+=1
  if all(x['goalEvents'] is not None for x in obs):audit[lg]['goals_reconciled']+=1
  if all(x['stats'].get('goalAssists') is not None for x in obs if x['games']>0):audit[lg]['assists_complete']+=1
  for t in a['teams']:clubValid[lg,t]+=1
 except Exception as e:audit[lg][str(e)]+=1
expectedJobs=collections.Counter()
for x in read(P/'halftime-espn-historical-team-index.jsonl'):
 if x['league'] in teamCount and (x['year']==Y or x['league']=='MEX1' and x['year']==Y-1):expectedJobs[x['league']]+=len(set(x['teamIds']))
summary=[]
for lg,c in sorted(teamCount.items()):
 n=sum(k[0]==lg for k in expected);valid=audit[lg]['valid'];m={**c,'fixturesExpected':n,'fixturesRead':sum(k[0]==lg for k in events),'audit':dict(audit[lg]),'clubs':[{'teamId':t,'expected':q,'valid':clubValid[lg,t]}for(l,t),q in clubExpected.items()if l==lg],'year':Y,'league':lg,'schedules_expected':expectedJobs[lg],'scheduleCensusComplete':c['schedules_read']==c['schedules_valid']==expectedJobs[lg],'validPct':round(100*valid/n,2)if n else None}
 summary.append(m);print(lg,Y,m['fixturesExpected'],m['fixturesRead'],m['validPct'],m['audit'],flush=True)
out={'summary':summary,'rows':rows,'method':'Calendar year, verified ESPN season schedule and match-level substitutes/discipline; minutes clipped to regulation. Goals validated against scoreboard, assists retained only where observed. Never extrapolate missing events or equate partial scope with full season.'}
(P/f'halftime-historical-v77-audit-{Y}.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
(R/'docs'/f'historical-season-v77-audit-{Y}.json').write_text(json.dumps({'summary':summary,'method':out['method']},ensure_ascii=False,indent=2)+'\n')
