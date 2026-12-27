"""Exploratory paired-player league translation, using only observed scoped rows.
No uniform league multiplier; disconnected/uncertain domains are not promoted.
"""
from pathlib import Path
import json,collections,datetime
import numpy as np,pandas as pd
from sklearn.linear_model import Ridge
from scipy.stats import spearmanr
R=Path(__file__).resolve().parents[1];D=R/'dist';P=R/'docs';L=D/'latam-data'
bio=json.loads((D/'biographies.json').read_text())['players'];index=json.loads((L/'index.json').read_text())
def finite(x):return isinstance(x,(float,int)) and np.isfinite(x)
rows=[];old={'BRA1','BRA2','ARG','CLPD','PER1'}
for id,p in bio.items():
 for h in p['history']:
  if h['season']>2025 or h['league']not in old or len(h.get('clubs',[]))!=1 or h.get('macro')not in ['atacante','meio-campista','defensor']:continue
  if not all(finite(h.get(k))for k in ['minutes','age']) or h['minutes']<450:continue
  rows.append(dict(id=str(id),year=h['season'],league=h['league'],macro=h['macro'],age=h['age'],minutes=h['minutes'],goals=h.get('goals'),assists=h.get('assists'),source='original TCC'))
# Exact match-level historical views 2020–25, ≥90% club match coverage.
macro={'F':'atacante','M':'meio-campista','D':'defensor'}
for c in index['coverage']:
 if c['year']not in range(2020,2026)or c['league']not in ['MEX1','COL1','ECU1','BOL1','URU1']:continue
 v=c if c.get('source')=='ESPN' and str(c.get('file','')).endswith('-espn-partidas.json')else c.get('secondaryCoverage',{})
 if v.get('source')!='ESPN' or not str(v.get('file','')).endswith('-espn-partidas.json'):continue
 for r in json.loads((L/v['file']).read_text()):
  if len(r)<19 or not r[16]or not r[18]or r[8]not in macro or not finite(r[3])or r[3]<450 or not finite(r[9])or not r[10]or r[9]/r[10]<.9:continue
  try:age=c['year']-datetime.date.fromisoformat(r[18]).year
  except:continue
  rows.append(dict(id=str(r[16]),year=c['year'],league=c['league'],macro=macro[r[8]],age=age,minutes=r[3],goals=r[6],assists=r[7],source='ESPN match census'))
# Official AUF 1A records carry minutes and goals, not assists; no imputation.
for c in index['coverage']:
 if c['league']!='URU1' or c['year'] not in range(2020,2026) or c.get('source')!='AUF':continue
 for r in json.loads((L/c['file']).read_text()):
  if len(r)<19 or not r[16] or not str(r[16]).isdigit() or not r[18] or r[8] not in macro or not finite(r[3]) or r[3]<450:continue
  try:age=c['year']-datetime.date.fromisoformat(r[18]).year
  except:continue
  if not 15<=age<=50:continue
  rows.append(dict(id=str(r[16]),year=c['year'],league=c['league'],macro=macro[r[8]],age=age,minutes=r[3],goals=r[6],assists=None,source='AUF official'))
# Observed 2026 current league-season; no ranking estimate or imputation.
for r in json.loads((D/'current-players-2026.json').read_text())['players']+json.loads((D/'current-latam-tactical-2026.json').read_text())['players']:
 if len(r['clubIds'])!=1 or r['macro']not in macro.values():continue
 a=r.get('espnAlternate') if r.get('assists') is None and r.get('espnAlternate') else None
 d={**r,**{k:a.get(k)for k in ('minutes','goals','assists')} }if a and finite(a.get('minutes')) and finite(a.get('goals')) and finite(a.get('assists'))else r
 if not finite(d.get('minutes'))or d['minutes']<450 or not finite(r.get('age')):continue
 rows.append(dict(id=str(r['id']),year=2026,league=r['league'],macro=r['macro'],age=r['age'],minutes=d['minutes'],goals=d.get('goals'),assists=d.get('assists'),source='current verified cohort'))
# Expanded 2026 descriptive league matches, exact linked TM IDs and known source minutes.
for c in index['coverage']:
 if c['year']!=2026 or c['league']not in ['MEX1','COL1','ECU1','BOL1','URU1']:continue
 for r in json.loads((L/c['file']).read_text()):
  if len(r)<19 or not r[16]or not r[18]or r[8]not in macro or not finite(r[3])or r[3]<450:continue
  if c['league']=='BOL1' and(not finite(r[9])or not r[10]or r[9]/r[10]<.9):continue
  try:age=2026-datetime.date.fromisoformat(r[18]).year
  except:continue
  rows.append(dict(id=str(r[16]),year=2026,league=c['league'],macro=macro[r[8]],age=age,minutes=r[3],goals=r[6],assists=r[7],source=c['source']+' observed'))
by=collections.defaultdict(list)
for r in rows:by[r['id'],r['year']].append(r)
pairs=[]
for (id,y),a in by.items():
 b=by.get((id,y+1),[])
 if len(a)!=1 or len(b)!=1 or a[0]['macro']!=b[0]['macro']:continue
 pairs.append((a[0],b[0]))
