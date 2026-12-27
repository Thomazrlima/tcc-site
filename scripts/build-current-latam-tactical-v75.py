"""Normalize verified 2026 ESPN observations from supported league-calibration domains.
Club assignment requires a unique exact source-name mapping, player linkage requires TM ID and DOB.
Regular phases remain separate in provenance; unidentified, ambiguous or partial cases stay descriptive.
"""
from pathlib import Path
import datetime,json,collections,hashlib
R=Path(__file__).resolve().parents[1];D=R/'dist';L=D/'latam-data';raw=Path('/tmp/halftime-latam-tactical-v75.jsonl')
cache={}
for line in raw.read_text().splitlines():
 try:a=json.loads(line);cache[(a['league'],a['espnId'])]=a
 except ValueError:pass
idx=json.loads((L/'index.json').read_text());clubs=json.loads((D/'current-club-catalog-2026.json').read_text())['clubs'];mapping=collections.defaultdict(list)
for k,c in clubs.items():mapping[(c['league'],str(c.get('sourceName') or ''))].append((k,c['name']))
macro={'F':'atacante','M':'meio-campista','D':'defensor','G':'goleiro'}
cols={'minutes':'minutes','starts':'starts','totalPasses':'passes','accuratePasses':'accuratePasses','touches':'touches','duelsWon':'duelsWon','duelsLost':'duelsLost','duels':'duels','recoveries':'recoveries','progressiveCarries':'progressiveCarries','touchesInOppBox':'touchesInOppBox','effectiveTackles':'tackles','totalTackles':'tacklesAttempted','interceptions':'interceptions','blockedShots':'blocks','totalClearance':'clearances','shotAssists':'shotAssists','bigChanceCreated':'bigChancesCreated','bigChanceMissed':'bigChancesMissed','totalCrosses':'crosses','accurateCrosses':'accurateCrosses','totalLongBalls':'longBalls','accurateLongBalls':'accurateLongBalls','saves':'saves','goalsConceded':'goalsConceded','cleanSheet':'cleanSheets','shotsFaced':'shotsFaced','bigChanceSaves':'bigChanceSaves','totalShots':'shots','shotsOnTarget':'shotsOnTarget','foulsCommitted':'foulsCommitted','foulsSuffered':'foulsSuffered','yellowCards':'yellows','redCards':'reds'}
out=[];obs={};counts=collections.defaultdict(collections.Counter);base=json.loads((D/'current-players-2026.json').read_text())['players'];base_ids={str(r['id']) for r in base}
for c in idx['coverage']:
 lg=c['league']
 if c['year']!=2026 or lg not in ['ARG','PER1','CLPD']:continue
 for row in json.loads((L/c['file']).read_text()):
  if len(row)<19 or not str(row[0]).startswith('espn:'):continue
  a=cache.get((lg,str(row[0]).split(':')[1]));z=counts[lg]
  if not a:continue
  z['attempted']+=1
  if not a['valid']:z['rejected_scope']+=1;continue
  if str(a['tmId'])!=str(row[16]) or not row[15] or row[8] not in macro:z['identity_role_missing']+=1;continue
  if str(row[16]) in base_ids:z['simultaneous_Brazil_identity']+=1;continue
  mm=mapping.get((lg,row[2]),[])
  if len(mm)!=1:z['club_unmatched']+=1;continue
  cid,club=mm[0];id=str(row[16]);s=a['totals']
  if [s.get(k) for k in ['minutes','appearances','totalGoals','goalAssists']]!=[row[i] for i in [3,4,6,7]]:z['scope_changed']+=1;continue
  try:dob=datetime.date.fromisoformat(row[18]);end=datetime.date(2026,12,26);age=end.year-dob.year-((end.month,end.day)<(dob.month,dob.day))
  except (TypeError,ValueError):z['dob_unavailable']+=1;continue
  if not 14<=age<=55:z['invalid_age']+=1;continue
  sources=[v['source'] for v in a['observations']];scope='ESPN · fases regulares conciliadas (sem mata-mata)' if len(sources)>1 else 'ESPN · fase regular observada'
  market={'value':row[13],'date':row[14],'source':'Transfermarkt · avaliação datada da temporada','sourceUrl':f'https://www.transfermarkt.com/spieler/profil/spieler/{id}','name':row[1]} if isinstance(row[13],(int,float)) and row[13]>0 and str(row[14]).startswith('2026') else None
  r={'id':id,'sourceIds':[row[0]],'name':row[1],'league':lg,'club':club,'clubIds':[cid],'macro':macro[row[8]],'role':row[15],'roleEvidence':'registered','age':age,'dateOfBirth':row[18],'season':2026,'current':True,'source':'current2026espn','valid':True,'days':0,'games':row[4],'minutes':row[3],'goals':row[6],'assists':row[7],'starts':s.get('starts'),'shots':s.get('totalShots'),'shotsOnTarget':s.get('shotsOnTarget'),'yellows':s.get('yellowCards'),'reds':s.get('redCards'),'photo':row[12],'value':market['value'] if market else None,'valuationDate':market['date'] if market else None,'marketReference':market,'scope':scope,'sourceUrls':sources}
  o={'espnId':a['espnId'],'tmId':id,'season':2026,'games':r['games'],'goals':r['goals'],'assists':r['assists'],'source':sources[0],'sourceUrls':sources,'microSource':sources[0],'microScope':scope,'microCollectedAt':a['collectedAt'],'identityEvidence':'Persistent Transfermarkt ID with DOB and ESPN row; unique club/source and matching regular-season exposure'}
  for k,v in cols.items():
   if isinstance(s.get(k),(int,float)) and s[k]>=0:o[v]=s[k]
  if r['role']=='Goalkeeper' and isinstance(o.get('saves'),(int,float)) and isinstance(o.get('goalsConceded'),(int,float)) and o['saves']+o['goalsConceded']>0:
   r['keeper2026']={**{k:o.get(k) for k in ['games','minutes','saves','goalsConceded','cleanSheets','passes','accuratePasses','shotsFaced']},'valid':True,'season':2026,'source':sources[0],'sourceUrls':sources,'scope':scope,'savePct':100*o['saves']/(o['saves']+o['goalsConceded'])}
  out.append(r);obs[cid+'|2026|'+lg+'|'+id]=o;z['accepted']+=1;z['priced']+=bool(market)
# Do not silently count a player in two leagues in the comparison universe.
dups=collections.Counter(r['id'] for r in out);out=[r for r in out if dups[r['id']]==1];obs={k:v for k,v in obs.items() if dups[v['tmId']]==1}
report={'method':'Identified current ESR Core observations, only regular phase(s) matching official ESPN games/minutes/goals/assists and unique persistent TM id with source club. No previous source value carried into 2026; current registration role is not observed match position. Exclude ambiguous cross-league identity. No weights for unsupported leagues.','counts':counts,'rows':len(out),'priced':sum(bool(r['marketReference']) for r in out),'excluded_duplicate_ids':sum(v for v in dups.values() if v>1),'source_sha256':hashlib.sha256(raw.read_bytes()).hexdigest()}
(D/'current-latam-tactical-2026.json').write_text(json.dumps({'players':out,'observations':obs,'method':report['method']},ensure_ascii=False,separators=(',',':'))+'\n')
(R/'docs/current-latam-tactical-v75-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False))
