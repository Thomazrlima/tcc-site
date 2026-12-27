#!/usr/bin/env python3
"""Temporal audit of descriptive price models and prospective growth; no test-target calibration.
python validate_value_v91.py --site /path/to/site --out /path/to/out
"""
import argparse, collections, csv, gzip, hashlib, json, math, warnings
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.ensemble import GradientBoostingRegressor,GradientBoostingClassifier,HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import average_precision_score,brier_score_loss,roc_auc_score
from scipy.stats import spearmanr
warnings.filterwarnings('ignore', category=RuntimeWarning)
parser=argparse.ArgumentParser(); parser.add_argument('--site',type=Path,required=True); parser.add_argument('--out',type=Path,required=True); parser.add_argument('--market-patch',type=Path); parser.add_argument('--source-dir',type=Path,default=Path('/tmp')); args=parser.parse_args()
D=args.site/'dist'; args.out.mkdir(parents=True,exist_ok=True)
names=['biographies.json','data.json','current-players-2026.json','current-latam-tactical-2026.json','market_injury.json']
def fpath(f):
 p=args.market_patch/'dist'/f if args.market_patch else D/f
 return p if p.exists() else D/f
inputs={f:json.loads(fpath(f).read_text()) for f in names}
LEAGUES={'BRA1','BRA2','ARG','CLPD','PER1'}
def num(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def dated_price(h,y):
 v=h.get('value'); d=h.get('valuationDate')
 return float(v) if num(v) and v>0 and isinstance(d,str) and d.startswith(str(y)+'-') and d<=f'{y}-12-31' else None
def stats(h):
 needed=['age','minutes','games','goals','assists']
 if h.get('league') not in LEAGUES or not h.get('macro') or not all(num(h.get(k)) for k in needed) or h['minutes']<450 or h['games']<=0:return None
 return dict(age=h['age'],age2=h['age']**2,minutes=np.log1p(h['minutes']),g90=90*h['goals']/h['minutes'],a90=90*h['assists']/h['minutes'],league=h['league'],macro=h['macro'],starts=h['starts']/h['games'] if num(h.get('starts')) else np.nan)
by=collections.defaultdict(lambda:collections.defaultdict(list))
for i,p in inputs['biographies.json']['players'].items():
 for h in p.get('history',[]):by[str(i)][int(h['season'])].append(h)
for k in names[2:4]:
 for h in inputs[k]['players']:by[str(h['id'])][2026].append(h)
# Exact one player/season observation. No silent mixing of overlapping league rows.
levels=[]; growth=[]
for i,ys in by.items():
 for y,hs in ys.items():
  if len(hs)!=1:continue
  h=hs[0]; s=stats(h); t=dated_price(h,y)
  if not t:continue
  if s:
   r=dict(id=i,year=y,target=t,log_target=np.log(t),**s)
   levels.append(r)
  if len(ys.get(y-1,[]))!=1:continue
  p=ys[y-1][0]; prior=dated_price(p,y-1); ps=stats(p)
  if not prior or not ps:continue
  if str(h['valuationDate'])<=str(p.get('referenceDate') or f'{y-1}-12-31'):continue
  growth.append(dict(id=i,year=y,target=t,prior=prior,log_prior=np.log(prior),change=np.log(t/prior),**ps))
L=pd.DataFrame(levels); G=pd.DataFrame(growth)
sport=['age','age2','minutes','g90','a90']; cats=['league','macro']
def pipe(kind,features):
 prep=ColumnTransformer([('num',StandardScaler(),features),('cat',OneHotEncoder(handle_unknown='ignore',sparse_output=False),cats)])
 if kind=='ridge':est=Ridge(alpha=10)
 elif kind=='huber':est=GradientBoostingRegressor(n_estimators=150,max_depth=2,learning_rate=.05,loss='huber',random_state=91)
 elif kind=='median':est=GradientBoostingRegressor(n_estimators=180,max_depth=2,learning_rate=.05,loss='quantile',alpha=.5,random_state=91)
 elif kind=='histmedian':est=HistGradientBoostingRegressor(loss='quantile',quantile=.5,max_iter=120,max_leaf_nodes=15,min_samples_leaf=30,learning_rate=.05,random_state=91)
 elif kind=='event':est=GradientBoostingClassifier(n_estimators=100,max_depth=2,learning_rate=.05,random_state=91)
 return make_pipeline(prep,est)
def metrics(df,p,predint=None):
 if not len(df):return None
 y=np.log(df.target.to_numpy()); e=p-y; vals=np.exp(p)
 result={'n':len(df),'above':float(np.mean(e>1e-10)),'below':float(np.mean(e<-1e-10)),'equal':float(np.mean(abs(e)<=1e-10)),'mean_log_error':float(np.mean(e)),'median_log_error':float(np.median(e)),'median_ratio':float(np.exp(np.median(e))),'mae_log':float(np.mean(abs(e))),'median_abs_eur':float(np.median(abs(vals-df.target.to_numpy()))),'within_factor2':float(np.mean(abs(e)<=np.log(2))),'spearman':float(spearmanr(vals,df.target).statistic) if np.std(vals)>0 and len(df)>1 else None}
 if predint is not None:result['interval_coverage']=float(np.mean((y>=predint[0])&(y<=predint[1])))
 return result
def group_metrics(t,p,radius):
 out={'all':metrics(t,p,(p-radius,p+radius)),'budget':{},'league':{},'macro':{}}
 for cap in [300000,1000000,3000000]:
  m=t.target.to_numpy()<=cap
  if sum(m):out['budget'][str(cap)]=metrics(t[m],p[m],(p[m]-radius,p[m]+radius))
 for k in ['league','macro']:
  for v in t[k].unique():
   m=t[k].to_numpy()==v
   if sum(m)>=20:out[k][v]=metrics(t[m],p[m],(p[m]-radius,p[m]+radius))
 return out
def baseline_group(tr,t):
 groups=tr.groupby(['league','macro']).log_target.median().to_dict()
 return np.array([groups.get((a,b),tr.log_target.median()) for a,b in zip(t.league,t.macro)])
def interval_radius(res):
 return float(np.quantile(np.abs(res),min(1,np.ceil((len(res)+1)*.9)/len(res)),method='higher'))
legacy=inputs['data.json']['players']
legacy_audit={}
for cap in [300000,1000000,3000000,10000000000]:
 h=[a for a in legacy if a.get('estimate') and a.get('value') and a['value']<=cap and a.get('valid') and a.get('minutes',0)>=900]
 t=pd.DataFrame({'target':[a['value'] for a in h]}); legacy_audit[str(cap)]=metrics(t,np.log([a['estimate'] for a in h]))
# Matched six-month horizon at calendar June 30, using date-stamped market histories.
# No data from target season needed. Exact new observation between Jan 1 and Jun 30.
market=inputs['market_injury.json']['players']
raw_history=collections.defaultdict(dict); raw_conflicts=set(); source_hashes={}
def mergeobs(pid,d,v):
 if not isinstance(d,str) or len(d)!=10 or d>'2026-12-27' or not num(v) or v<=0:return
 prev=raw_history[pid].get(d)
 if prev is not None and prev!=v:raw_conflicts.add((pid,d))
 raw_history[pid][d]=float(v)
approved=set(by)
if args.market_patch:
 hf=fpath('market-asof-history.json'); market_new=json.loads(hf.read_text())['players']; approved=set(market_new)
 source_hashes['market-asof-history.json']=hashlib.sha256(hf.read_bytes()).hexdigest()
 for i,items in market_new.items():
  for a in items:
   if a.get('conflict'):raw_conflicts.add((i,a['date']))
   else:mergeobs(i,a.get('date'),a.get('value'))
 for file,dcol,vcol in [(args.source_dir/'tcc-scouting-data/player_valuations.csv.gz','date','market_value_in_eur'),(args.source_dir/'halftime-tm-historical/player_market_value.csv','date_unix','value')]:
  source_hashes[file.name]=hashlib.sha256(file.read_bytes()).hexdigest()
  opener=gzip.open if file.suffix=='.gz' else open
  with opener(file,'rt') as f:
   for row in csv.DictReader(f):
    i=str(row['player_id'])
    if i not in approved:continue
    try:v=float(row[vcol])
    except (ValueError,TypeError):continue
    mergeobs(i,row[dcol],v)
for i,p in market.items():
 if i not in approved:continue
 for a in p.get('market',[]):mergeobs(i,a.get('date'),a.get('value'))
for i,ys in by.items():
 if i not in approved:continue
 for h in ys.values():
  if len(h)==1:
   a=h[0];v=a.get('value');d=a.get('valuationDate');mergeobs(i,d,v)
for i,d in raw_conflicts:raw_history[i].pop(d,None)
H=[]
for i,ys in by.items():
 obs=raw_history.get(i,{})
 for y in range(2021,2027):
  hs=ys.get(y-1,[])
  if len(hs)!=1:continue
  ps=stats(hs[0])
  if not ps:continue
  cutoff=f'{y-1}-12-31'; targets=[d for d in obs if f'{y}-01-01'<=d<=f'{y}-06-30']; priors=[d for d in obs if d<=cutoff]
  if not targets or not priors:continue
  pd0=max(priors); td=max(targets)
  if str(hs[0].get('referenceDate') or cutoff)>cutoff:continue
  prior=obs[pd0]; target=obs[td]; age_days=(pd.Timestamp(cutoff)-pd.Timestamp(pd0)).days
  if age_days>730:continue
  H.append(dict(id=i,year=y,target=target,prior=prior,log_prior=np.log(prior),change=np.log(target/prior),freshness=np.log1p(age_days),**ps))
H=pd.DataFrame(H)
hp=H[H.year<=2022]; hv=H[H.year==2023]; ht=H[H.year<=2023]; hc=H[H.year==2024]

qbins=np.log(np.array([300000,1000000,3000000]))
model=pipe('huber',['log_prior','freshness']+sport)
model.fit(ht,ht.change)
def raw(t):return .5*model.predict(t)
hi=np.digitize(hc.log_prior.to_numpy(),qbins)
hofs=np.array([np.median(hc.change.to_numpy()[hi==j]-raw(hc)[hi==j]) for j in range(4)])
def horizon_cal(t):return raw(t)+hofs[np.digitize(t.log_prior.to_numpy(),qbins)]
res=hc.change.to_numpy()-horizon_cal(hc)
hrad=interval_radius(res)
hradii=np.array([interval_radius(res[hi==j]) if sum(hi==j)>=30 else hrad for j in range(4)])
print('frozen calibration',hofs.tolist(),hradii.tolist(),flush=True)

# Multi-stint inference: league-exclusive observations, no invented assists or minutes.
# Dominant sample with >=80% exposure, or multiple complete stints weighted by observed minutes.
def evidence(stints):
 if len(stints)<2 or len({s['league'] for s in stints})!=len(stints):return None
 if not all(num(s.get('minutes')) and s['minutes']>=0 for s in stints):return None
 total=sum(s['minutes'] for s in stints)
 if not total:return None
 usable=[(s,stats(s)) for s in stints if stats(s)]
 covered=sum(s['minutes'] for s,t in usable)
 if covered<.8*total:return None
 return usable,covered/total,total
def estimate(stints,anchor,date,origin):
 ev=evidence(stints)
 if ev is None:return None
 usable,coverage,total=ev
 age_days=(pd.Timestamp(origin)-pd.Timestamp(date)).days
 if not 0<=age_days<=730:return None
 df=pd.DataFrame([dict(log_prior=np.log(anchor),freshness=np.log1p(age_days),**r) for _,r in usable])
 p=np.log(anchor)+horizon_cal(df); w=np.array([s['minutes'] for s,_ in usable]); v=np.average(p,weights=w)
 radius=hradii[np.digitize(np.log(anchor),qbins)]
 # Envelope across supported stints, not a newly calibrated coverage guarantee.
 return dict(median=float(v),lower=float(min(p)-radius),upper=float(max(p)+radius),coverage=coverage,total=total,supported=[dict(league=s['league'],minutes=s['minutes']) for s,_ in usable])
# Independent retrospective transfer-only subgroup; published core model never trained on these.
validation={}
for y in [2024,2025,2026]:
 scores=[]
 for i,ys in by.items():
  stints=ys.get(y-1,[]); obs=raw_history.get(i,{})
  if len(stints)<2:continue
  cutoff=f'{y-1}-12-31'; targets=[d for d in obs if f'{y}-01-01'<=d<=f'{y}-06-30']; priors=[d for d in obs if d<=cutoff]
  if not targets or not priors or any(str(h.get('referenceDate') or cutoff)>cutoff for h in stints):continue
  date=max(priors); anchor=obs[date]; target=obs[max(targets)]; p=estimate(stints,anchor,date,cutoff)
  if p:scores.append(dict(id=i,year=y,actual=target,anchor=anchor,**p))
 validation[y]={'n':len(scores),'mae_log':float(np.mean([abs(z['median']-np.log(z['actual'])) for z in scores])) if scores else None,'persistence_mae_log':float(np.mean([abs(np.log(z['anchor']/z['actual'])) for z in scores])) if scores else None,'interval_contains':float(np.mean([z['lower']<=np.log(z['actual'])<=z['upper'] for z in scores])) if scores else None,'rows':scores}
# Keep old 713 predictions unchanged; confirm model exactly reproduces them before extension.
baseline=json.loads((D/'research-2027-h1-projections.json').read_text())
origin='2026-12-27'; diffs=[]
for p in baseline['players']:
 hs=[h for h in by.get(p['id'],{}).get(2026,[]) if h['league']==p['league']]
 if len(hs)!=1 or not stats(hs[0]):continue
 t=pd.DataFrame([dict(log_prior=np.log(p['priorMarketEUR']),freshness=np.log1p((pd.Timestamp(origin)-pd.Timestamp(p['priorMarketDate'])).days),**stats(hs[0]))])
 pred=round(float(np.exp(t.log_prior.to_numpy()+horizon_cal(t))[0])/1000)*1000
 diffs.append(abs(pred-p['forecastMedianEUR']))
print('core reproduced',len(diffs),'mismatches',sum(x!=0 for x in diffs),'max',max(diffs),flush=True)
if len(diffs)!=len(baseline['players']) or any(diffs):raise SystemExit('Frozen model did not reproduce baseline; stop')
new=[]; excluded=collections.Counter()
for i,ys in by.items():
 stints=ys.get(2026,[])
 if len(stints)<2:continue
 if not i.isdigit():excluded['no_canonical_tm_id']+=1;continue
 ev=evidence(stints)
 if not ev:excluded['insufficient_observed_stint_coverage']+=1;continue
 obs=raw_history.get(i,{})
 if not obs:excluded['no_market']+=1;continue
 date=max(obs); anchor=obs[date]
 if not date.startswith('2026-'):excluded['older_market']+=1;continue
 if not any(h.get('valuationDate')==date and h.get('value')==anchor for h in stints):excluded['anchor_mismatch']+=1;continue
 p=estimate(stints,anchor,date,origin)
 if p is None:excluded['ineligible']+=1;continue
 primary=max(ev[0],key=lambda t:t[0]['minutes'])[0]['league']
 result=dict(id=i,originYear=2026,targetCutoff='2027-06-30',league=primary,leagues=sorted({s['league'] for s in stints}),priorMarketDate=date,priorMarketEUR=int(anchor),forecastMedianEUR=int(round(np.exp(p['median'])/1000)*1000),lower90EUR=int(round(np.exp(p['lower'])/1000)*1000),upper90EUR=int(round(np.exp(p['upper'])/1000)*1000),method='V91-H1-exploratory',transferEvidence={'totalMinutes':p['total'],'coverage':p['coverage'],'supportedStints':p['supported'],'rule':'minutes-weighted log projection from distinct complete league stints; interval envelope'})
 new.append(result)
print('transfer additions',len(new),'excluded',dict(excluded), 'Perotti',next((x for x in new if x['id']=='432959'),None),flush=True)
print('validation', {y:{k:v for k,v in m.items() if k!='rows'} for y,m in validation.items()},flush=True)
baseline['players']+=new;baseline['n']=len(baseline['players'])
baseline['transferExtension']={'version':'V98','rule':'Single athlete, verified distinct league stints; >=80% observed minutes with valid features; forecast weighted by minutes in log space and uncertainty envelope; no extra training','additions':len(new),'excluded':dict(excluded)}
(args.out/'research-2027-h1-projections.json').write_text(json.dumps(baseline,ensure_ascii=False,indent=2)+'\n')
(args.out/'transfer-projection-audit-v98.json').write_text(json.dumps({'validation':validation,'new':new,'exclusions':dict(excluded),'existing_predictions_reproduced':len(diffs),'max_existing_difference':max(diffs),'offsets':hofs.tolist(),'radii':hradii.tolist()},ensure_ascii=False,indent=2)+'\n')

# Evaluate a separate price/age/freshness model, using one canonical athlete-level
# observation; market-only never imputes performance. Select model on 2023, calibrate on 2024.
from itertools import product
features=['log_prior','freshness','age','age2']
mcandidates={}
for kind in ['ridge','huber','median','histmedian']:
 m=pipe(kind,features);m.fit(hp,hp.change)
 pp=m.predict(hv)
 for w in [.25,.5,.75,1.]:
  mcandidates[(kind,w)]=float(np.mean(np.abs(hv.change.to_numpy()-w*pp)))
key=min(mcandidates,key=mcandidates.get); mm=pipe(key[0],features);mm.fit(ht,ht.change)
# Model trained with categorical league/macro: choose most minutes solely for context,
# never infer missing assists. Assess any transfer with verified identity and known age.
def market_row(stints,anchor,date,origin):
 if not stints or not all(num(s.get('minutes')) and s['minutes']>=0 for s in stints):return None
 s=max(stints,key=lambda x:x['minutes']); age=s.get('age')
 if not num(age) or not s.get('macro') or s.get('league') not in LEAGUES:return None
 age_days=(pd.Timestamp(origin)-pd.Timestamp(date)).days
 if not 0<=age_days<=730:return None
 return dict(log_prior=np.log(anchor),freshness=np.log1p(age_days),age=age,age2=age**2,league=s['league'],macro=s['macro'])
mr=key[1]*mm.predict(hc)
moff=np.array([np.median(hc.change.to_numpy()[hi==j]-mr[hi==j]) for j in range(4)])
mres=hc.change.to_numpy()-mr-moff[hi]
mrad=interval_radius(mres); mradii=np.array([interval_radius(mres[hi==j]) if sum(hi==j)>=30 else mrad for j in range(4)])
def market_estimate(r,anchor):
 p=float(np.log(anchor)+key[1]*mm.predict(pd.DataFrame([r]))[0]+moff[np.digitize(np.log(anchor),qbins)])
 rad=mradii[np.digitize(np.log(anchor),qbins)]
 return p,p-rad,p+rad
mval={}
for y in [2024,2025,2026]:
 vals=[]
 for i,ys in by.items():
  stints=ys.get(y-1,[]); obs=raw_history.get(i,{})
  if len(stints)<2:continue
  cutoff=f'{y-1}-12-31'; targets=[d for d in obs if f'{y}-01-01'<=d<=f'{y}-06-30']; priors=[d for d in obs if d<=cutoff]
  if not targets or not priors or any(str(h.get('referenceDate') or cutoff)>cutoff for h in stints):continue
  d=max(priors);v=obs[d];target=obs[max(targets)];r=market_row(stints,v,d,cutoff)
  if not r:continue
  p,l,u=market_estimate(r,v);vals.append(dict(id=i,target=target,market_log=p,anchor=v,interval=bool(l<=np.log(target)<=u)))
 mval[y]={'n':len(vals),'market_mae_log':float(np.mean([abs(z['market_log']-np.log(z['target'])) for z in vals])) if vals else None,'persistence_mae_log':float(np.mean([abs(np.log(z['anchor']/z['target'])) for z in vals])) if vals else None,'interval_contains':float(np.mean([z['interval'] for z in vals])) if vals else None,'rows':vals}
print('MARKET ONLY',key,{y:{k:v for k,v in m.items() if k!='rows'} for y,m in mval.items()},flush=True)
(args.out/'transfer-market-only-audit-v98.json').write_text(json.dumps({'selected':key,'validation':mval},indent=2))
# Apply the market-only fallback to all price-supported transfers; its 2024
# retrospective MAE was lower than the sporting transfer variant and persistence,
# but transfer subgroup is small and holdouts are mixed, hence research-only.
frozen=json.loads((D/'research-2027-h1-projections.json').read_text())
additions=[]; reasons=collections.Counter()
for i,ys in by.items():
 stints=ys.get(2026,[])
 if len(stints)<2:continue
 if not i.isdigit():reasons['no_confirmed_canonical_identity']+=1;continue
 obs=raw_history.get(i,{})
 if not obs:reasons['no_observed_market']+=1;continue
 date=max(obs); anchor=obs[date]
 if not date.startswith('2026-'):reasons['before_2026']+=1;continue
 if not any(h.get('valuationDate')==date and h.get('value')==anchor for h in stints):reasons['market_anchor_mismatch']+=1;continue
 r=market_row(stints,anchor,date,origin)
 if not r:reasons['missing_age_or_context']+=1;continue
 p,l,u=market_estimate(r,anchor)
 additions.append(dict(id=i,originYear=2026,targetCutoff='2027-06-30',league=r['league'],leagues=sorted({s['league'] for s in stints}),priorMarketDate=date,priorMarketEUR=int(anchor),forecastMedianEUR=int(round(np.exp(p)/1000)*1000),lower90EUR=int(round(np.exp(l)/1000)*1000),upper90EUR=int(round(np.exp(u)/1000)*1000),method='V98-H1-market-transfer-exploratory',transferEvidence={'totalMinutes':sum(s['minutes'] for s in stints),'stints':[dict(league=s['league'],minutes=s['minutes']) for s in stints],'rule':'market/age/freshness with league and macro of largest-minutes stint; one person, no fabricated sport features; retrospective sample too small to claim robust superiority'}))
frozen['players']+=additions;frozen['n']=len(frozen['players']);frozen['transferExtension']={'version':'V98','method':'market-only research fallback; verified canonical ID, 2026 price, observed league/macro/age','additions':len(additions),'excluded':dict(reasons),'selection':list(key),'validation':{y:{k:v for k,v in m.items() if k!='rows'} for y,m in mval.items()}}
(args.out/'research-2027-h1-projections.json').write_text(json.dumps(frozen,ensure_ascii=False,indent=2)+'\n')
print('FINAL transfer market-only additions',len(additions),'excluded',dict(reasons),'Perotti',next((x for x in additions if x['id']=='432959'),None),flush=True)
