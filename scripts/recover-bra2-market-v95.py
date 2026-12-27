import argparse,csv,gzip,json,re,unicodedata,collections,datetime,pathlib
p=argparse.ArgumentParser();p.add_argument('--root',required=True,type=pathlib.Path);p.add_argument('--sources',type=pathlib.Path,default=pathlib.Path('/tmp'));p.add_argument('--output',required=True,type=pathlib.Path);a=p.parse_args();D=a.root/'dist';S=a.sources
def norm(x):return ' '.join(re.findall('[a-z0-9]+',unicodedata.normalize('NFKD',re.sub(r'\s*\(\d+\)\s*$','',str(x or ''))).encode('ascii','ignore').decode().lower()))
def toks(x):return [v for v in norm(x).split() if len(v)>=3 and v not in ('dos','das','junior','neto','filho')]
def read(p):return json.load(open(p))
ids=read(D/'identity-2026.json');idx=read(D/'market-asof-history.json')['players']
r=read(D/'latam-data/BRA2-2026.json');orig=read(D/'current-players-2026.json')['players']
clubs={str(s).removeprefix('cbf:'):x['clubIds'][0] for x in orig if x['league']=='BRA2' and len(x['clubIds'])==1 for s in x['sourceIds'] if s.startswith('cbf:')}
# Club mapping is corroborated by existing roster source IDs and CBF club affiliation, not inferred finance field.
byclub=collections.defaultdict(collections.Counter)
for x in r:
 if str(x[0]) in clubs:byclub[x[2]][clubs[str(x[0])]]+=1
clubids={k:c.most_common(1)[0][0] for k,c in byclub.items() if len(c)==1}
espn={}
for line in open(S/'halftime-espn-brazil-rosters-2026.jsonl'):
 p=json.loads(line)
 if p['league']=='BRA2':espn[p['clubId']]=p
tm=collections.defaultdict(lambda:{'dob':set(),'names':set(),'full':set(),'clubs':set(),'src':set()})
for path in [str(S/'tcc-scouting-data/players.csv.gz'),str(S/'halftime-tm-historical/player_profiles.csv')]:
 with (gzip.open(path,'rt') if path.endswith('gz') else open(path))as f:
  for a in csv.DictReader(f):
   q=tm[a['player_id']]; b=a.get('date_of_birth','')[:10]
   if len(b)==10:q['dob'].add(b)
   for n in [a.get('player_name'),a.get('name'),a.get('name_in_home_country'),' '.join([a.get('first_name',''),a.get('last_name','')])]:
    if norm(n):q['names'].add(norm(n))
   for n in [a.get('name_in_home_country'),' '.join([a.get('first_name',''),a.get('last_name','')])]:
    if norm(n):q['full'].add(norm(n))
   if a.get('current_club_id'):q['clubs'].add(a['current_club_id'])
   q['src'].add(path.rsplit('/',1)[-1])
lookup=collections.defaultdict(set);bydob=collections.defaultdict(set)
for i,q in tm.items():
 if len(q['dob'])!=1:continue
 b=next(iter(q['dob']));bydob[b].add(i)
 for n in q['names']:lookup[(n,b)].add(i)
# build dated latest all for canonical ids; source files include all appraisals, not only already-linked subset.
latest={}
def add(i,d,v,src):
 try:
  float(v);v=int(float(v));datetime.date.fromisoformat(d)
 except Exception:return
 if v<=0 or d>'2026-12-27':return
 if i not in latest or d>latest[i]['date']:latest[i]={'date':d,'value':v,'source':src}
 elif d==latest[i]['date'] and latest[i]['value']!=v:latest[i]['conflict']=True
with gzip.open(S/'tcc-scouting-data/player_valuations.csv.gz','rt')as f:
 for a in csv.DictReader(f):add(a['player_id'],a['date'][:10],a['market_value_in_eur'],'Transfermarkt via dcaribou · julho/2026')
with open(S/'halftime-tm-historical/player_market_value.csv')as f:
 for a in csv.DictReader(f):
  try:d=datetime.date.fromisoformat(a['date_unix']).isoformat()
  except:continue
  add(a['player_id'],d,a['value'],'Transfermarkt via salimt · outubro/2025')
