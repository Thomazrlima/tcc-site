"""Extend July 2026 Transfermarkt-derived snapshot by exact ID, never infer absent price.
Source: https://github.com/dcaribou/transfermarkt-datasets/discussions/383
Read public source stream; preserve actual observation dates and audit scope.
"""
import csv,gzip,io,json,urllib.request,collections,unicodedata,re,datetime
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'dist'
P=Path('/tmp/tcc-scouting-data/players.csv.gz')
URL='https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/player_valuations.csv.gz'
def read(p):return json.loads(p.read_text())
def norm(x):return ' '.join(re.findall(r'[a-z0-9]+',unicodedata.normalize('NFKD',x or '').encode('ascii','ignore').decode().lower()))
cohort=read(D/'current-players-2026.json')['players'];ident=read(D/'identity-2026.json')
ids=set(r['id'] for r in cohort if r['id'].isdigit()); table={}
with gzip.open(P,'rt',encoding='utf8') as f:
 for row in csv.DictReader(f):
  table[row['player_id']]=row
index=collections.defaultdict(list)
for key,p in table.items():
 name=norm(p['name']);dob=(p['date_of_birth'] or '')[:10]
 if name and dob and len(name.split())>=2:index[(name,dob)].append(key)
links={}; ambiguous=0
for row in cohort:
 if not row['id'].startswith('cbf:'):continue
 sids=[x.removeprefix('cbf:') for x in row['sourceIds']];matches=set()
 for sid in sids:
  off=ident['officialProfiles'].get(sid,{})
  if off.get('dobConflict'):continue
  dob=off.get('dob')
  if not dob:continue
  for name in [off.get('fullName'),off.get('alias')]:
   v=index.get((norm(name),dob),[])
   if len(v)==1:matches.add(v[0])
 if len(matches)==1:
  key=next(iter(matches));links[row['id']]=key;ids.add(key)
 elif matches:ambiguous+=1
print('existing TM IDs',len(ids)-len(set(links.values())),'new exact name DOB links',len(links),'ambiguous',ambiguous,flush=True)
latest={};n=0
with urllib.request.urlopen(urllib.request.Request(URL,headers={'User-Agent':'Halftime academic research'}),timeout=40) as res:
 with gzip.GzipFile(fileobj=res) as g:
  for v in csv.DictReader(io.TextIOWrapper(g,encoding='utf8')):
   n+=1;id=v['player_id'];dt=v['date'][:10]
   if id not in ids or not dt.startswith('2026'):continue
   try:price=int(float(v['market_value_in_eur']))
   except (ValueError,TypeError):continue
   if price<=0:continue
   if id not in latest or dt>latest[id]['date']:latest[id]={'value':price,'date':dt,'source':'Transfermarkt via dcaribou frozen 2026-07-06','clubId':v.get('current_club_id'),'sourceUrl':URL}
out=[];adds=collections.Counter();total=collections.Counter();old=collections.Counter()
for r in cohort:
 total[r['league']]+=1
 if r['value']:old[r['league']]+=1
 id=links.get(r['id'],r['id']);p=latest.get(id)
 if p and (not r['marketReference'] or p['date']>r['marketReference']['date']):
  if not r['marketReference']:adds[r['league']]+=1
  out.append({'currentId':r['id'],'tmId':id,'league':r['league'],'name':r['name'],'previous':r['marketReference'],'observed':p,'identity':'existing Transfermarkt ID' if id==r['id'] else 'exact normalized CBF full name + date of birth'})
report={'source':URL,'snapshot':'2026-07-06; values retain actual dates','rowsScanned':n,'exactNewLinks':links,'ambiguous':ambiguous,'total':dict(total),'before':dict(old),'newPrice':dict(adds),'updates':out,'note':'No missing fill or cross-season substitution; this is a partial frozen snapshot, not December live market.'}
(D.parent/'docs/dcaribou-2026-market-enrichment.json').write_text(json.dumps(report,ensure_ascii=False,separators=(',',':'))+'\n')
print({k:report[k] for k in ['rowsScanned','ambiguous','total','before','newPrice']},'updates',len(out),flush=True)
