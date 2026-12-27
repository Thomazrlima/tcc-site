"""Club/season index for 2026 observational rosters, using explicit verified historical club mappings.
No inference of exact starting XI or fine position. Reuse existing per-league roster files lazily."""
import json,collections,re,unicodedata,urllib.request,concurrent.futures as cf
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'dist';A=json.loads((D/'clubs.json').read_text())['clubs'];rosters=json.loads((D.parent/'docs/espn-latam-roster-2026.json').read_text())
codes={'ARG':'arg.1','CLPD':'chi.1','PER1':'per.1','MEX1':'mex.1','COL1':'col.1','ECU1':'ecu.1','BOL1':'bol.1','URU1':'uru.1'}
# Explicit team IDs verified against team names in ESPNs 2026 list and legacy club names.
mapping={'ARG':{'5':'189','16':'209','9739':'12301','235':'830','9785':'14554','3':'1030','10060':'25184','11989':'31284','4':'2417','17702':'19775','8950':'2402','8':'288','10':'2063','9':'1106','11':'1234','9744':'12179','14':'1286','2975':'1829','12':'333','15':'1444','17':'1418','7764':'928','10158':'12454','19':'3938','18':'1775','7767':'11831','20':'7097','21':'1029'},'CLPD':{'4138':'6363','4133':'17482','19195':'26697','2688':'2433','8186':'11004','4129':'7020','4134':'6368','6072':'11470','4137':'5747','4139':'1037','4422':'6536','5362':'5622','885':'3277','10144':'20514','7427':'14723'},'PER1':{'21314':'35588','5267':'17479','2680':'184','20293':'27861','18153':'47107','3372':'2729','11995':'28999','21819':'76945','22168':'54478','5570':'2730','22534':'99517','7312':'2734','10122':'21170','10318':'21655','2673':'1450','2685':'6593'}}
teams=collections.defaultdict(dict)
for p in rosters:teams[p['league']][p['teamId']]=p['club']
def logos(item):
 lg,code=item;url=f'https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/teams?limit=100&season=2026'
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'Halftime academic metadata'}),timeout=15) as f:d=json.load(f)
  return lg,{x['team']['id']:next((z.get('href') for z in x['team'].get('logos',[])if z.get('href','').startswith('https://')),None)for x in d['sports'][0]['leagues'][0]['teams']}
 except Exception:return lg,{}
previous=D/'current-club-catalog-2026.json';cached=json.loads(previous.read_text()).get('clubs',{}) if previous.exists() else {};logo=collections.defaultdict(dict)
for c in cached.values():
 if c.get('teamId') and c.get('logo'):logo[c['league']][c['teamId']]=c['logo']
missing=[(lg,co) for lg,co in codes.items() if len(logo[lg])<len(teams[lg])]
with cf.ThreadPoolExecutor(max_workers=3) as ex:
 for lg,ls in ex.map(logos,missing):logo[lg].update(ls)
clubs={};index={};cov=json.loads((D/'latam-data/index.json').read_text())['coverage']
for lg,ts in teams.items():
 c=next(x for x in cov if x['league']==lg and x['year']==2026)
 file=c.get('clubFile',c['file']);data=json.loads((D/'latam-data'/file).read_text())
 for tid,name in ts.items():
  id=mapping.get(lg,{}).get(tid,'espnclub:'+lg+':'+tid);members=[r for r in data if r[2]==name]
  if not members:continue
  clubs[id]={'name':A.get(id,name),'sourceName':name,'league':lg,'file':file,'source':'ESPN','logo':logo.get(lg,{}).get(tid),'scope':c.get('scope'),'teamId':tid}
  index[id+'|2026|'+lg]={'clubId':id,'season':2026,'league':lg,'relatedCount':len(members),'playedCount':sum((r[4]or 0)>0 for r in members),'minutesCount':sum(r[3] is not None for r in members),'primary':True,'supplemental':True,'source':'ESPN','expectedMatches':None,'observedMatches':None}
def norm(n):return re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',n).encode('ascii','ignore').decode().lower()).strip('-')
for lg in ['BRA3','BRA4']:
 c=next(x for x in cov if x['league']==lg and x['year']==2026);file=c.get('clubFile',c['file']);data=json.loads((D/'latam-data'/file).read_text());group=collections.defaultdict(list)
 for r in data:group[r[2]].append(r)
 for name,members in group.items():
  id='cbfclub:'+lg+':'+norm(name)
  clubs[id]={'name':name,'sourceName':name,'league':lg,'file':file,'source':'CBF','scope':'Súmulas CBF','logo':None}
  if cached.get(id,{}).get('sourceName')==name:
   clubs[id].update({k:cached[id][k] for k in ('logo','logoOriginal','logoSource','cbfClubId') if k in cached[id]})
  expect={r[10] for r in members if r[10] is not None};obs={r[9] for r in members if r[9] is not None}
  index[id+'|2026|'+lg]={'clubId':id,'season':2026,'league':lg,'relatedCount':len(members),'playedCount':sum((r[4]or 0)>0 for r in members),'minutesCount':sum(r[3] is not None for r in members),'primary':True,'supplemental':True,'source':'CBF','expectedMatches':next(iter(expect)) if len(expect)==1 else None,'observedMatches':next(iter(obs)) if len(obs)==1 else None}
(D/'current-club-catalog-2026.json').write_text(json.dumps({'clubs':clubs,'rosters':index},ensure_ascii=False,separators=(',',':'))+'\n')
print('clubs',len(clubs),'international',sum(x['source']=='ESPN' for x in clubs.values()),'logos',sum(bool(x['logo'])for x in clubs.values()),collections.Counter(x['league']for x in clubs.values()),flush=True)
