"""Build descriptive 2026 league browsing from observed ESPN rosters.
Never treat split-phase totals as annual ranking data. Freeze reconciliation checkpoint,
display minutes only when exact roster/core scope agreement was established.
"""
import json,collections,gzip,csv,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'docs';OUT=ROOT/'dist'/'latam-data'
roster=json.loads((D/'espn-latam-roster-2026.json').read_text());markets=json.loads((D/'espn-latam-market-2026.json').read_text());match={(r['league'],r['espnId']):r for r in markets['matches']};rows=collections.defaultdict(list);minutes={}
for p in list(D.glob('espn-latam-minutes-2026-*.jsonl')):
 for l in p.read_text().splitlines():
  try:
   r=json.loads(l)
   if r.get('validated'):minutes[r['league'],r['espnId']]=r
  except json.JSONDecodeError:pass
pilot=json.loads((D/'espn-latam-minutes-pilot-2026.json').read_text())
for r in pilot['rows']:
 if r.get('validated') and (r['league'],r['id']) not in minutes:
  minutes[r['league'],r['id']]={'minutes':r['core']['minutes'],'starts':r['core']['starts'],'games':r['games'],'goals':r['goals'],'assists':r['assists'],'teamId':r['teamId']}
photos={};roles={};allowed={'Goalkeeper','Centre-Back','Centre-Forward','Central Midfield','Defensive Midfield','Right-Back','Left-Back','Attacking Midfield','Left Winger','Right Winger','Left Midfield','Right Midfield','Second Striker'}
with gzip.open('/tmp/halftime-salimt-v30.csv.gz','rt',encoding='utf8') as f:
 for r in csv.DictReader(f):
  if r['player_image_url'].startswith('https://'):photos[r['player_id']]=r['player_image_url']
  role=r['position'].split(' - ')[-1]
  if role in allowed:roles[r['player_id']]=(role,'Transfermarkt · cadastro out/2025')
with gzip.open('/tmp/tcc-scouting-data/players.csv.gz','rt',encoding='utf8') as f:
 for r in csv.DictReader(f):
  if r['image_url'].startswith('https://'):photos[r['player_id']]=r['image_url']
  if r['sub_position'] in allowed:roles[r['player_id']]=(r['sub_position'],'Transfermarkt · cadastro jul/2026')
for r in roster:
 lg=r['league'];key=lg,r['id'];m=match.get(key,{});v=m.get('market');mm=minutes.get(key)
 if mm and mm.get('teamId')!=r['teamId']:mm=None
 macro={'G':'G','GK':'G','D':'D','M':'M','F':'F'}.get(r['macro'])
 photo=photos.get(m.get('tmId'));role,roleSource=roles.get(m.get('tmId'),(None,None));rm='G' if role=='Goalkeeper' else 'D' if role and 'Back' in role else 'F' if role in ['Centre-Forward','Second Striker','Left Winger','Right Winger'] else 'M' if role else None
 if macro and rm and macro!=rm:role=roleSource=None
 rows[lg].append(['espn:'+r['id'],r['name'],r['club'],mm['minutes'] if mm else None,r['games'],mm.get('starts') if mm else None,r['goals'],r['assists'],macro,None,None,None,photo,v['value'] if v else None,v['date'] if v else None,role,m.get('tmId'),roleSource,r.get('dob')])
idx=json.loads((OUT/'index.json').read_text());idx['leagues'].update({'ARG':'Argentina · Primera División','CLPD':'Chile · Primera División','PER1':'Peru · Liga 1'})
report=[]
for lg,rs in rows.items():
 file=lg+'-2026-espn-observado.json';(OUT/file).write_text(json.dumps(rs,ensure_ascii=False,separators=(',',':'))+'\n')
 stat={'league':lg,'year':2026,'name':idx['leagues'][lg],'rows':len(rs),'players':len(set(r[0]for r in rs)),'file':file,'source':'ESPN','minutesObserved':sum(r[3] is not None for r in rs),'gamesObserved':sum(r[4] is not None for r in rs),'activeObserved':sum((r[4] or 0)>0 for r in rs),'marketObserved':sum(r[13] is not None for r in rs),'min900':sum(isinstance(r[3],(int,float))and r[3]>=900 for r in rs),'scope':'Apertura 2026 (segundo semestre)' if lg=='MEX1' else 'Recorte de fases ESPN' if lg in ['ARG','PER1','COL1','ECU1'] else 'Temporada ESPN' if lg=='CLPD' else 'Elenco ESPN sem estatísticas','rankingValidated':False}
 idx['coverage']=[x for x in idx['coverage'] if not(x['league']==lg and x['year']==2026)]+[stat];report.append(stat)
(OUT/'index.json').write_text(json.dumps(idx,ensure_ascii=False,separators=(',',':'))+'\n')
(D/'espn-latam-observed-publication.json').write_text(json.dumps({'collectedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'coverage':report,'source':'ESPN roster plus core where reconciled; actual Transfermarkt dated assessment through public frozen snapshot on exact identity; notes show incomplete scope. Not validated rankings.'},ensure_ascii=False,indent=2)+'\n')
print([(r['league'],r['rows'],r['minutesObserved'],r['marketObserved'],r['scope'])for r in report])
