"""Merge verified ESPN Core rates/counts into their original ESPN scope, never CBF.
Run after collection; source evidence is auditable in local JSONL and aggregate counts.
"""
from pathlib import Path
import json,collections,hashlib
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'dist/espn-observations-2026-verified.json';raw=Path('/tmp/halftime-espn-verified-micro-v74.jsonl')
records=json.loads(p.read_text());attempts={}
for l in raw.read_text().splitlines():
 try:
  a=json.loads(l);attempts[a['key']]=a
 except ValueError:pass
mapping={'minutes':'minutes','starts':'starts','totalPasses':'passes','accuratePasses':'accuratePasses','touches':'touches','duelsWon':'duelsWon','duelsLost':'duelsLost','duels':'duels','recoveries':'recoveries','progressiveCarries':'progressiveCarries','touchesInOppBox':'touchesInOppBox','effectiveTackles':'tackles','totalTackles':'tacklesAttempted','interceptions':'interceptions','blockedShots':'blocks','totalClearance':'clearances','shotAssists':'shotAssists','bigChanceCreated':'bigChancesCreated','bigChanceMissed':'bigChancesMissed','totalCrosses':'crosses','accurateCrosses':'accurateCrosses','totalLongBalls':'longBalls','accurateLongBalls':'accurateLongBalls','saves':'saves','goalsConceded':'goalsConceded','cleanSheet':'cleanSheets','shotsFaced':'shotsFaced','bigChanceSaves':'bigChanceSaves'}
counts=collections.defaultdict(collections.Counter)
for k,a in attempts.items():
 lg=k.split('|')[2];counts[lg]['attempts']+=1
 if not a['valid']:counts[lg]['rejected']+=1;continue
 r=records.get(k)
 if not r or str(r['espnId'])!=a['espnId']:counts[lg]['identity_mismatch']+=1;continue
 s=a['stats']
 if [s.get('appearances'),s.get('totalGoals'),s.get('goalAssists')]!=[r['games'],r['goals'],r['assists']]:counts[lg]['scope_mismatch']+=1;continue
 if not isinstance(s.get('minutes'),(float,int)) or not 0<s['minutes']<=130*r['games']:counts[lg]['invalid_minutes']+=1;continue
 for source,target in mapping.items():
  v=s.get(source)
  if isinstance(v,(int,float)) and v>=0:r[target]=v;counts[lg][target]+=1
 r.update(microSource=a['source'],microCollectedAt=a['collectedAt'],microScope='ESPN Core season 2026 type 1; appearances, goals and assists match verified ESPN roster. Rates use ESPN minutes only.')
 counts[lg]['valid']+=1
p.write_text(json.dumps(records,ensure_ascii=False,separators=(',',':'))+'\n')
out={'method':'Verified persistent identities only. ESPN Core appearances/goals/assists agree with verified roster; all micro stats retain ESPN minutes. Absent fields null; zero not assumed from absent. Source-limited peer metrics with no variation do not create rankings. No mixing with CBF exposure.','source_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'counts':counts,'attempts':len(attempts),'valid':sum(c['valid'] for c in counts.values()),'remaining':sum(not isinstance(r.get('minutes'),(int,float)) for r in records.values())}
(ROOT/'docs/espn-verified-micro-v74-audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False))
