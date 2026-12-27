"""Audit historical coverage by league/year, source response and phase.
Roster stats are observations, not a verified annual dataset; check stable athlete IDs and DOB."""
import json,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):
 if Path(p).exists():
  for l in Path(p).read_text().splitlines():
   try:yield json.loads(l)
   except:pass
idx={}
for suffix in ('','-brazil'):
 for r in read('/tmp/halftime-espn-historical-team-index'+suffix+'.jsonl'):
  if 'teamIds'in r:idx[r['league'],r['year']]=r
rosters={}
for suffix in ('','-brazil'):
 for r in read('/tmp/halftime-espn-historical-rosters'+suffix+'.jsonl'):
  k=r['league'],r['year'],r['teamId']
  if r.get('valid')or k not in rosters:rosters[k]=r
byId=collections.defaultdict(set);positions=collections.defaultdict(set);names=collections.defaultdict(set)
for r in rosters.values():
 if not r.get('valid'):continue
 for a in r.get('players',[]):
  id=a['id']
  if a.get('dob'):byId[id].add(a['dob'])
  if a.get('name'):names[id].add(a['name'])
  if a.get('position') and a['position'].get('abbreviation'):positions[id].add(a['position']['abbreviation'])
currentOfficial=json.loads((ROOT/'docs/official-cbf-espn-identity-2026.json').read_text())['records']
for r in currentOfficial:
 if not r['conflict'] and r.get('dob'):byId[str(r['espnId'])].add(r['dob'])
report=[]
for (lg,y),i in sorted(idx.items()):
 rr=[r for k,r in rosters.items()if k[:2]==(lg,y)];valid=[r for r in rr if r.get('valid')];a=[x for r in valid for x in r.get('players',[])]
 report.append({'league':lg,'year':y,'expectedClubs':len(i['teamIds']),'attemptedClubs':len(rr),'validYearClubs':len(valid),'nonemptyClubs':sum(bool(r.get('players'))for r in valid),'athleteClubRows':len(a),'athletes':len({x['id']for x in a}),'activeRows':sum((x['metrics'].get('appearances')or 0)>0 for x in a),'minutesRows':sum(x['metrics'].get('minutes') is not None for x in a),'assistsRows':sum(x['metrics'].get('goalAssists') is not None for x in a),'dobRows':sum(bool(x.get('dob'))for x in a),'phases':sorted({r.get('phase',{}).get('name','?')for r in valid}),'scope':'ESPN roster observation only; annual/phase scope not yet certified'})
conflicts=[{'espnId':k,'dobs':sorted(v),'names':sorted(names[k]),'positions':sorted(positions[k])}for k,v in byId.items()if len(v)>1]
out={'totalExpected':sum(r['expectedClubs']for r in report),'attempted':sum(r['attemptedClubs']for r in report),'validYear':sum(r['validYearClubs']for r in report),'nonempty':sum(r['nonemptyClubs']for r in report),'dobConflicts':len(conflicts),'coverage':report,'conflicts':conflicts}
(ROOT/'docs/espn-historical-census-v62.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print({k:v for k,v in out.items()if k not in ('coverage','conflicts')})
