"""Use hash-pinned TM registered role only on verified ID, not observed tactical use."""
import json,csv,gzip,hashlib,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist';src=Path('/tmp/tcc-scouting-data/players.csv.gz')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='d22e407981d5b51a79bf8ff59835729f3526f7dc3495a6d8ed2f852ed2e86403'
p=D/'identity-2026.json';i=json.loads(p.read_text());links=i['links'];roles={}
with gzip.open(src,'rt') as f:
 for r in csv.DictReader(f):roles[r['player_id']]=r
cohort=json.loads((D/'current-players-2026.json').read_text())['players']
macs=collections.defaultdict(set)
for a in cohort:
 for sid in a.get('sourceIds',[]):
  if a.get('macro'):macs[sid.removeprefix('cbf:')].add({'goleiro':'G','defensor':'D','meio-campista':'M','atacante':'F'}[a['macro']])
allowed={'Goalkeeper','Centre-Back','Centre-Forward','Central Midfield','Defensive Midfield','Right-Back','Left-Back','Attacking Midfield','Left Winger','Right Winger','Left Midfield','Right Midfield','Second Striker'}
def macro(role):
 return 'G' if role=='Goalkeeper' else 'D' if 'Back' in role else 'F' if role in ('Left Winger','Right Winger','Centre-Forward','Second Striker') else 'M'
audit=[]
for sid,l in links.items():
 tm=str(l.get('tm')or '')
 if not tm or sid not in macs or l.get('profilePosition',{}).get('role'):continue
 r=roles.get(tm,{});role=r.get('sub_position')
 if role not in allowed or r.get('last_season') not in ('2025','2026'):continue
 m=macro(role)
 if macs[sid] and macs[sid]!={m}:continue
 l['profilePosition']={'role':role,'macro':m,'type':'cadastro','year':2026,'source':'Transfermarkt cadastro congelado 2026-07-06; função cadastrada, não observação de partida','sourceUrl':r['url']}
 audit.append({'cbfId':sid,'tmId':tm,'role':role,'macro':m,'source':r['url'],'snapshot':'2026-07-06'})
p.write_text(json.dumps(i,ensure_ascii=False,separators=(',',':'))+'\n')
(ROOT/'docs/tm-position-registry-v61.json').write_text(json.dumps({'count':len(audit),'rows':audit},ensure_ascii=False,separators=(',',':'))+'\n')
print('registered compatible fine roles',len(audit))
