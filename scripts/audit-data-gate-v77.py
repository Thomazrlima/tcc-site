"""Freeze descriptive source coverage separately from original model cohorts.
No missing value imputation; count denominators by actual row scopes."""
import json,csv,collections
from pathlib import Path
D=Path('dist');P=Path('docs');L=D/'latam-data'
def read(p):return json.loads(Path(p).read_text())
def exists(x):return x is not None and isinstance(x,(int,float))
def metrics(rows):
 active=[r for r in rows if exists(r.get('games')) and r['games']>0]
 n=len(rows);a=len(active)
 cnt={'rows':n,'active':a,'minutes_known':sum(exists(r.get('minutes'))for r in rows),'games_known':sum(exists(r.get('games'))for r in rows),'position_known':sum(bool(r.get('position'))for r in rows),'goals_known':sum(exists(r.get('goals'))for r in rows),'assists_known':sum(exists(r.get('assists'))for r in rows),'dated_market_known':sum(bool(r.get('market'))for r in rows),'active_minutes':sum(exists(r.get('minutes'))for r in active),'active_position':sum(bool(r.get('position'))for r in active),'active_goals':sum(exists(r.get('goals'))for r in active),'active_assists':sum(exists(r.get('assists'))for r in active),'active_market':sum(bool(r.get('market'))for r in active),'active_min_goals_assists':sum(all(exists(r.get(k))for k in ['minutes','goals','assists']) and r['minutes']>0 for r in active),'active_min_goals_assists_market':sum(all(exists(r.get(k))for k in ['minutes','goals','assists'])and r['minutes']>0 and bool(r.get('market'))for r in active)}
 cnt.update(market_active_pct=round(100*cnt['active_market']/a,1)if a else None,minutes_active_pct=round(100*cnt['active_minutes']/a,1)if a else None)
 return cnt
def league_row(r,y):
 return {'games':r[4]if len(r)>4 else None,'minutes':r[3]if len(r)>3 else None,'goals':r[6]if len(r)>6 else None,'assists':r[7]if len(r)>7 else None,'position':r[8]if len(r)>8 else None,'market':len(r)>14 and isinstance(r[13],(int,float))and r[13]>0 and str(r[14]).startswith(str(y)+'-')}
idx=read(L/'index.json');bio=read(D/'biographies.json')['players'];out=[]
for c in idx['coverage']:
 l,y=c['league'],c['year']
 if not c.get('file'):continue
 rs=read(L/c['file']);out.append({'league':l,'year':y,'view':'primary','source':c['source'],'scope':c.get('scope')or 'recorte do provedor','ranking_validated':bool(c.get('rankingValidated',False)),**metrics([league_row(r,y)for r in rs])})
 if c.get('secondaryCoverage') and c['secondaryCoverage'].get('file'):
  a=c['secondaryCoverage'];rs=read(L/a['file']);out.append({'league':l,'year':y,'view':'secondary','source':a['source'],'scope':a.get('scope')or 'recorte do provedor','ranking_validated':False,**metrics([league_row(r,y)for r in rs])})
 for i,a in enumerate(c.get('archivedViews',[]),1):
  if a.get('file') and (L/a['file']).exists():
   rs=read(L/a['file']);out.append({'league':l,'year':y,'view':'archive_'+str(i),'source':a['source'],'scope':'Fonte preservada; '+(a.get('scope')or 'recorte legado'),'ranking_validated':False,**metrics([league_row(r,y)for r in rs])})
# Original TCC rows are separate from all descriptive competition files; dates and model
# reference periods retained and cannot be summed with those rows.
groups=collections.defaultdict(list)
for p in bio.values():
 for h in p.get('history',[]):
  y=h['season'];l=h['league']
  if y>2025:continue
  groups[l,y].append({'games':h.get('games'),'minutes':h.get('minutes'),'goals':h.get('goals'),'assists':h.get('assists'),'position':h.get('macro'),'market':isinstance(h.get('value'),(int,float))and h['value']>0 and str(h.get('valuationDate')or '').startswith(str(y)+'-')})
for (l,y),a in groups.items():out.append({'league':l,'year':y,'view':'original_TCC','source':'TCC frozen sample','scope':'athlete-league-season historical original, not club roster','ranking_validated':False,**metrics(a)})
for l in ['BRA1','BRA2']:
 a=[p for p in read(D/'current-players-2026.json')['players']if p['league']==l]
 rows=[{'games':p.get('games'),'minutes':p.get('minutes'),'goals':p.get('goals'),'assists':p.get('assists'),'position':p.get('role')or p.get('macro'),'market':isinstance(p.get('value'),(int,float))and p['value']>0 and str(p.get('valuationDate')or '').startswith('2026-')}for p in a]
 out.append({'league':l,'year':2026,'view':'current_CBF_ESPN_cohort','source':'CBF + verified ESPN; dated TM','scope':'athlete-league-season current cohort; multiple club rows combined with evidence','ranking_validated':False,**metrics(rows)})
for l in ['ARG','CLPD','PER1']:
 a=[p for p in read(D/'current-latam-tactical-2026.json')['players']if p['league']==l]
 rows=[{'games':p.get('games'),'minutes':p.get('minutes'),'goals':p.get('goals'),'assists':p.get('assists'),'position':p.get('role')or p.get('macro'),'market':isinstance(p.get('value'),(int,float))and p['value']>0 and str(p.get('valuationDate')or '').startswith('2026-')}for p in a]
 out.append({'league':l,'year':2026,'view':'current_tactical_cohort','source':'ESPN + dated TM','scope':'observed regular phase(s), same scope and persistent ID; >=900 minutes','ranking_validated':False,**metrics(rows)})
out.sort(key=lambda x:(x['league'],x['year'],x['view']))
(P/'data-coverage-matrix-v77.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
with (P/'data-coverage-matrix-v77.csv').open('w',encoding='utf8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
for r in out:
 if r['year']==2026 and r['view']in ['primary','current_CBF_ESPN_cohort'] and not (r['league']in ['BRA1','BRA2'] and r['view']=='primary'):
  print(r['league'],r['active'],r['active_market'],r['market_active_pct'],r['active_min_goals_assists'],r['active_min_goals_assists_market'])
print('coverage rows',len(out),'league-years',len({(x['league'],x['year'])for x in out}))
