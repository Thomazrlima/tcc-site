"""Score only unscored residuals with verified current single-club full league scope,
observed majority DM and all six features. No new source data in this step."""
from pathlib import Path
import json,collections,re,csv,hashlib,math
P=Path(__file__).resolve().parent;H=P.parent
runtime={r['id']:r for r in json.load(open(H/'halftime-rodinei-v165/score-runtime.json'))if r['league']=='BRA2'}
ledger={r['id']:r for r in json.load(open(H/'halftime-rodinei-v165/runtime-after.json'))if r['league']=='BRA2'}
proof={r['id']:r for r in json.load(open(H/'halftime-espn-rich-v142/extra2026-verified-club.json'))['accepted']if r['league']=='BRA2'}
partial=json.load(open(H/'halftime-ledger-partial-v161/expanded.json'))['profiles']
model=json.load(open(P/'models.json'))['900|DM'];assert model['validation']['passes'] and model['validation']['trainLeagues']['BRA2']>=15 and model['validation']['testLeagues']['BRA2']>=15
rosters=list(map(json.loads,open('/tmp/halftime-espn-brazil-rosters-2026.jsonl')))
census=list(csv.DictReader(open('/tmp/opta-v101/fotmob_agent/current-fotmob-census.csv')))
roots=[Path('/tmp/opta-v101/fotmob_agent/cache'),H/'fotmob-v109-profile-cache',H/'short139/cache',H/'serie-b-v135/cache',H/'halftime-brazil-score/segunda/perfis',H/'halftime-role-recovery-v144/cache']
out={}
for pid,eid,dob,club,team,fid in [('792343','301608','1995-08-22','1693','298660','1180676'),('1365897','402423','2008-03-23','8718','6305','1733226'),('252900','186589','1993-05-16','8718','6305','450868')]:
 r=runtime[pid];l=ledger[pid];assert r['score'] is None and r['role']=='Defensive Midfield' and r['clubs']==[club] and r['minutes']>=900 and len(r['sourceIds'])==1 and (not r['dob']or r['dob']==dob)
 if pid=='252900':
  cbf=(P/'willian-cbf.html').read_bytes();assert b'<h2>Willian Osmar de Oliveira Silva</h2>'in cbf and b'<strong>Nascimento</strong><span>16/05/1993</span>'in cbf and b'<strong>Clube atual</strong><span>Sport Recife</span>'in cbf
  z=next(x for x in rosters if x['league']=='BRA2'and x['clubId']==club);a=next(x for x in z['athletes']if x['id']==eid);assert a['dob']==dob and a['metrics']['appearances']==r['games'] and a['metrics']['totalGoals']==r['goals'] and a['metrics']['goalAssists']==l['assists']
  identity={'cbfSHA256':hashlib.sha256(cbf).hexdigest(),'espnRoster':z['source'],'espnId':eid,'DOB':dob}
  p=P/'current'/f'BRA2-{eid}.json'
 else:
  x=proof[pid];assert str(x['espnId'])==eid and str(x['fmId'])==fid and str(x['fmTeam'])==team and x['fmDOB']==dob and x['clubId']==club and r['espn']['id']==eid and r['espn']['games']==r['games'] and r['espn']['goals']==r['goals']
  identity={'historicalESPN':x['sourceIdentity']['source'],'sourceSHA256':x['sourceSHA256'],'espnId':eid,'DOB':dob}
  p=H/'halftime-espn-rich-v142/history2026'/f'BRA2-{eid}.json'
 b=p.read_bytes();s=json.loads(b);assert '/seasons/2026/'in s['athlete']['$ref'] and s['athlete']['$ref'].split('/athletes/')[-1].split('?')[0]==eid
 vv=collections.defaultdict(set)
 for c in s['splits']['categories']:
  for t in c['stats']:
   v=t.get('value')
   if isinstance(v,(int,float))and math.isfinite(v):vv[t['name']].add(v)
 v={k:next(iter(x)) for k,x in vv.items()if len(x)==1};mi=v['minutes'];ga=v['appearances'];go=v['totalGoals'];ass=v['goalAssists']
 assert mi>=900 and ga==r['games'] and go==r['goals'] and ass==l['assists']
 cc=[x for x in census if x['leaguePhase']=='BRA2'and x['playerId']==fid and x['teamId']==team];assert len(cc)==1 and int(cc[0]['minutes'])==mi and int(cc[0]['games'])==ga
 selected=None
 for path in roots:
  f=path/f'player-{fid}.html'
  if not f.exists():continue
  raw=f.read_bytes();d=json.loads(re.search(rb'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',raw,re.S)[1])['props']['pageProps']['data']
  if str(d['id'])!=fid or d['birthDate']['utcTime'][:10]!=dob:continue
  m={x['id']:x for x in (d.get('recentMatches')or[])+(d.get('initialMatchesPage')or{}).get('matches',[])if x.get('leagueId')==8814 and str(x.get('teamId'))==team and x.get('playedInMatch') and x.get('matchDate',{}).get('utcTime','').startswith('2026')}
  if len(m)!=ga or sum(x['minutesPlayed']for x in m.values())!=mi or sum(x['goals']for x in m.values())!=go or sum(x['assists']for x in m.values())!=ass:continue
  cnt=collections.Counter(x.get('lineupPositionId')for x in m.values());dm=sum(cnt[k]for k in(64,65,66))
  if dm*2<=ga:continue
  selected=(hashlib.sha256(raw).hexdigest(),dict((str(k),v)for k,v in cnt.items()),dm);break
 assert selected, r['name']
 assert v['totalPasses']>=10 and 0<=v['accuratePasses']<=v['totalPasses']and v['totalLongBalls']>=5 and 0<=v['accurateLongBalls']<=v['totalLongBalls']
 values={k:v[k]*90/mi for k in ['totalTackles','interceptions','accuratePasses','accurateLongBalls']};values.update(passSuccess=v['accuratePasses']/v['totalPasses'],longSuccess=v['accurateLongBalls']/v['totalLongBalls'])
 assert set(values)==set(model['features'])and all(math.isfinite(x)and x>=0 for x in values.values())
 score=max(0,min(100,model['intercept']+sum(model['coef'][k]*values[k]for k in model['features'])))
 mp={'games':'appearances','minutes':'minutes','goals':'totalGoals','assists':'goalAssists','starts':'starts','shots':'totalShots','shotsOnTarget':'shotsOnTarget','yellows':'yellowCards','reds':'redCards','passes':'totalPasses','accuratePasses':'accuratePasses','duels':'duels','duelsWon':'duelsWon','recoveries':'recoveries','progressiveCarries':'progressiveCarries','touches':'touches','touchesInOppBox':'touchesInOppBox','tackles':'totalTackles','interceptions':'interceptions','blocks':'blockedShots','clearances':'effectiveClearance','shotAssists':'shotAssists','crosses':'totalCrosses','accurateCrosses':'accurateCrosses','longBalls':'totalLongBalls','accurateLongBalls':'accurateLongBalls','foulsCommitted':'foulsCommitted','foulsSuffered':'foulsSuffered','bigChancesCreated':'bigChanceCreated','bigChancesMissed':'bigChanceMissed'}
 st={k:v[x]for k,x in mp.items()if x in v and math.isfinite(v[x])and v[x]>=0}
 for num,den in [('accuratePasses','passes'),('duelsWon','duels'),('accurateCrosses','crosses'),('accurateLongBalls','longBalls'),('shotsOnTarget','shots')]:
  if num in st and (den not in st or st[num]>st[den]):st.pop(num,None)
 source=f'https://sports.core.api.espn.com/v2/sports/soccer/leagues/bra.2/seasons/2026/types/1/athletes/{eid}/statistics'
 st.update(season=2026,valid=True,espnId=eid,league='BRA2',clubId=club,source=source,microSource=source,scope='ESPN · 2026 · recorte integral da competição',identityEvidence='CBF, ESPN e FotMob: identificação individual e recorte técnico verificados; minutagem CBF preservada separadamente.')
 key='BRA2|'+pid
 out[key]={'id':pid,'league':'BRA2','name':r['name'],'clubId':club,'sourceIds':r['sourceIds'],'dob':dob,'role':r['role'],'siteMinutes':r['minutes'],'siteGames':r['games'],'siteGoals':r['goals'],'providerMinutes':mi,'providerGames':ga,'providerGoals':go,'providerAssists':ass,'espnId':eid,'fmId':fid,'fmProof':selected[0],'positions':selected[1],'dmAppearances':selected[2],'espnProof':hashlib.sha256(b).hexdigest(),'identity':identity,'values':values,'general':score,'stats':st}
 print(r['name'],score,selected[2],ga,mi,values)
json.dump({'model':model,'records':out},open(P/'candidates.json','w'),ensure_ascii=False,indent=2)
