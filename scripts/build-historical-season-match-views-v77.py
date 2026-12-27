"""Use only observed ESPN match events for historical competition exposure;
keep former roster/market source view separate. No annual extrapolation."""
import json,csv,gzip,collections,sys
from pathlib import Path
D=Path('dist');L=D/'latam-data';P=Path('docs')
def read(p):return json.loads(Path(p).read_text())
Y=int(sys.argv[1]) if len(sys.argv)>1 else 2025
selected=set(sys.argv[2:])
m=read(f'/tmp/halftime-historical-v77-audit-{Y}.json');summary={}
for x in m['summary']:
 n=x['audit'].get('valid',0);c=x['clubs'];total=x['fixturesExpected']
 if (not selected or x['league'] in selected) and n>=20 and x.get('scheduleCensusComplete') and x['fixturesRead']==total and n/total>=.5:summary[x['league'],x['year']]=x
if not summary:raise ValueError('no sufficient observed match set for V77')
by=collections.defaultdict(set);birth={};evidence=collections.defaultdict(set)
for x in read(P/'espn-latam-market-2026.json')['matches']:
 i=str(x['espnId']);by[i].add(str(x['tmId']));birth[i]=x.get('dob');evidence[i].update(x.get('identitySources')or [])
for x in read('/tmp/halftime-historical-espn-tm-values.json')['records']:
 i=str(x['espnId']);by[i].add(str(x['tmId']));birth[i]=birth.get(i)or x.get('dob');evidence[i].add(x['source'])
for x in json.load(gzip.open('/tmp/halftime-player-identity-crosswalk-2026.json.gz'))['links']:
 if x.get('transfermarktId'):
  for e in x.get('espnIds',[]):i=str(e);by[i].add(str(x['transfermarktId']));birth[i]=birth.get(i)or x.get('dateOfBirth');evidence[i].update(x.get('identityEvidence')or [])
rosters=[json.loads(l)for l in open('/tmp/halftime-espn-historical-rosters.jsonl')];known={(x['league'],x['year'],str(x['teamId'])):x for x in rosters if (x['league'],x['year'])in summary}
clubmap=read(P/'historical-club-rosters-v64.json')['providerClubCrosswalk'];clubs={**read(D/'clubs.json')['clubs'],**read(D/'historical-roster-index.json')['newClubs']}
biographies=read(D/'biographies.json')['players'];verifiedAssets=read(D/'assets/verified.json')
groups=collections.defaultdict(list)
for a in m['rows']:
 if(a['league'],a['year'])in summary:groups[a['league'],a['year'],a['teamId'],a['espnId']].append(a)
reg={}
for (l,y,t),c in known.items():
 for a in c.get('players',[]):
  k=l,y,t,str(a['id']);reg[k]=a
  # A Mexican provider season spans two calendar years. Extra roster-only names
  # cannot be assumed to have belonged to the requested calendar-year squad.
  if l!='MEX1':groups.setdefault(k,[])
wanted={(next(iter(by[e])),y)for l,y,t,e in groups if len(by[e])==1};prices={}
def add(i,date,v,source):
 try:k=i,int(date[:4]);v=float(v)
 except:return
 if k in wanted and v>0 and date>prices.get(k,{}).get('date',''):prices[k]={'value':v,'date':date,'source':source}
with open('/tmp/halftime-tm-historical/player_market_value.csv')as f:
 for r in csv.DictReader(f):add(r['player_id'],r['date_unix'],r['value'],'Transfermarkt via salimt October 2025 snapshot')
with gzip.open('/tmp/tcc-scouting-data/player_valuations.csv.gz','rt')as f:
 for r in csv.DictReader(f):add(r['player_id'],r['date'][:10],r['market_value_in_eur'],'Transfermarkt via dcaribou July 2026 snapshot')
