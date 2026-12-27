"""Attach separately scoped complete ESPN recortes to verified single-club CBF players."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'dist';f=ROOT/'docs/current-alternate-espn-2026.json';old=json.loads(f.read_text())
current=json.loads((D/'current-players-2026.json').read_text())['players'];cohort={(sid.removeprefix('cbf:'),r['league']):r for r in current for sid in r['sourceIds']}
n=0
for line in Path('/tmp/halftime-espn-alternate-2026.jsonl').read_text().splitlines():
 try:r=json.loads(line)
 except:continue
 if not r['valid']:continue
 row=cohort.get((r['cbfId'],r['league']))
 if not row or row['clubIds']!=[r['clubId']]:continue
 key=row['id']+'|'+r['league']
 old.setdefault(key,{**r,'season':2026,'scopeMatched':False,'note':'ESPN complete regular recorte only; CBF kept separately; no mixing of minutes or numerators'});n+=1
f.write_text(json.dumps(old,ensure_ascii=False,separators=(',',':'))+'\n')
print('alternate scopes applied',n,'total',len(old))
