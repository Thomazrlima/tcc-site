"""Normalize club styles on all 480 completed Argentine regular fixtures, verified both phases."""
import json,collections,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist'
catalog=json.loads((D/'current-club-catalog-2026.json').read_text())['clubs']
clubs={v['teamId']:k for k,v in catalog.items()if v['league']=='ARG'}
events={r['id']:r for r in map(json.loads,Path('/tmp/halftime-arg-2026-boxscores.jsonl').read_text().splitlines())}
assert len(events)==480 and all(r['valid']for r in events.values()) and collections.Counter(r['phase']for r in events.values())=={'1':240,'6':240}
by=collections.defaultdict(list)
for e in events.values():
 score={r['id']:float(r['score']['value']if isinstance(r['score'],dict)else r['score'])for r in e['teams']}
 assert len(score)==2 and set(score)==set(e['stats'])
 for tid,s in e['stats'].items():
  op=next(k for k in score if k!=tid);by[tid].append({**s,'goals':score[tid],'goalsAgainst':score[op],'shotsAgainst':e['stats'][op]['totalShots'],'phase':e['phase']})
assert set(by)==set(clubs) and all(len(v)==32 and collections.Counter(z['phase']for z in v)=={'1':16,'6':16}for v in by.values())
out={}
for tid,rr in by.items():
 def total(k):return sum(x[k]for x in rr)if all(isinstance(x.get(k),(int,float))for x in rr)else None
 def avg(k):v=total(k);return v/len(rr)if v is not None else None
 out[tid]={'possession':avg('possessionPct'),'shots':avg('totalShots'),'shotsAgainst':avg('shotsAgainst'),'finishing':100*total('goals')/total('totalShots'),'passAccuracy':100*total('accuratePasses')/total('totalPasses'),'goalsFor':avg('goals'),'goalsAgainst':avg('goalsAgainst'),'passes':avg('totalPasses'),'crosses':avg('totalCrosses'),'longBalls':avg('totalLongBalls'),'tackles':avg('effectiveTackles'),'interceptions':avg('interceptions'),'recoveries':None,'duelsWon':None,'bigChances':None}
p=D/'espn-team-style-2026.json';x=json.loads(p.read_text());profiles=x['profiles']
for tid,metrics in out.items():
 cid=clubs[tid];m={}
 for k,v in metrics.items():
  peers=[a[k]for a in out.values()if a[k]is not None];pct=100*(sum(q<v for q in peers)+.5*sum(q==v for q in peers))/len(peers)if v is not None and len(peers)==30 else None
  m[k]={'value':round(v,3)if v is not None else None,'n':32,'percentile':round(pct,2)if pct is not None else None,'peers':len(peers)}
 profiles[cid+'|2026|ARG']={'clubId':cid,'league':'ARG','season':2026,'matches':32,'source':'ESPN boxscore por partida','sourceUrl':f'https://site.api.espn.com/apis/site/v2/sports/soccer/arg.1/teams/{tid}/schedule?season=2026','period':['2026-01-01','2026-12-26'],'scope':'Apertura e Clausura regulares; 16+16 jogos; 480 de 480 partidas válidas','metrics':m,'formations':{},'formationMatches':0}
p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n');boca=profiles['189|2026|ARG'];print('30 clubs, 480 matches. Boca',boca['metrics'])
