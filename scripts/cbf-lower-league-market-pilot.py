"""C/D market identity pilot: official CBF full name/date of birth + frozen TM-derived records.
Snapshot value has no precise valuation date and must not be assigned to past seasons."""
import json,csv,gzip,re,html,urllib.request,concurrent.futures as cf,unicodedata,collections,datetime,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
tm=Path('/tmp/tcc-scouting-data/players.csv.gz')
def norm(x):return ' '.join(re.findall('[a-z0-9]+',unicodedata.normalize('NFD',x or '').encode('ascii','ignore').decode().lower()))
bydob=collections.defaultdict(list)
with gzip.open(tm,'rt') as f:
 for p in csv.DictReader(f):
  if p['date_of_birth']:bydob[p['date_of_birth'][:10]].append(p)
market=json.loads((ROOT/'dist/market_injury.json').read_text())['players']
def fetch(job):
 lg,p=job;sid=str(p[0]);u=f'https://www.cbf.com.br/futebol-brasileiro/atletas/campeonato-brasileiro/serie-{lg[-1].replace("3","c").replace("4","d")}/2026/{sid}'
 v={'league':lg,'cbfId':sid,'source':u,'name':p[1],'club':p[2],'minutes':p[3]}
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=12) as r:s=r.read(1000000).decode('utf8','ignore')
  match=re.search(r'<div class="styles_informations__[^"]+"><h1>([^<]+)</h1><h2>([^<]+)</h2>',s)
  if not match:raise ValueError('CBF profile not found')
  dob=re.search(r'<strong>Nascimento</strong><span>([^<]+)</span>',s)
  if not dob:raise ValueError('DOB absent')
  a,full=map(html.unescape,match.groups());dd=html.unescape(dob.group(1));date=datetime.datetime.strptime(dd,'%d/%m/%Y').strftime('%Y-%m-%d');v.update(alias=a,fullName=full,dob=date)
  names={norm(a),norm(full)}
  # exact name/full alias with same birth date; no substring or first-name-only match.
  candidates=[x for x in bydob.get(date,[]) if (norm(x['name']) in names or norm(x['first_name']+' '+x['last_name']) in names) and norm(x['name'])]
  if len(candidates)!=1:v['candidates']=len(candidates);return v
  x=candidates[0];tid=x['player_id'];v.update(tmId=tid,tmName=x['name'],tmProfile=x['url'],position=x['sub_position'],photo=x['image_url'],tmLastSeason=x['last_season'])
  dated=market.get(tid,{}).get('latestObserved')
  if dated and dated.get('date','').startswith('2026') and isinstance(dated.get('value'),(float,int)) and dated['value']>0:v.update(value=dated['value'],date=dated['date'],valuationType='dated',valueSource=dated.get('source'))
  elif x.get('market_value_in_eur') and x.get('last_season','') in ('2025','2026') and float(x['market_value_in_eur'])>0:v.update(value=int(float(x['market_value_in_eur'])),date='2026-07-06',valuationType='snapshot',valueSource='Transfermarkt/Dcaribou snapshot 2026-07-06; precise valuation date unknown')
 except Exception as e:v['error']=str(e)
 return v
jobs=[]
for lg,limit in [('BRA3',50),('BRA4',50)]:
 r=json.loads((ROOT/'dist'/f'latam-data/{lg}-2026.json').read_text());seen=set()
 for p in sorted(r,key=lambda x:x[3],reverse=True):
  if p[3]<900 or p[0] in seen:continue
  seen.add(p[0]);jobs.append((lg,p))
  if len(seen)>=limit:break
results=[];outfile=ROOT/'docs/cbf-lower-market-pilot.json'
with cf.ThreadPoolExecutor(max_workers=5) as e:
 for f in cf.as_completed([e.submit(fetch,j) for j in jobs]):
  r=f.result();results.append(r)
  outfile.write_text(json.dumps({'sourceSnapshot':'2026-07-06','sourceHash':hashlib.sha256(tm.read_bytes()).hexdigest(),'records':results,'scope':'Pilot top minutes, 50 Série C and 50 Série D; exact name/DOB identity; snapshot is not dated market evaluation.'},ensure_ascii=False,separators=(',',':'))+'\n')
  print(r['league'],r['cbfId'],r.get('tmId'),r.get('value'),r.get('valuationType'),r.get('error',''),flush=True)
print('matches',sum('tmId' in r for r in results),'prices',sum('value' in r for r in results),flush=True)