meta={(l,y,a['teamId']):a for(l,y),s in summary.items()for a in s['clubs']}
def macro(x):
 n=((x or {}).get('name')or '').lower()
 if 'goalkeeper'in n:return 'G'
 if 'defend'in n or 'back'in n:return 'D'
 if 'midfield'in n:return 'M'
 if any(t in n for t in ['forward','striker','winger','attack']):return 'F'
 return None
macros={'G':'goleiro','D':'defensor','M':'meio-campista','F':'atacante'}
rows=collections.defaultdict(list);clubRows=collections.defaultdict(list);audit=[]
for (l,y,t,e),a in groups.items():
 c=known.get((l,y,t),{});cid=clubmap.get(l+'|'+t)
 if not cid:continue
 q=reg.get((l,y,t,e),{});club=clubs.get(cid,c.get('team',cid));active=[x for x in a if x['games']>0]
 cov=meta.get((l,y,t),{});vcount=cov.get('valid',0);exp=cov.get('expected',0);complete=exp>0 and exp==vcount
 games=len(active)if active else 0 if complete else None;minutes=sum(x['minutes']for x in active)if active else 0 if complete else None
 starts=sum(x['starts']for x in active)if games is not None else None
 goals=sum(x['goalEvents']for x in active)if active and all(x['goalEvents']is not None for x in active)else 0 if complete and not active else None
 assists=sum(x['stats']['goalAssists']for x in active)if active and all(x['stats'].get('goalAssists')is not None for x in active)else 0 if complete and not active else None
 name=q.get('name')or(a[0]['name']if a else None)
 if not name:continue
 pos=collections.Counter(macro(x['position'])for x in active if x['starts']and macro(x['position']));ma=pos.most_common(1)[0][0]if pos else (q.get('position')or{}).get('abbreviation')
 if ma not in macros:ma=None
 tm=next(iter(by[e]))if len(by[e])==1 else None;v=prices.get((tm,y));id=tm or'espn:'+e
 dob=birth.get(e)or q.get('dob');photo=(verifiedAssets.get('p'+tm) or biographies.get(tm,{}).get('photo') if tm else None) or q.get('photo') or None
 rows[l,y].append([id,name,club,minutes,games,starts,goals,assists,ma,vcount,exp,None,photo,v['value']if v else None,v['date']if v else None,None,tm,None,dob,'ESPN · partidas verificadas'])
 clubRows[cid,l,y].append({'id':id,'sourceId':'espn:'+e,'name':name,'displayName':name,'source':'ESPN','season':y,'league':l,'games':games,'starts':starts,'minutes':minutes,'goals':goals,'assists':assists,'profileBirth':dob,'positionMacro':ma,'macro':macros.get(ma),'photo':photo,'latestMarket':v,'tccLinked':False,'valid':False,'identitySource':'Persistent ESPN ID verified TM'if tm else 'ESPN roster ID','espnHistoricalMatchEvidence':{'espnId':e,'sourceUrls':[x['source']for x in active],'observedClubMatches':vcount,'expectedClubMatches':exp,'scope':'Match-level partial exposure'}})
 audit.append({'league':l,'year':y,'clubId':cid,'espnId':e,'tmId':tm,'identitySources':sorted(evidence[e]),'market':v,'games':games,'minutes':minutes,'goals':goals,'assists':assists,'observedMatches':vcount,'expectedMatches':exp})
