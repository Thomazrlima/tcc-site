"""Apply unique CBF/TM ID discoveries and actual dated TM valuations, not snapshot prices."""
import hashlib,gzip,csv,json,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist'
source=Path('/tmp/tcc-scouting-data/player_valuations.csv.gz')
assert hashlib.sha256(source.read_bytes()).hexdigest()=='608e32e5ad2231074f3505c469ad727be66d7e6efda6af918afd85379439631d'
f=Path('/tmp/halftime-new-tm-identity-2026.json')
rows=json.loads(f.read_text());p=D/'identity-2026.json';ids=json.loads(p.read_text());links=ids['links'];off=ids['officialProfiles']
for r in rows:
 cbf=r['cbfId'];l=links.setdefault(cbf,{})
 if l.get('tm') and str(l['tm'])!=r['tmId']:raise ValueError('TM collision')
 l.update(tm=r['tmId'],dateOfBirth=r['dob']);l['identitySources']=list(dict.fromkeys([*(l.get('identitySources')or []),r['cbfSource'],r['tmProfile'],'Hash-pinned TM identity snapshot; exact name and DOB']))
lookup={x['tmId'] for x in rows};latest={}
with gzip.open(source,'rt') as f:
 for row in csv.DictReader(f):
  tid=row['player_id'];date=row['date'][:10]
  if tid not in lookup or not date.startswith('2026'):continue
  try:price=int(float(row['market_value_in_eur']))
  except:continue
  if price<=0:continue
  if tid not in latest or date>latest[tid]['date']:latest[tid]={'value':price,'date':date,'source':'Transfermarkt via dcaribou dated valuation, frozen 2026-07-06','sourceUrl':'https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/player_valuations.csv.gz','clubId':row.get('current_club_id')}
marketfile=ROOT/'docs/dcaribou-2026-market-enrichment.json';old=json.loads(marketfile.read_text());old['updates']+=[{'currentId':tid,'tmId':tid,'league':r['league'],'name':r['name'],'observed':latest[tid],'identity':'unique CBF DOB + exact name and Transfermarkt ID'} for r in rows for tid in [r['tmId']] if tid in latest];marketfile.write_text(json.dumps(old,ensure_ascii=False,separators=(',',':'))+'\n')
p.write_text(json.dumps(ids,ensure_ascii=False,separators=(',',':'))+'\n')
q=D/'espn-observations-2026-verified.json';ob=json.loads(q.read_text());mapping={r['cbfId']:r['tmId']for r in rows};n=0
for key,v in list(ob.items()):
 tid=mapping.get(str(v['cbfId']))
 if not tid:continue
 new=key.rsplit('|',1)[0]+'|'+tid
 if new!=key:
  if new in ob and str(ob[new]['cbfId'])!=str(v['cbfId']):raise ValueError('observation key collision')
  ob[new]={**v,**ob.get(new,{}),'tmId':tid};del ob[key];n+=1
q.write_text(json.dumps(ob,ensure_ascii=False,separators=(',',':'))+'\n')
(ROOT/'docs/cbf-tm-identity-v59.json').write_text(json.dumps({'identities':rows,'datedValues':latest,'rekeyed':n},ensure_ascii=False,separators=(',',':'))+'\n')
print('new IDs',len(rows),'dated prices',len(latest),'previous ESPN rows rekeyed',n)
