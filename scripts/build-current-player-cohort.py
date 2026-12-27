"""Current 2026 cohort, no 2025 performance leakage. Preserve CBF and ESPN provenance."""
import collections,json,datetime,math,gzip
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'dist'
def read(s):return json.loads((D/s).read_text())
identity=read('identity-2026.json'); links=identity['links'];official=identity.get('officialProfiles',{});bios=read('biographies.json')['players']; market=read('market_injury.json')['players'];current=read('current-market-index.json')['players'];espn=read('espn-observations-2026-verified.json');clubs=read('clubs.json')['clubs'];pos=read('lineup-positions-2026.json')['lineups'];old=read('data.json')['players'];rolemap={r['id']:r.get('profile2026') for r in old}
macro={'G':'goleiro','D':'defensor','M':'meio-campista','F':'atacante'}
roles={'GOL':'Goalkeeper','CA':'Centre-Forward','SA':'Second Striker','PE':'Left Winger','PD':'Right Winger','LE':'Left-Back','LD':'Right-Back','ZE':'Centre-Back','ZD':'Centre-Back','ZC':'Centre-Back','ME':'Left Midfield','MD':'Right Midfield','MC':'Central Midfield','MO':'Attacking Midfield','VOL':'Defensive Midfield','MC-E':'Central Midfield','MC-D':'Central Midfield','VOL-E':'Defensive Midfield','VOL-D':'Defensive Midfield'}
market_enrichment={p['currentId']:p['observed'] for p in json.loads((D.parent/'docs/dcaribou-2026-market-enrichment.json').read_text())['updates']}
alternate=json.loads((D.parent/'docs/current-alternate-espn-2026.json').read_text());web_markets=json.loads((D.parent/'docs/market-profiles-2026-BRA2.json').read_text())['observations'];card_data=json.loads((D.parent/'docs/cbf-cards-2026.json').read_text())['rows']
crosswalk={r['cbfId']:r for r in json.load(gzip.open('/tmp/halftime-player-identity-crosswalk-2026.json.gz','rt'))['links']};groups=collections.defaultdict(list)
for file in (D/'historical-rosters').glob('*.json'):
 for key,r in json.loads(file.read_text()).items():
  if r['season']!=2026:continue
  club,_,lg=key.split('|');line={str(x['sourcePlayerId']):x for x in pos.get(key,{}).get('players',[])}
  for p in r['players']:
   if not isinstance(p.get('games'),(int,float)) or p['games']<=0:continue
   sid=str(p['sourceId']).removeprefix('cbf:');link=links.get(sid,{});o=official.get(sid,{});cw=crosswalk.get(sid,{});id=('cbf:'+sid) if cw.get('conflict') else str(cw.get('transfermarktId') or link.get('tm') or (p['id'] if p.get('tccLinked') else 'cbf:'+sid));bio=bios.get(id,{});birth=None if o.get('dobConflict') else o.get('dob') or link.get('dateOfBirth') or bio.get('dateOfBirth')
   try:
    dt=datetime.date.fromisoformat(str(birth)[:10]);ref=datetime.date(2026,12,26);age=ref.year-dt.year-((ref.month,ref.day)<(dt.month,dt.day))
   except:age=None
   record=espn.get(key+'|'+id);matched=record and record['games']==p.get('games') and (p.get('goals') is None or record['goals']==p.get('goals'))
   match=line.get(str(p['sourceId']));observedRole=roles.get(match.get('slot')) if match else None;role=observedRole
   role=role or (link.get('profilePosition') or {}).get('role') or bio.get('profile2026') or rolemap.get(id)
   if role not in roles.values():role=None
   m=(link.get('profilePosition') or {}).get('macro') or p.get('positionMacro') or (link.get('historicalMacro') or {}).get('macro')
   if role:
    m='G' if role=='Goalkeeper' else 'D' if 'Back' in role else 'F' if role in ['Centre-Forward','Second Striker','Left Winger','Right Winger'] else 'M'
   vals=[p.get('latestMarket'),current.get(id),market.get(id,{}).get('latestObserved'),market_enrichment.get(id),web_markets.get(id)]
   v=max([v for v in vals if v and v.get('date','').startswith('2026') and isinstance(v.get('value'),(int,float)) and v['value']>0],key=lambda x:x['date'],default=None)
   if cw.get('conflict'):v=None;age=None;role=roles.get(match.get('slot')) if match else None
   q={**p,'id':id,'clubId':club,'club':clubs.get(club,club),'name':link.get('name') or bio.get('name') or o.get('alias') or p['name'],'photo':link.get('photo') or bio.get('photo'),'role':role,'macro':macro.get(m),'age':age,'dateOfBirth':birth,'roleEvidence':'observed' if observedRole and observedRole==role else 'registered' if role else 'unknown','goals':p.get('goals') if p.get('goals') is not None else record['goals'] if matched else None,'goalsSource':'CBF' if p.get('goals') is not None else 'ESPN' if matched else None,'assists':record['assists'] if matched else None,'espn':record if matched else None,'market':v}
   groups[(id,lg)].append(q)
