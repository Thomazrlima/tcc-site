"""Publish only previously empty competition/year views using ESPN roster observations and
TM observed phases in missing team-year gaps. Existing nonempty derived historical views
are left intact until equivalent evidence is validated. Price must be dated in the same year.
"""
import json,collections,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist/latam-data';p=D/'index.json';idx=json.loads(p.read_text())
valuations=json.load(open('/tmp/halftime-historical-espn-tm-values.json'))
v={(a['league'],a['year'],a['espnTeamId'],a['espnId']):a for a in valuations['records']}
rescue=json.loads((ROOT/'docs/tm-historical-gap-rescue-v63.json').read_text())['rows']
rosters=[]
for s in ['','-brazil']:
 for l in Path('/tmp/halftime-espn-historical-rosters'+s+'.jsonl').read_text().splitlines():
  a=json.loads(l)
  if a.get('valid'):rosters.append(a)
by=collections.defaultdict(list)
for a in rosters:
 lg,y=a['league'],a['year']
 for r in a.get('players',[]):
  k=lg,y,a['teamId'],r['id'];obs=v.get(k,{});price=obs.get('valuation')or {};s=r.get('metrics',{});p0=r.get('position')or {};macro=p0.get('abbreviation')
  # The returned ESPN phase may be final or partial. Do not pretend annual totals.
  by[lg,y].append(['espn:'+r['id'],r['name'],a['team'],None,s.get('appearances'),None,s.get('totalGoals'),s.get('goalAssists'),macro if macro in ['D','M','F','G'] else None,None,None,None,None,price.get('value'),price.get('date'),None,obs.get('tmId'),None,r.get('dob'),'ESPN · '+a.get('phase',{}).get('name','recorte de elenco')])
for a in rescue:
 for r in a.get('players',[]):
  person=r.get('profile')or {};name=re.sub(r'\s*\(\d+\)$','',person.get('player_name')or '')
  if not name:continue
  phases=r['phases'];price=r.get('market')or {};role=(person.get('position')or '').lower();macro='G' if role.startswith('goalkeeper')else 'D'if role.startswith(('defence','defense'))else 'M'if role.startswith('midfield')else 'F'if role.startswith('attack')else None
  def total(k):
   vals=[p[k]for p in phases]
   return sum(vals)if all(isinstance(v,(int,float))for v in vals)and len({p['competition']for p in phases})==len(phases) else None
  by[a['league'],a['year']].append([r['tmId'],name,a['team'],total('minutes'),total('games'),None,total('goals'),total('assists'),macro,None,None,None,person.get('player_image_url')or None,price.get('value'),price.get('date'),None,r['tmId'],None,person.get('date_of_birth'),'Transfermarkt · fases observadas: '+', '.join(p['competitionName']for p in phases)])
summary=[]
for c in idx['coverage']:
 if c.get('rows',0)>0 and c.get('source')!='ESPN+TM':continue
 lg,y=c['league'],c['year'];rs=by.get((lg,y),[])
 if not rs:continue
 file=f'{lg}-{y}-historical-partial.json';(D/file).write_text(json.dumps(rs,ensure_ascii=False,separators=(',',':'))+'\n')
 c.update(source='ESPN+TM',file=file,rows=len(rs),players=len({r[0]for r in rs}),minutesObserved=sum(r[3]is not None for r in rs),gamesObserved=sum(r[4]is not None for r in rs),marketObserved=sum(r[13]is not None for r in rs),min900=sum((r[3]or 0)>=900 for r in rs),scope='Elencos e fases históricas observadas; amostra parcial; não total anual',rankingValidated=False)
 summary.append({'league':lg,'year':y,'rows':c['rows'],'prices':c['marketObserved'],'minutes':c['minutesObserved']})
p.write_text(json.dumps(idx,ensure_ascii=False,separators=(',',':'))+'\n')
(ROOT/'docs/historical-gap-fallbacks-v63.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary)
