"""Resolve official CBF ID to Transfermarkt ID from a hash-pinned TM-derived identity snapshot.
No snapshot market value, match statistics or current club are copied; use for ID discovery only.
Reject collisions and ambiguous candidates; keep source provenance."""
import hashlib,gzip,csv,json,collections,unicodedata,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist'
tm=Path('/tmp/tcc-scouting-data/players.csv.gz')
assert hashlib.sha256(tm.read_bytes()).hexdigest()=='d22e407981d5b51a79bf8ff59835729f3526f7dc3495a6d8ed2f852ed2e86403'
def norm(n):return ' '.join(re.findall('[a-z0-9]+',unicodedata.normalize('NFKD',n or '').encode('ascii','ignore').decode().lower()))
def aliases(*v):
 a=set()
 for x in v:
  n=norm(x)
  if n:
   a.add(n);parts=n.split()
   if len(parts)>2:a.add(parts[0]+' '+parts[-1])
 return a
bydob=collections.defaultdict(list)
with gzip.open(tm,'rt') as f:
 for r in csv.DictReader(f):
  if r.get('date_of_birth'):bydob[r['date_of_birth'][:10]].append(r)
p=D/'identity-2026.json';ids=json.loads(p.read_text());links=ids['links'];official=ids['officialProfiles'];candidates=[]
for line in Path('/tmp/halftime-cbf-profiles-2026.jsonl').read_text().splitlines():
 try:r=json.loads(line)
 except:continue
 cbf=r['cbfId']
 if not r.get('dob')or official.get(cbf,{}).get('dobConflict') or links.get(cbf,{}).get('tm'):continue
 a=aliases(r['alias'],r['fullName'],r['name'])
 found=[x for x in bydob[r['dob']] if aliases(x['name'],x['first_name']+' '+x['last_name'])&a]
 if len(found)==1:
  x=found[0];candidates.append({'cbfId':cbf,'tmId':x['player_id'],'name':x['name'],'dob':r['dob'],'league':r['league'],'cbfSource':r['source'],'tmProfile':x['url'],'sourceSnapshotSha256':'d22e407981d5b51a79bf8ff59835729f3526f7dc3495a6d8ed2f852ed2e86403','identityEvidence':'exact DOB and unique name/official alias in TM identity registry'})
bytm=collections.defaultdict(set)
for cbf,l in links.items():
 if l.get('tm'):bytm[str(l['tm'])].add(cbf)
for x in candidates:bytm[x['tmId']].add(x['cbfId'])
final=[x for x in candidates if len(bytm[x['tmId']])==1]
print('candidate unique',len(candidates),'safe',len(final),collections.Counter(x['league'] for x in final))
Path('/tmp/halftime-new-tm-identity-2026.json').write_text(json.dumps(final,ensure_ascii=False,separators=(',',':')))