out=[]
for (id,lg),rows in groups.items():
 if not any(r.get('games',0)>0 for r in rows):continue
 best=max(rows,key=lambda x:x.get('minutes') or 0);role=best['role'];age=best['age'];price=best['market']
 def total(key):return sum(r[key] for r in rows) if all(isinstance(r.get(key),(int,float)) for r in rows) else None
 vals=[r['market'] for r in rows if r.get('market')];price=max(vals,key=lambda x:x['date'],default=None)
 espn_all=all(r['espn'] for r in rows if r.get('games',0)>0)
 shots=sum(r['espn']['shots'] for r in rows) if espn_all and all(isinstance(r['espn'].get('shots'),(int,float)) for r in rows) else None
 shots_on=sum(r['espn']['shotsOnTarget'] for r in rows) if espn_all and all(isinstance(r['espn'].get('shotsOnTarget'),(int,float)) for r in rows) else None
 def cardtotal(k):
  if espn_all and all(isinstance(r['espn'].get(k),(int,float)) for r in rows):return sum(r['espn'][k] for r in rows),'ESPN verified same games'
  ss=[card_data.get(lg+'|'+sid) for sid in set(r['sourceId'] for r in rows)]
  if ss and all(x is not None and isinstance(x.get(k),(int,float)) for x in ss) and sum(x['games'] for x in ss)==total('games'):return sum(x[k] for x in ss),'CBF verified same appearances'
  return None,None
 yellows,ys=cardtotal('yellows');reds,rs=cardtotal('reds')
 out.append({'id':id,'name':best['name'],'league':lg,'club':'; '.join(dict.fromkeys(r['club'] for r in rows)),'clubIds':list(dict.fromkeys(r['clubId'] for r in rows)),'macro':best['macro'],'role':role,'source':'current2026','season':2026,'roleEvidence':best['roleEvidence'],'age':age,'games':total('games'),'minutes':total('minutes'),'starts':total('starts'),'goals':total('goals'),'goalSources':list(dict.fromkeys(r['goalsSource'] for r in rows)),'assists':total('assists'),'shots':shots,'shotsOnTarget':shots_on,'yellows':yellows,'reds':reds,'cardSources':{'yellows':ys,'reds':rs},'espnAlternate':alternate.get(id+'|'+lg),'value':price['value'] if price else None,'valuationDate':price['date'] if price else None,'marketReference':price,'photo':best['photo'],'sourceIds':[r['sourceId'] for r in rows],'valid':True,'scores':None,'estimate':None,'fit':None,'current':True,'days':0,'scope':'CBF 2026; ESPN matched assists when available; no 2025 performance'})
# Baseline comparable local percentile on confirmed current macroposition and sufficient minutes, no imputation.
# This is not the newly proposed model or cross-league calibration.
peer=collections.defaultdict(list)
for r in out:
 if r['macro'] and r['macro']!='goleiro' and r['minutes'] and r['minutes']>=900 and r['games'] and all(isinstance(r.get(k),(int,float)) for k in ['goals','assists','starts']):
  r['rates']=[90*r['assists']/r['minutes'],90*r['goals']/r['minutes'],r['starts']/r['games']];peer[(r['league'],r['macro'])].append(r)
for group in peer.values():
 if len(group)<15:continue
 for r in group:
  r['scores']=[100*(sum(x['rates'][i]<r['rates'][i] for x in group)+.5*sum(x['rates'][i]==r['rates'][i] for x in group))/len(group) for i in range(3)];r['peers']=len(group);r['fit']=sum(a*b for a,b in zip(r['scores'],[.55,.35,.1]))
for r in out:r.pop('rates',None)
(D/'current-players-2026.json').write_text(json.dumps({'players':out,'method':'CBF by player+league+2026, clubs summed only across distinct roster rows; assists only if all club recortes corroborated; TM value date 2026. Exploratory local peer percentiles for complete >=900min records, no cross-league claim.'},ensure_ascii=False,separators=(',',':'))+'\n')
for lg in ['BRA1','BRA2']:
 r=[x for x in out if x['league']==lg];print(lg,len(r),'price',sum(x['value'] is not None for x in r),'role',sum(x['role'] is not None for x in r),'price+role+age',sum(bool(x['value'] and x['role'] and x['age']) for x in r),'scores',sum(x['scores'] is not None for x in r))
print('Pedro',[(x['name'],x['games'],x['minutes'],x['goals'],x['assists'],x['value'],x['scores']) for x in out if x['id']=='432895'])
