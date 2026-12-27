"""Add observed ESPN/Transfermarkt historical club-season rosters where no existing
primary observed roster exists. Do not override nonempty CBF or other historical data.
IDs: explicit current provider crosswalk, then unique normalized name within country, 
otherwise stable ESPN provider ID. Source recortes retain their date and scope."""
import json,csv,collections,unicodedata,re,ast,urllib.request,concurrent.futures as cf
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist';H=D/'historical-rosters'
p=D/'historical-roster-index.json';idx=json.loads(p.read_text());archive=json.loads((D/'clubs.json').read_text())
clubs={**archive['clubs'],**idx.get('newClubs',{})};catalog=json.loads((D/'current-club-catalog-2026.json').read_text())['clubs'];links={}
country={'BRA1':'BRA','BRA2':'BRA','BRA3':'BRA','BRA4':'BRA',**{l:l for l in ['ARG','CLPD','PER1','MEX1','COL1','ECU1','BOL1','URU1']}}
for id,r in catalog.items():
 if r.get('teamId'):links[country[r['league']],str(r['teamId'])]=id;clubs.setdefault(id,r['name'])
tree=ast.parse((ROOT/'scripts/enrich-espn-2026-crosswalk.py').read_text())
for n in tree.body:
 if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id in ['A','B']:
  for id,tid in ast.literal_eval(n.value).items():links['BRA',str(tid)]=id
def norm(s):
 n=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
 return ' '.join(t for t in re.findall('[a-z0-9]+',n)if t not in {'clube','club','de','do','da','das','dos','futebol','football','esporte','esportivo','saf','fc','sc','ac','ca','ec','cd','cs','cr','a','c','s','f'})
byname=collections.defaultdict(set)
for r in idx['rosters'].values():
 cid=str(r['clubId']);lg=r['league']
 if cid in clubs and lg in country:byname[country[lg],norm(clubs[cid])].add(cid)
for cid,r in catalog.items():byname[country[r['league']],norm(r['name'])].add(cid)
conflicts={r['espnId']for r in json.loads((ROOT/'docs/espn-historical-census-v62.json').read_text())['conflicts']}
values=json.load(open('/tmp/halftime-historical-espn-tm-values.json'))['records'];v={(r['league'],r['year'],r['espnTeamId'],r['espnId']):r for r in values}
profiles={}
with open('/tmp/halftime-tm-historical/player_profiles.csv')as f:
 for r in csv.DictReader(f):profiles[r['player_id']]=r
rescue=json.loads((ROOT/'docs/tm-historical-gap-rescue-v63.json').read_text())['rows'];gap={(r['league'],r['year'],r['espnTeamId']):r for r in rescue}
rosters=[]
for suffix in ('','-brazil'):
 for l in Path('/tmp/halftime-espn-historical-rosters'+suffix+'.jsonl').read_text().splitlines():
  r=json.loads(l)
  if r.get('valid'):rosters.append(r)
def clean(n):return re.sub(r'\s*\(\d+\)$','',n or '')
def macroFromTM(p):
 s=(p or '').lower()
 return 'G'if s.startswith('goalkeeper')else 'D'if s.startswith('defence')or s.startswith('defense')else 'M'if s.startswith('midfield')else 'F'if s.startswith('attack')else None
