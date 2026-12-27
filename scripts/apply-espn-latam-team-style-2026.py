"""Publish only team aggregate scopes whose appearances agree with league format.
Peru/Mexico phase aggregates were identical across the two different phase IDs, 
Colombia/Ecuador counts exceeded their requested phase and Argentina returned partial games.
No duplicate phase sum is used. Chile 30 regular games validated; future match-boxscore
validated other leagues may append separately."""
import json,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist'
rows=[json.loads(l)for l in Path('/tmp/halftime-espn-latam-team-style-2026.jsonl').read_text().splitlines()if l.strip()]
p=D/'espn-team-style-2026.json';x=json.loads(p.read_text());allprofiles=x['profiles']
valid=[r for r in rows if r['league']=='CLPD' and r.get('matches')==30 and 'raw'in r]
assert len(valid)==16
for r in valid:
 metrics={}
 for k,v in r['raw'].items():
  values=[q['raw'][k]for q in valid if q['raw'].get(k)is not None]
  pct=100*(sum(s<v for s in values)+.5*sum(s==v for s in values))/len(values)if v is not None and len(values)>=12 else None
  metrics[k]={'value':round(v,3)if v is not None else None,'n':r['matches'],'percentile':round(pct,2)if pct is not None else None,'peers':len(values)}
 allprofiles[r['clubId']+'|2026|CLPD']={'clubId':r['clubId'],'league':'CLPD','season':2026,'matches':30,'metrics':metrics,'source':'ESPN Core','sourceUrl':r['phases'][0]['source'],'period':['2026-01-01','2026-12-26'],'scope':'Regular season · 30 games','formations':{},'formationMatches':0}
p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')
summary=collections.Counter()
for r in rows:
 if r['league']=='CLPD' and r.get('matches')==30:reason='accepted'
 elif len(r['phases'])==2 and all(q['valid']for q in r['phases'])and r['phases'][0]['stats']==r['phases'][1]['stats']:reason='identical phase aggregates'
 else:reason='phase matches incomplete or contaminated'
 summary[(r['league'],reason)]+=1
(ROOT/'docs/espn-latam-team-style-v62-audit.json').write_text(json.dumps([{'league':k[0],'reason':k[1],'clubs':v}for k,v in sorted(summary.items())],indent=2)+'\n')
print(dict(summary))
