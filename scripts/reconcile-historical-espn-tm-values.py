"""Historical ESPN roster-ID to Transfermarkt dated valuation graph.
Exact DOB + unique matching normalized name/recorded alias; verified existing IDs retained.
No join by name alone; collisions and conflicting dates quarantined. Values constrained 
to the season year, not last observed lifetime price. Data snapshot is pre-end 2025."""
import json,csv,gzip,collections,re,unicodedata,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];P=Path('/tmp/halftime-tm-historical')
def norm(s):return ' '.join(re.findall('[a-z0-9]+',unicodedata.normalize('NFKD',re.sub(r'\s*\(\d+\)$','',s or '')).encode('ascii','ignore').decode().lower()))
def names(*v):
 a=set()
 for z in v:
  n=norm(z)
  if n:
   a.add(n);p=n.split()
   if len(p)>2:a.add(p[0]+' '+p[-1])
 return {s for s in a if len(s.split())>=2}
tm=collections.defaultdict(lambda:collections.defaultdict(set))
with open(P/'player_profiles.csv')as f:
 for p in csv.DictReader(f):
  dob=p['date_of_birth'][:10]
  if dob:
   for n in names(p['player_name'],p['name_in_home_country']):tm[dob][n].add(p['player_id'])
with gzip.open('/tmp/tcc-scouting-data/players.csv.gz','rt')as f:
 for p in csv.DictReader(f):
  dob=p['date_of_birth'][:10]
  if dob:
   for n in names(p['name'],p['first_name']+' '+p['last_name']):tm[dob][n].add(p['player_id'])
rosters=[]
for suffix in ['','-brazil']:
 path=Path('/tmp/halftime-espn-historical-rosters'+suffix+'.jsonl')
 for l in path.read_text().splitlines():
  r=json.loads(l)
  if r.get('valid'):rosters.append(r)
namesBy=collections.defaultdict(set);dobBy=collections.defaultdict(set)
for r in rosters:
 for a in r.get('players',[]):
  id=a['id'];namesBy[id]|=names(a.get('name'),a.get('fullName'))
  if a.get('dob'):dobBy[id].add(a['dob'])
# Verified existing 2026 ID graph is strong evidence, historical conflicts still flagged.
known={}
with gzip.open('/tmp/halftime-player-identity-crosswalk-2026.json.gz','rt')as f:
 for a in json.load(f)['links']:
  if a['conflict']or not a.get('transfermarktId'):continue
  for eid in a['espnIds']:
   known[eid]=a['transfermarktId']
   if a.get('dateOfBirth'):dobBy[eid].add(a['dateOfBirth'])
proposals={};reasons=collections.Counter()
for eid,n in namesBy.items():
 dates=dobBy[eid]
 if len(dates)!=1:reasons['missing_or_conflicting_dob']+=1;continue
 if eid in known:proposals[eid]={'tmId':known[eid],'dob':next(iter(dates)),'evidence':'verified persistent CBF/TM/ESPN ID graph'};continue
 date=next(iter(dates));c=set()
 for alias in n:c|=tm[date].get(alias,set())
 if len(c)==1:proposals[eid]={'tmId':next(iter(c)),'dob':date,'evidence':'exact DOB + unique normalized official full name or alias in TM player snapshot'}
 else:reasons['no_unique_tm']+=1
bytm=collections.defaultdict(set)
for eid,r in proposals.items():bytm[r['tmId']].add(eid)
links={eid:r for eid,r in proposals.items()if len(bytm[r['tmId']])==1}
reasons['shared_tm_id']=len(proposals)-len(links)
pairs={(links[a['id']]['tmId'],str(r['year']))for r in rosters for a in r.get('players',[])if a['id']in links}
prices={};conflicts=set()
def put(k,dt,v,src):
 if k not in pairs:return
 try:v=float(v)
 except:return
 if v<=0:return
 if k in prices and prices[k]['date']==dt and prices[k]['value']!=v:conflicts.add(k)
 if k not in prices or prices[k]['date']<dt:prices[k]={'date':dt,'value':v,'source':src}
with open(P/'player_market_value.csv')as f:
 for r in csv.DictReader(f):
  dt=r['date_unix'];put((r['player_id'],dt[:4]),dt,r['value'],'Transfermarkt via salimt, October 2025 frozen')
with gzip.open('/tmp/tcc-scouting-data/player_valuations.csv.gz','rt')as f:
 for r in csv.DictReader(f):
  dt=r['date'][:10];put((r['player_id'],dt[:4]),dt,r['market_value_in_eur'],'Transfermarkt via dcaribou, July 2026 frozen')
for k in conflicts:prices.pop(k,None)
summary=collections.defaultdict(collections.Counter);results=[]
for r in rosters:
 s=summary[r['league'],r['year']];s['clubs']+=1
 for a in r.get('players',[]):
  id=a['id'];s['athleteClubRows']+=1
  if id not in links:continue
  l=links[id];s['linked']+=1;v=prices.get((l['tmId'],str(r['year'])))
  if v:s['priced']+=1
  results.append({'espnId':id,'tmId':l['tmId'],'league':r['league'],'year':r['year'],'espnTeamId':r['teamId'],'name':a.get('name'),'dob':l['dob'],'identityEvidence':l['evidence'],'valuation':v,'source':r['source']})
report=[{'league':lg,'year':y,**s}for (lg,y),s in sorted(summary.items())]
out={'identityLinks':len(links),'excluded':dict(reasons),'priceConflicts':len(conflicts),'coverage':report,'records':results,'source':'ESPN team-season roster and pinned Transfermarkt snapshots; date within the requested calendar year; no silent future or prior-year substitution.'}
path=Path('/tmp/halftime-historical-espn-tm-values.json')
path.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
(ROOT/'docs/historical-espn-tm-values-coverage-v63.json').write_text(json.dumps({k:v for k,v in out.items()if k!='records'},ensure_ascii=False,indent=2)+'\n')
tot=collections.Counter()
for s in summary.values():tot.update(s)
print('unique links',len(links),'total',dict(tot),'excluded',dict(reasons))