macroLabels={'G':'Goleiros','D':'Defensores','M':'Meio-campistas','F':'Atacantes'}
new=idx.setdefault('newClubs',{});logos=idx.setdefault('espnClubLogos',{});pendingLogo={};n=collections.Counter();cache={}
for a in rosters:
 lg,y,tid=a['league'],a['year'],str(a['teamId']);g=country[lg];cid=links.get((g,tid))
 if not cid:
  names=byname.get((g,norm(a['team'])),set())
  cid=next(iter(names)) if len(names)==1 else 'espnclub:'+g+':'+tid
  links[g,tid]=cid
 key=f'{cid}|{y}|{lg}'
 if idx['rosters'].get(key,{}).get('primary'):continue
 players=[]
 if a.get('players'):
  for b in a['players']:
   vv=v.get((lg,y,tid,b['id']),{});tm=vv.get('tmId');pid=tm or 'espn:'+b['id'];price=vv.get('valuation');s=b.get('metrics',{});mc=(b.get('position')or {}).get('abbreviation')
   if mc not in macroLabels or (s.get('saves',0)>0 and mc!='G'):mc=None
   info=profiles.get(tm,{})
   players.append({'id':pid,'sourceId':'espn:'+b['id'],'name':clean(b['name']),'displayName':clean(b['name']),'source':'ESPN','season':y,'league':lg,'games':s.get('appearances'),'listed':None,'starts':None,'minutes':None,'goals':s.get('totalGoals'),'assists':s.get('goalAssists'),'profileBirth':b.get('dob')if b['id']not in conflicts else None,'positionMacro':mc,'positionGroup':macroLabels.get(mc,'Posição não confirmada'),'macro':{'G':'goleiro','D':'defensor','M':'meio-campista','F':'atacante'}.get(mc),'photo':info.get('player_image_url')or None,'latestMarket':price,'tccLinked':bool(tm and tm in archive.get('people',{})),'valid':False})
  scope='Elenco ESPN · '+a.get('phase',{}).get('name','recorte histórico')+'; estatísticas parciais de fase, minutos não inscritos'
  src='ESPN'
 else:
  z=gap.get((lg,y,tid),{})
  for b in z.get('players',[]):
   q=b['profile'];pid=b['tmId'];mc=macroFromTM(q.get('position'));ph=b['phases'];price=b.get('market')
   def tot(k):
    v=[r[k]for r in ph]
    return sum(v) if all(isinstance(x,(int,float))for x in v)and len(set(r['competition']for r in ph))==len(ph)else None
   players.append({'id':pid,'sourceId':'tm:'+pid,'name':clean(q.get('player_name')),'displayName':clean(q.get('player_name')),'source':'Transfermarkt','season':y,'league':lg,'games':tot('games'),'listed':tot('listed'),'starts':None,'minutes':tot('minutes'),'goals':tot('goals'),'assists':tot('assists'),'profileBirth':q.get('date_of_birth'),'positionMacro':mc,'positionGroup':macroLabels.get(mc,'Posição não confirmada'),'macro':{'G':'goleiro','D':'defensor','M':'meio-campista','F':'atacante'}.get(mc),'profilePosition':{'type':'cadastro','macro':mc,'source':'Cadastro Transfermarkt; não posição de partida'}if mc else None,'photo':q.get('player_image_url')or None,'latestMarket':price,'tccLinked':pid in archive.get('people',{}),'valid':False})
  src='Transfermarkt';scope='Fases observadas Transfermarkt; amostra parcial, não elenco completo'
 if not players:continue
 if cid not in clubs:clubs[cid]=a['team'];new[cid]=a['team']
 if not cid.isdigit() and cid not in catalog and cid not in logos:pendingLogo[cid]=tid
 m={'clubId':cid,'season':y,'league':lg,'primary':True,'source':src,'sourceScope':scope,'sourceUrl':a['source'] if src=='ESPN'else 'https://github.com/salimt/football-datasets/tree/62ca05786a63f65ebf1220eaa8de6a4ef29abf69','expectedMatches':None,'observedMatches':None,'relatedCount':len(players),'playedCount':sum((x['games']or 0)>0 for x in players),'minutesCount':sum(x['minutes']is not None for x in players),'linkedCount':sum(x['tccLinked']for x in players),'oldCount':0,'observationalOnly':True}
 file=H/(cid+'.json')
 if cid not in cache:cache[cid]=json.loads(file.read_text())if file.exists()else {}
 cache[cid][key]={**m,'players':players};idx['rosters'][key]=m;n[lg]+=1
for cid,records in cache.items():(H/(cid+'.json')).write_text(json.dumps(records,ensure_ascii=False,separators=(',',':'))+'\n')
def logo(item):
 cid,tid=item;url='https://a.espncdn.com/i/teamlogos/soccer/500/'+tid+'.png'
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Halftime academic metadata'}),timeout=15)as f:
   if f.status==200 and f.read(8)==b'\x89PNG\r\n\x1a\n':return cid,url
 except:pass
 return cid,None
with cf.ThreadPoolExecutor(max_workers=5)as e:
 for cid,url in e.map(logo,pendingLogo.items()):
  if url:logos[cid]=url
p.write_text(json.dumps(idx,ensure_ascii=False,separators=(',',':'))+'\n')
(ROOT/'docs/historical-club-rosters-v64.json').write_text(json.dumps({'added':dict(n),'totalAdded':sum(n.values()),'newHistoricalClubs':len(new),'verifiedEspnCrests':len(logos),'providerClubCrosswalk':{k[0]+'|'+k[1]:v for k,v in links.items()}},ensure_ascii=False,indent=2)+'\n')
print('new historical roster recortes',sum(n.values()),n,'crests',len(logos),'new clubs',len(new))
