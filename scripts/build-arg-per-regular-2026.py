"""Build league-season REGULAR phase totals without corrupting club-roster recortes.
Current roster is the candidate universe, not all players during the calendar year.
No claims about club-specific stats or playoffs; incomplete rows keep null totals."""
import collections,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist'/'latam-data'
observations={}
for line in Path('/tmp/halftime-arg-per-phases-2026.jsonl').read_text().splitlines():
 try:r=json.loads(line)
 except:continue
 observations[r['league'],str(r['espnId'])]=r
source=json.loads((ROOT/'docs/espn-latam-roster-2026.json').read_text())
active={(r['league'],str(r['id']))for r in source if r['league'] in ('ARG','PER1') and (r.get('games')or 0)>0}
assert set(observations)==active, f'Incomplete phase collector: {len(observations)}/{len(active)}'
idx=json.loads((D/'index.json').read_text());reports=[]
for lg in ('ARG','PER1'):
 oldfile=lg+'-2026-espn-observado.json';raw=json.loads((D/oldfile).read_text());output=[];used=0
 for r in raw:
  rr=list(r);o=observations.get((lg,str(r[0]).removeprefix('espn:')))
  complete=bool(o and o['complete'])
  if complete:
   p=o['regular'];rr[3:8]=[p['minutes'],p['appearances'],p['starts'],p['totalGoals'],p['goalAssists']];used+=1
  else:rr[3:8]=[None]*5
  # Explicit descriptor: league regular total; club is the current-roster label only.
  rr.append('regular_league_complete' if complete else 'regular_league_missing')
  output.append(rr)
 scope='Fases regulares Apertura e Clausura; totais por atleta na liga, sem playoffs; clube cadastrado, não recorte de clube'
 file=lg+'-2026-espn-regular.json';(D/file).write_text(json.dumps(output,ensure_ascii=False,separators=(',',':'))+'\n')
 old=next(x for x in idx['coverage']if x['league']==lg and x['year']==2026)
 old.update(file=file,minutesObserved=sum(r[3] is not None for r in output),gamesObserved=sum(r[4] is not None for r in output),activeObserved=sum((r[4] or 0)>0 for r in output),min900=sum((r[3]or 0)>=900 for r in output),scope=scope,regularPhaseTotals=True,clubFile=oldfile,rankingValidated=False)
 reports.append({'league':lg,'rosterRows':len(output),'activeRequested':sum(k[0]==lg for k in active),'completeRegular':used,'incompleteRegular':sum(k[0]==lg for k in active)-used,'clubDataPreserved':oldfile})
(D/'index.json').write_text(json.dumps(idx,ensure_ascii=False,separators=(',',':'))+'\n')
(ROOT/'docs/arg-per-regular-v61.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(reports,ensure_ascii=False))