with open(S/'halftime-salimt-latest-market.csv') as f:
 for a in csv.DictReader(f):add(a['player_id'],a['date_unix'],a['value'],'Transfermarkt via salimt · campo latest_market_value (snapshot 2025)')
for i,v in idx.items():
 for x in v:
  if x.get('conflict'):continue
  add(i,x['date'],x['value'],x.get('source','Transfermarkt · V94'))
# conservative three-way link: CBF persistent id+club, ESPN same club with DOB, unique TM name+same DOB; corroborate full name
out=[];review=[]
for x in r:
 if len(x)>14 and x[13] and x[14] and x[14][:4] in ('2025','2026'):continue
 cb=str(x[0]);raw=x[1];club=clubids.get(x[2]);link=ids['links'].get(cb,{}) or {};official=ids['officialProfiles'].get(cb,{})or{}
 if official.get('dobConflict'):continue
 namekeys=set(filter(None,map(norm,[link.get('name'),official.get('alias'),official.get('fullName')])))
 rawset=set(toks(raw));of_b=official.get('dob') or None
 if not club or club not in espn:continue
 candidates=[]
 for e in espn[club]['athletes']:
  dob=e.get('dob'); nset={norm(e.get('name')),norm(e.get('fullName'))}-{''}
  if not dob or (of_b and of_b!=dob):continue
  exact_alias=bool(namekeys&nset)
  full_cbf=norm(official.get('fullName'))
  # Match ESPN name exact or all substantial tokens in extended official CBF text, never fuzzy similarity.
  raw_exact=any(len(toks(n))>=2 and set(toks(n))<=rawset for n in nset)
  if not (exact_alias or raw_exact or (full_cbf and full_cbf in nset)) and not rawset:continue
  tmids=set()
  for n in nset|namekeys:tmids.update(lookup.get((n,dob),()))
  # Candidate with matching DOB/name and official extended name, or same club + two full-name tokens
  for i in tmids:
   q=tm[i]; fullmatch=max([len(set(toks(n))&rawset) for n in q['full']|q['names']]or[0])
   exact_full=bool(full_cbf and full_cbf in q['names'])
   ext_match=fullmatch>=2
   official_dob=bool(of_b and of_b==dob)
   tmclub=club in q['clubs']
   if link.get('tm') and str(link['tm'])!=i:continue
   if link.get('profileTM') and str(link['profileTM'])!=i:continue
   if not (official_dob and (exact_alias or exact_full or raw_exact) or ext_match and (exact_alias or raw_exact) and (tmclub or fullmatch>=3) or fullmatch>=3 and tmclub):continue
   if q['dob']!={dob}:continue
   v=latest.get(i)
   if not v or v.get('conflict') or v['date'][:4] not in ('2025','2026'):continue
   candidates.append((i,e,fullmatch,exact_full,official_dob,tmclub,v))
 uniq=set(y[0] for y in candidates);eids=set(y[1]['id'] for y in candidates)
 if len(uniq)==1 and len(eids)==1:
  i,e,over,ef,od,tc,v=candidates[0]
  out.append({'cbfId':cb,'tmId':i,'espnId':e['id'],'name':e['name'],'dob':e['dob'],'club':club,'clubName':x[2],'minutes':x[3],'rawCbfName':raw,'tmNames':sorted(tm[i]['names']),'evidence':{'officialDOB':od,'exactFullName':ef,'rawNameTokenOverlap':over,'tmClubSame':tc,'espnRosterSource':espn[club]['source'],'cbfSource':official.get('url') or 'https://www.cbf.com.br/futebol-brasileiro/atletas/campeonato-brasileiro/serie-b/2026/'+cb},**v})
 elif candidates:review.append((cb,raw,club,[(y[0],y[1]['name'])for y in candidates]))
print('verified',len(out),'ambiguous',len(review))
for x in sorted(out,key=lambda x:-x['minutes']):print(x['cbfId'],x['name'],x['clubName'],x['minutes'],x['tmId'],x['value'],x['date'],x['evidence']['officialDOB'],x['evidence']['rawNameTokenOverlap'],x['evidence']['tmClubSame'])
json.dump({'observations':out,'ambiguous':review},open(a.output,'w'),ensure_ascii=False,indent=2)