idx=read(L/'index.json');hidx=read(D/'historical-roster-index.json');files={};report=[]
for (l,y),rs in rows.items():
 s=summary[l,y];f=f'{l}-{y}-espn-partidas.json';(L/f).write_text(json.dumps(rs,ensure_ascii=False,separators=(',',':'))+'\n')
 metaRow={'league':l,'year':y,'source':'ESPN','file':f,'rows':len(rs),'players':len({r[0]for r in rs}),'minutesObserved':sum(r[3]is not None for r in rs),'gamesObserved':sum(r[4]is not None for r in rs),'marketObserved':sum(r[13]is not None for r in rs),'min900':sum((r[3]or 0)>=900 for r in rs),'scope':f'ESPN · {s["audit"]["valid"]}/{s["fixturesExpected"]} partidas verificadas no ano civil; minutos observados, sem extrapolação','rankingValidated':False}
 for c in idx['coverage']:
  if c['league']==l and c['year']==y:
   oldPrimary={k:v for k,v in c.items()if k not in ['secondaryCoverage','secondaryFile','archivedViews','legacyCoverage']};oldSecondary=c.get('secondaryCoverage')
   archived=c.get('archivedViews',[]);archived=[a for a in archived if a.get('file') not in [oldPrimary.get('file'),(oldSecondary or{}).get('file')]]
   primaryQualified=s['audit']['valid']/s['fixturesExpected']>=.9 and all(a['expected']>0 and a['valid']/a['expected']>=.9 for a in s['clubs'])
   if primaryQualified:
    if oldSecondary and oldSecondary.get('file')!=f:archived.append(oldSecondary)
    if oldPrimary.get('file')!=f:c.update(**metaRow,secondaryCoverage=oldPrimary,secondaryFile=oldPrimary.get('file'),archivedViews=archived,legacyCoverage=c.get('legacyCoverage')or oldPrimary)
    else:c.update(**metaRow,archivedViews=archived)
    for key in ('rawFile','identityQuarantined'):c.pop(key,None)
   else:
    if oldSecondary and oldSecondary.get('file')!=f:archived.append(oldSecondary)
    c.update(secondaryCoverage=metaRow,secondaryFile=f,archivedViews=archived)
   metaRow['primaryQualified']=primaryQualified
 report.append(metaRow)
 print(l,y,len(rs),metaRow['minutesObserved'],metaRow['marketObserved'])
# Only replace club view for ≥70% competition coverage, where match observations
# are stronger than the previously sparse roster. Preserve previous version in Git.
for (cid,l,y),a in clubRows.items():
 s=summary[l,y]
 if s['audit']['valid']/s['fixturesExpected']<.9 or not all(q['expected']>0 and q['valid']/q['expected']>=.9 for q in s['clubs']):continue
 f=D/'historical-rosters'/f'{cid}.json';key=f'{cid}|{y}|{l}'
 if f not in files:files[f]=read(f)if f.exists()else {}
 old=files[f].get(key,{});t=next((t for (lg,yy,t),v in known.items()if lg==l and yy==y and clubmap.get(l+'|'+t)==cid),None);cv=meta.get((l,y,t),{})
 # Exact ESPN or TM identity only; quarantine collisions within one club.
 seen=set();a=[p for p in a if not(p['id']in seen or seen.add(p['id']))]
 r={'clubId':cid,'season':y,'league':l,'primary':True,'source':'ESPN','sourceScope':f'ESPN · {cv.get("valid",0)}/{cv.get("expected",0)} partidas verificadas; não extrapolado','sourceUrl':known.get((l,y,t),{}).get('source'),'expectedMatches':cv.get('expected'),'observedMatches':cv.get('valid'),'relatedCount':len(a),'playedCount':sum((p['games']or 0)>0 for p in a),'minutesCount':sum(p['minutes']is not None for p in a),'linkedCount':sum(str(p['id']).isdigit()for p in a),'oldCount':old.get('oldCount',0) if old.get('matchDerived') else old.get('relatedCount',0),'observationalOnly':True,'matchDerived':True,'secondarySource':old.get('secondarySource') if old.get('matchDerived') else old.get('source')}
 files[f][key]={**r,'players':a};hidx['rosters'][key]=r
for f,a in files.items():f.write_text(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n')
(L/'index.json').write_text(json.dumps(idx,ensure_ascii=False,separators=(',',':'))+'\n')
(D/'historical-roster-index.json').write_text(json.dumps(hidx,ensure_ascii=False,separators=(',',':'))+'\n')
(P/f'historical-espn-match-views-v77-{Y}.json').write_text(json.dumps({'coverage':report,'matchAudit':list(summary.values()),'records':audit,'method':'Actual match exposure, no annual inference; original prior sources retained separate.'},ensure_ascii=False,separators=(',',':'))+'\n')