leagues=sorted({r['league']for r in rows});cols=[l for l in leagues if l!='BRA1']
rng=np.random.default_rng(77);out={'method':'Same persistent ID, single club-season, same macro, ≥450 minutes each year. Historical match-level ESPN views require >=90% club fixture coverage; AUF official observed annual goals only; no unknown data imputation. Adjacent-season log smoothed rate change, age/role, league incidence; Ridge alpha=10; train through 2025, 2026 observed test. Player-cluster bootstrap. Strict test uses validated current cohort, expanded observed-scope sensitivity includes partial league phases and is not annual comparability. Exploratory association not causal league strength.','rows':len(rows),'uniquePlayerYear':sum(len(a)==1 for a in by.values()),'pairs':len(pairs),'metrics':{}}
for metric in ('goals','assists'):
 p=[(a,b)for a,b in pairs if finite(a.get(metric))and finite(b.get(metric))]
 train=[(a,b)for a,b in p if b['year']<=2025];test=[(a,b)for a,b in p if b['year']==2026]
 prior={}
 for m in macro.values():
  a=[x for x in rows if x['year']<=2025 and x['macro']==m and finite(x.get(metric))]
  prior[m]=90*sum(x[metric]for x in a)/sum(x['minutes']for x in a)
 def rate(a):return max(.0001,90*(a[metric]+5*prior[a['macro']])/(a['minutes']+450))
 def design(ps,withleague):
  X=[];Y=[];previous=[];future=[]
  for a,b in ps:
   x=[(a['age']-25)/10,((a['age']-25)/10)**2,np.log(a['minutes']/900),int(a['macro']=='atacante'),int(a['macro']=='meio-campista'),np.log(rate(a))]
   if withleague:x+=[int(b['league']==l)-int(a['league']==l)for l in cols]
   X.append(x);Y.append(np.log(rate(b)/rate(a)));previous.append(rate(a));future.append(rate(b))
  return np.array(X),np.array(Y),np.array(previous),np.array(future)
 X,Y,_,_=design(train,True);X0,Y0,_,_=design(train,False)
 m=Ridge(alpha=10).fit(X,Y);m0=Ridge(alpha=10).fit(X0,Y0)
 # Inverse incidence coefficient is the translation onto Brazil reference.
 ts=collections.Counter();connections=collections.defaultdict(set)
 for a,b in train:
  if a['league']!=b['league']:
   for x,y in [(a,b),(b,a)]:ts[x['league']]+=1;connections[x['league']].add(y['league'])
 reachable={'BRA1'}
 while True:
  z=reachable|set.union(*(connections[x]for x in reachable))
  if z==reachable:break
  reachable=z
 ids=collections.defaultdict(list)
 for j,(a,b)in enumerate(train):ids[a['id']].append(j)
 clusters=list(ids.values());boot=[]
 for _ in range(160):
  ix=[j for k in rng.integers(0,len(clusters),len(clusters))for j in clusters[k]]
  fit=Ridge(alpha=10).fit(X[ix],Y[ix]);boot.append(np.exp(-fit.coef_[-len(cols):]))
 boot=np.array(boot)
 factors={'BRA1':{'factor':1.0,'ci95':[1.0,1.0],'movers':ts['BRA1'],'connected':True}}
 for i,l in enumerate(cols):
  factors[l]={'factor':float(np.exp(-m.coef_[-len(cols)+i])) if l in reachable else None,'ci95':[float(x)for x in np.quantile(boot[:,i],[.025,.975])]if l in reachable else None,'movers':ts[l],'connected':l in reachable}
 report={}
 strict=[(a,b)for a,b in test if b['source']=='current verified cohort']
 for label,ps in [('all_observed_scope_sensitivity',test),('league_moves_observed_scope_sensitivity',[(a,b)for a,b in test if a['league']!=b['league']]),('strict_current_cohort',strict),('strict_current_league_moves',[(a,b)for a,b in strict if a['league']!=b['league']])]:
  if len(ps)<5:continue
  e,y,pr,actual=design(ps,True);e0,_,_,_=design(ps,False)
  preds={'previous':pr,'without_league':pr*np.exp(m0.predict(e0)),'with_league':pr*np.exp(m.predict(e))}
  report[label]={'n':len(ps),'mae':{k:float(np.mean(abs(v-actual)))for k,v in preds.items()},'spearman':{k:float(spearmanr(v,actual).statistic) if np.std(v)>0 else None for k,v in preds.items()}}
  if 'league_moves' in label:report[label]['movers_by_league']=dict(collections.Counter(l for a,b in ps for l in [a['league'],b['league']]))
  # Compare the existing core factors and the extended factors on identical held-out core movers.
 oldcal=json.loads((D/'league-calibration.json').read_text())['tcc'][metric]
 core=set(oldcal)
 trc=[(a,b)for a,b in train if a['league'] in core and b['league'] in core]
 tec=[(a,b)for a,b in strict if a['league'] in core and b['league'] in core and a['league']!=b['league']]
 def cf(ps,f):
  return np.array([np.log(f[a['league']]['factor']/f[b['league']]['factor'])for a,b in ps])
 def fixed(f):
  X,Y,_,_=design(trc,False);offset=cf(trc,f);other=Ridge(alpha=10).fit(X,Y-offset)
  X,Y,prev,actual=design(tec,False);pred=prev*np.exp(other.predict(X)+cf(tec,f))
  return float(np.mean(abs(pred-actual)))
 strength=json.loads((P/'league-strength-v100.json').read_text())['strength'];common={l:{'factor':strength[l]['asof2026']} for l in core}
 report['core_fixed_factor_holdout']={'n':len(tec),'old':fixed(oldcal),'expanded':fixed(factors),'no_league':fixed({l:{'factor':1.0} for l in core}),'common_match_strength':fixed(common)}
 out['metrics'][metric]={'train_pairs':len(train),'train_movers':sum(ts.values())//2,'test_pairs':len(test),'factors':factors,'test':report}
(P/'player-translation-strength-v100.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
for k,r in out['metrics'].items():
 print(k,r['train_pairs'],r['train_movers'],'test',r['test'])
 print({l:(round(v['factor'],3)if v['factor'] is not None else None,v['movers'],[round(q,3)for q in v['ci95']]if v['ci95']else None)for l,v in r['factors'].items()})
