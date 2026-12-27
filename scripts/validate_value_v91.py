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
# Descriptive price benchmark, contemporaneous season-end predictor. Not a forecast.
train=L[L.year<=2022]; val=L[L.year==2023]; train2=L[L.year<=2023]; cal=L[L.year==2024]
choices={k:sport for k in ['ridge','huber','median','histmedian']}
selection={'baseline_group':metrics(val,baseline_group(train,val))}
for k,f in choices.items():
 m=pipe(k,f);m.fit(train,train.log_target);selection[k]=metrics(val,m.predict(val))
chosen=min(selection,key=lambda k:selection[k]['mae_log'])
mods={}
for k,f in choices.items():
 m=pipe(k,f);m.fit(train2,train2.log_target);mods[k]=m
def level_raw(k,t):return baseline_group(train2,t) if k=='baseline_group' else mods[k].predict(t)
# Correction by model-predicted bands, not actual budget or price; fit offsets only on 2024.
pcal=level_raw(chosen,cal); bins=np.quantile(pcal,[.2,.4,.6,.8]); ib=np.digitize(pcal,bins)
offset=np.array([np.median(cal.log_target.to_numpy()[ib==j]-pcal[ib==j]) for j in range(5)])
def level_cal(t):
 p=level_raw(chosen,t);return p+offset[np.digitize(p,bins)]
rad=interval_radius(cal.log_target.to_numpy()-level_cal(cal))
level_results={}
for y in [2024,2025,2026]:
 t=L[L.year==y]; p=level_cal(t)
 level_results[y]={'raw_models':{k:metrics(t,level_raw(k,t)) for k in selection},'chosen_calibrated':group_metrics(t,p,rad)}
# Strict prospective prediction, only prior-season observed performance and price.
gp=G[G.year<=2022]; gv=G[G.year==2023]; gt=G[G.year<=2023]; gc=G[G.year==2024]
gchoices={('market_'+k):(k,['log_prior','age','age2']) for k in ['ridge','huber','median','histmedian']}
gchoices.update({('sport_'+k):(k,['log_prior']+sport) for k in ['ridge','huber','median','histmedian']})
def gmetric(t,p):return metrics(t,t.log_prior.to_numpy()+p)
gsel={'persistence':gmetric(gv,np.zeros(len(gv)))}
for k,(kind,f) in gchoices.items():
 m=pipe(kind,f);m.fit(gp,gp.change); p=m.predict(gv)
 # Choose shrinkage on 2023 only. Persistence is included explicitly.
 for shrink in [0.25,.5,.75,1.0]:gsel[k+'_'+str(shrink)]=gmetric(gv,shrink*p)
gchosen=min(gsel,key=lambda k:gsel[k]['mae_log'])
gmods={}
for k,(kind,f) in gchoices.items():
 m=pipe(kind,f);m.fit(gt,gt.change);gmods[k]=m
def grow_raw(k,t):
 if k=='persistence':return np.zeros(len(t))
 name,weight=k.rsplit('_',1);return float(weight)*gmods[name].predict(t)
# Compare persistence and chosen; learn offset conditional on known prior price (not test target).
p= grow_raw(gchosen,gc); qbins=np.log(np.array([300000,1000000,3000000])); gi=np.digitize(gc.log_prior.to_numpy(),qbins)
gofs=np.array([np.median(gc.change.to_numpy()[gi==j]-p[gi==j]) for j in range(4)])
def grow_cal(t):return grow_raw(gchosen,t)+gofs[np.digitize(t.log_prior.to_numpy(),qbins)]
grad=interval_radius(gc.change.to_numpy()-grow_cal(gc))
gres={}
for y in [2024,2025,2026]:
 t=G[G.year==y]; p0=t.log_prior.to_numpy(); raw=grow_raw(gchosen,t); c=grow_cal(t)
 gres[y]={'persistence':group_metrics(t,p0,interval_radius(gc.change)),'chosen_raw':group_metrics(t,p0+raw,grad),'chosen_calibrated':group_metrics(t,p0+c,grad),'prior_budget':{}}
 for cap in [300000,1000000,3000000]:
  mask=t.prior.to_numpy()<=cap
  if sum(mask):gres[y]['prior_budget'][str(cap)]={n:metrics(t[mask],pp[mask]) for n,pp in [('persistence',p0),('raw',p0+raw),('calibrated',p0+c)]}
# Separate binary growth event. Event classifier based exclusively on prior-year evidence.
event_model=pipe('event',['log_prior']+sport);event_model.fit(gt,gt.change>=np.log(1.25))
event_results={}
for y in [2024,2025,2026]:
 t=G[G.year==y]; prob=event_model.predict_proba(t)[:,1]; ytrue=t.change>=np.log(1.25)
 for cap in [300000,10000000000]:
  mask=t.prior<=cap; q=prob[mask]; a=ytrue[mask]; n=len(a)
  if n<10 or len(np.unique(a))<2:continue
  base=float(a.mean()); top=np.argsort(-q)[:max(1,int(np.ceil(n*.1)))]
  event_results[f'{y}_{cap}']={'n':n,'prevalence':base,'AP':float(average_precision_score(a,q)),'AUC':float(roc_auc_score(a,q)),'Brier':float(brier_score_loss(a,q)),'Brier_const_training':float(brier_score_loss(a,np.repeat(float((gt.change>=np.log(1.25)).mean()),n))),'top_decile_precision':float(a.iloc[top].mean())}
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
hchoices={('market_'+k):(k,['log_prior','freshness','age','age2']) for k in ['ridge','huber','median','histmedian']}
hchoices.update({('sport_'+k):(k,['log_prior','freshness']+sport) for k in ['ridge','huber','median','histmedian']})
hsel={'persistence':gmetric(hv,np.zeros(len(hv)))}
for k,(kind,f) in hchoices.items():
 model=pipe(kind,f);model.fit(hp,hp.change); pp=model.predict(hv)
 for shrink in [.25,.5,.75,1.0]: hsel[k+'_'+str(shrink)]=gmetric(hv,shrink*pp)
hchosen=min(hsel,key=lambda k:hsel[k]['mae_log'])
hmods={}
for k,(kind,f) in hchoices.items():
 model=pipe(kind,f);model.fit(ht,ht.change); hmods[k]=model
def horizon_raw(k,t):
 if k=='persistence':return np.zeros(len(t))
 name,weight=k.rsplit('_',1);return float(weight)*hmods[name].predict(t)
hc_raw=horizon_raw(hchosen,hc); hi=np.digitize(hc.log_prior.to_numpy(),qbins)
hofs=np.array([np.median(hc.change.to_numpy()[hi==j]-hc_raw[hi==j]) for j in range(4)])
def horizon_cal(t):return horizon_raw(hchosen,t)+hofs[np.digitize(t.log_prior.to_numpy(),qbins)]
hrad=interval_radius(hc.change.to_numpy()-horizon_cal(hc))
hres={}
for y in [2024,2025,2026]:
 t=H[H.year==y]; p0=t.log_prior.to_numpy(); raw=horizon_raw(hchosen,t); corrected=horizon_cal(t)
 hres[y]={'persistence':group_metrics(t,p0,interval_radius(hc.change)),'chosen_raw':group_metrics(t,p0+raw,hrad),'chosen_calibrated':group_metrics(t,p0+corrected,hrad),'prior_budget':{}}
 for cap in [300000,1000000,3000000]:
  mask=t.prior.to_numpy()<=cap
  if sum(mask):hres[y]['prior_budget'][str(cap)]={n:metrics(t[mask],pp[mask]) for n,pp in [('persistence',p0),('raw',p0+raw),('calibrated',p0+corrected)]}
# Diagnostics and confidence for the same-horizon model; no further selection.
# Compare sports to best market-only model by 2023 loss, same 2024 offsets.
market_key=min((k for k in hsel if k.startswith('market_') or k=='persistence'),key=lambda k:hsel[k]['mae_log'])
market_cal=horizon_raw(market_key,hc)
market_offset=np.array([np.median(hc.change.to_numpy()[hi==j]-market_cal[hi==j]) for j in range(4)])
def only_market(t):return horizon_raw(market_key,t)+market_offset[np.digitize(t.log_prior.to_numpy(),qbins)]
rng=np.random.default_rng(20261227)
def ci_delta(t,p1,p0):
 d=np.abs(p1-np.log(t.target.to_numpy()))-np.abs(p0-np.log(t.target.to_numpy()))
 return [float(x) for x in np.quantile([d[rng.integers(0,len(d),len(d))].mean()for _ in range(1000)],[.025,.975])]
hgate={}
for y in [2025,2026]:
 t=H[H.year==y]; p0=t.log_prior.to_numpy(); p=p0+horizon_cal(t); po=p0+only_market(t)
 hgate[y]={'market_only_chosen':market_key,'subgroups':{}}
 for name,mask in [('all',np.ones(len(t),dtype=bool)),('actual_price_le_300k',t.target.to_numpy()<=300000),('prior_price_le_300k',t.prior.to_numpy()<=300000)]:
  tt=t[mask]; pp=p[mask]; base=p0[mask]; mm=po[mask]; yy=np.log(tt.target.to_numpy())
  if len(tt)<10:continue
  hgate[y]['subgroups'][name]={'n':len(tt),'calibrated_vs_persistence_ci95':ci_delta(tt,pp,base),'calibrated_vs_market_only_ci95':ci_delta(tt,pp,mm),'market_only':metrics(tt,mm),'lower_above_observed_pct':float(np.mean(pp-hrad>yy)),'upper_below_observed_pct':float(np.mean(pp+hrad<yy)),'interval_contains_observed_pct':float(np.mean(abs(pp-yy)<=hrad))}
# Conditional uncertainty by prior-price band; use only 2024 residuals, not outcome-selected bands.
# Added after reviewing earlier runs; exploratory reproduction, not independent validation.
res=hc.change.to_numpy()-horizon_cal(hc)
hradii=np.array([interval_radius(res[hi==j]) if sum(hi==j)>=30 else hrad for j in range(4)])
band_intervals={}
for y in [2025,2026]:
 t=H[H.year==y]; pp=t.log_prior.to_numpy()+horizon_cal(t); yy=np.log(t.target.to_numpy()); rr=hradii[np.digitize(t.log_prior.to_numpy(),qbins)]
 band_intervals[y]={}
 for name,mask in [('all',np.ones(len(t),dtype=bool)),('prior_price_le_300k',t.prior.to_numpy()<=300000),('actual_price_le_300k',t.target.to_numpy()<=300000)]:
  band_intervals[y][name]={'n':int(sum(mask)),'coverage':float(np.mean(np.abs(pp[mask]-yy[mask])<=rr[mask])),'lower_above_target':float(np.mean(pp[mask]-rr[mask]>yy[mask])),'upper_below_target':float(np.mean(pp[mask]+rr[mask]<yy[mask]))}
# Prospective research-only forecasts for 2027 H1, frozen model. Keep only current unique
# observed performance and a price anchor whose date/value match a reconciled real observation.
prows=[]; skipped=collections.Counter(); origin='2026-12-27'
for i,ys in by.items():
 a=ys.get(2026,[])
 if len(a)!=1:skipped['ambiguous_or_absent_2026']+=1;continue
 h=a[0]; ss=stats(h)
 if not ss:skipped['incomplete_or_unsupported_sport']+=1;continue
 obs=raw_history.get(i,{})
 prior_dates=[d for d in obs if d<=origin]
 if not prior_dates:skipped['no_observed_anchor']+=1;continue
 date=max(prior_dates); value=obs[date];
 if not date.startswith('2026-'):skipped['anchor_before_2026_research_gate']+=1;continue
 age_days=(pd.Timestamp(origin)-pd.Timestamp(date)).days
 if age_days>730:skipped['stale_over_730d']+=1;continue
 if str(h.get('valuationDate'))!=date or h.get('value')!=value:skipped['current_source_anchor_not_equal_latest']+=1;continue
 prows.append(dict(id=i,prior=value,log_prior=np.log(value),freshness=np.log1p(age_days),date=date,**ss))
forecast_rows=[]
if prows:
 t=pd.DataFrame(prows); pp=t.log_prior.to_numpy()+horizon_cal(t); rr=hradii[np.digitize(t.log_prior.to_numpy(),qbins)]
 for j,r in t.iterrows():
  forecast_rows.append(dict(id=r.id,originYear=2026,targetCutoff='2027-06-30',league=r.league,priorMarketDate=r.date,priorMarketEUR=int(r.prior),forecastMedianEUR=int(round(np.exp(pp[j])/1000)*1000),lower90EUR=int(round(np.exp(pp[j]-rr[j])/1000)*1000),upper90EUR=int(round(np.exp(pp[j]+rr[j])/1000)*1000),method='V91-H1-exploratory'))
(args.out/'research-2027-h1-projections.json').write_text(json.dumps({'status':'research_only_not_operational','definition':'Próxima avaliação publicada até 30/06/2027, condicionada a haver nova observação. Não representa valor intrínseco, preço de negociação, lucro ou economia. Dados esportivos de 2026 linkados a última avaliação real até 27/12/2026; treino ≤2022, seleção 2023, refit ≤2023 e calibração 2024, sem fit em 2025/2026. Percentis de intervalo empírico 90% por faixa de preço anterior, desempenho fora da amostra 2025/2026 é retrospectivo. Não usar para filtrar orçamento ou score.','n':len(forecast_rows),'skipped':dict(skipped),'players':forecast_rows},ensure_ascii=False,indent=2)+'\n')
# Forecast coverage against the actual current comparable cohort (record denominator).
current_rows=inputs['current-players-2026.json']['players']+inputs['current-latam-tactical-2026.json']['players']
projected_ids={r['id'] for r in forecast_rows}; current_counts=collections.Counter(str(r['id']) for r in current_rows)
current_coverage={}
for lg in sorted({r['league'] for r in current_rows}):
 a=[r for r in current_rows if r['league']==lg]
 current_coverage[lg]={'records':len(a),'canonical_unique':sum(current_counts[str(r['id'])]==1 for r in a),'projected':sum(str(r['id']) in projected_ids for r in a),'price_2026':sum(num(r.get('value')) and r['value']>0 and str(r.get('valuationDate')).startswith('2026-') for r in a),'missing_each':{k:sum(not num(r.get(k)) for r in a) for k in ['age','minutes','games','goals','assists']},'under_450_minutes':sum(num(r.get('minutes')) and r['minutes']<450 for r in a)}
# Expanded leagues: separate evidence audit; market-only price forecast can be tested with
# observed league + age and known prior appraisal, no missing assists or fake position.
expanded_coverage={}; expanded=[]
if args.market_patch:
 idx=json.loads(fpath('latam-data/index.json').read_text())['coverage']
 birth=collections.defaultdict(set)
 for filename in [args.source_dir/'tcc-scouting-data/players.csv.gz',args.source_dir/'halftime-tm-historical/player_profiles.csv']:
  source_hashes[filename.name]=hashlib.sha256(filename.read_bytes()).hexdigest()
  opener=gzip.open if filename.suffix=='.gz' else open
  with opener(filename,'rt') as f:
   for r in csv.DictReader(f):
    pid=str(r.get('player_id')); dob=str(r.get('date_of_birth') or '')[:10]
    if pid in approved and len(dob)==10:
     try:pd.Timestamp(dob)
     except ValueError:continue
     birth[pid].add(dob)
 extra=collections.defaultdict(lambda:collections.defaultdict(list))
 for c in idx:
  lg=c['league']; y=c['year']
  if lg in LEAGUES:continue
  v=c if c.get('source') in ['CBF','ESPN','AUF'] else c.get('secondaryCoverage') or {}
  if v.get('source') not in ['CBF','ESPN','AUF'] or not v.get('file'):continue
  f=fpath('latam-data/'+v['file']);source_hashes['latam-data/'+v['file']]=hashlib.sha256(f.read_bytes()).hexdigest()
  for r in json.loads(f.read_text()):
   if len(r)<=16:continue
   # Explicit pre-existing canonical ID or new link with identity evidence; never numeric source ID alone.
   ev=r[20] if len(r)>20 and isinstance(r[20],dict) else {}
   i=str(ev.get('tmId') or r[16] or '')
   if ev.get('conflict') or i not in approved or len(birth[i])!=1:continue
   b=next(iter(birth[i]))
   if len(r)>18 and r[18] and str(r[18])[:10]!=b:continue
   # Only participation observed; avoid roster-only/stats from generic phase.
   if not num(r[4]) or r[4]<=0:continue
   a=pd.Timestamp(f'{y}-12-31'); d=pd.Timestamp(b); age=a.year-d.year-((a.month,a.day)<(d.month,d.day))
   if age<15 or age>50:continue
   role={'G':'goleiro','D':'defensor','M':'meio-campista','F':'atacante'}.get(r[8],r[8] or 'unknown')
   rec=dict(league=lg,macro=role,age=age,age2=age**2,minutes=r[3],games=r[4],goals=r[6],assists=r[7])
   extra[i][y].append(rec)
 for i,ys in extra.items():
  obs=raw_history.get(i,{})
  for y in range(2021,2027):
   # Reject competing sources / transfers at origin, and overlap with original sample.
   if len(ys.get(y-1,[]))!=1 or y-1 in by.get(i,{}):continue
   rec=ys[y-1][0]; cutoff=f'{y-1}-12-31'; targets=[d for d in obs if f'{y}-01-01'<=d<=f'{y}-06-30']; priors=[d for d in obs if d<=cutoff]
   if not targets or not priors:continue
   pd0=max(priors); td=max(targets); age_days=(pd.Timestamp(cutoff)-pd.Timestamp(pd0)).days
   if age_days>730:continue
   prior=obs[pd0]; target=obs[td]
   expanded.append(dict(id=i,year=y,target=target,prior=prior,log_prior=np.log(prior),change=np.log(target/prior),freshness=np.log1p(age_days),age=rec['age'],age2=rec['age2'],league=rec['league'],macro=rec['macro'],sport_complete=int(all(num(rec[k]) for k in ('minutes','games','goals','assists')) and rec['minutes']>=450 and rec['games']>0)))
 expanded_coverage=pd.DataFrame(expanded).groupby(['league','year']).agg(n=('id','size'),sports_complete=('sport_complete','sum')).reset_index().to_dict('records') if expanded else []
exp_results={};exp_gate={}
if expanded:
 # Market-only on union of core cohort and certified extra league rows.
 # No inferred productivity when goals/assists coverage missing.
 E=pd.concat([H,pd.DataFrame(expanded)],ignore_index=True); ep=E[E.year<=2022]; ev=E[E.year==2023]; et=E[E.year<=2023]; ec=E[E.year==2024]
 features=['log_prior','freshness','age','age2']
 choices=['ridge','median','histmedian','huber']
 esel={'persistence':gmetric(ev,np.zeros(len(ev)))}
 for kind in choices:
  mm=pipe(kind,features);mm.fit(ep,ep.change); pp=mm.predict(ev)
  for w in [.25,.5,.75,1.0]:esel[kind+'_'+str(w)]=gmetric(ev,w*pp)
 echosen=min(esel,key=lambda k:esel[k]['mae_log'])
 if echosen!='persistence':
  kind,w=echosen.rsplit('_',1); em=pipe(kind,features);em.fit(et,et.change); w=float(w)
 def exp_raw(t):return np.zeros(len(t)) if echosen=='persistence' else w*em.predict(t)
 ei=np.digitize(ec.log_prior.to_numpy(),qbins); eraw=exp_raw(ec)
 eo=np.array([np.median(ec.change.to_numpy()[ei==j]-eraw[ei==j]) for j in range(4)])
 def exp_cal(t):return exp_raw(t)+eo[np.digitize(t.log_prior.to_numpy(),qbins)]
 erad=interval_radius(ec.change.to_numpy()-exp_cal(ec))
 for y in [2025,2026]:
  t=E[E.year==y]; base=t.log_prior.to_numpy(); pp=base+exp_cal(t)
  exp_results[y]={'persistence':group_metrics(t,base,interval_radius(ec.change)),'calibrated':group_metrics(t,pp,erad),'prior_budget':{},'by_league':{}}
  for cap in [300000,1000000,3000000]:
   mask=t.prior.to_numpy()<=cap
   exp_results[y]['prior_budget'][str(cap)]={'baseline':metrics(t[mask],base[mask]),'model':metrics(t[mask],pp[mask])}
  for league in t.league.unique():
   mask=t.league.to_numpy()==league; tt=t[mask]
   if len(tt)<10:continue
   exp_results[y]['by_league'][league]={'model':metrics(tt,pp[mask]),'baseline':metrics(tt,base[mask]),'ci_delta':ci_delta(tt,pp[mask],base[mask]),'training_n':int(sum(et.league==league)),'calibration_n':int(sum(ec.league==league))}
 exp_gate={'selection':echosen,'n_by_year':E.groupby('year').size().to_dict(),'radius90':erad,'selection_metrics':esel}
out={'source_sha256':{k:hashlib.sha256(fpath(k).read_bytes()).hexdigest() for k in names},'method':'Exact-year dated positive market appraisal, one player/season, 450min and observed age, goals, assists and macro, five supported leagues. 2020–22 training, 2023 model selection, refit through 2023, 2024 calibration, 2025 and 2026 already observed reproduction. Descriptive level estimates season-end performance and current-season appraisal (not prospective); growth uses solely prior-season stats/price. Target-price bands only for post hoc evaluation; no calibration by target price. Last available prices may be displayed historically but not treated as observed new targets.','legacy':legacy_audit,'level_counts':L.groupby('year').size().to_dict(),'growth_counts':G.groupby('year').size().to_dict(),'level_selection':selection,'level_chosen':chosen,'level_prediction_band_offsets':offset.tolist(),'level_radius90':rad,'level_results':level_results,'growth_selection':gsel,'growth_chosen':gchosen,'growth_prior_band_offsets':gofs.tolist(),'growth_radius90':grad,'growth_results':gres,'growth_event_results':event_results,'horizon_counts':H.groupby('year').size().to_dict(),'horizon_selection':hsel,'horizon_chosen':hchosen,'horizon_prior_band_offsets':hofs.tolist(),'horizon_radius90':hrad,'horizon_results':hres,'horizon_gate':hgate,'conditional_band_radii90':hradii.tolist(),'conditional_band_intervals':band_intervals,'research_projection_count':len(forecast_rows),'research_projection_exclusions':dict(skipped),'research_projection_coverage_current':current_coverage,'additional_price_sources':source_hashes,'enriched_observations':{'identities':len(raw_history),'actual_dates':sum(len(v) for v in raw_history.values()),'same_day_conflicts_excluded':len(raw_conflicts)},'expanded_coverage':expanded_coverage,'expanded_market_only_results':exp_results,'expanded_market_only_gate':exp_gate}
(args.out/'value-validation-v91.json').write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
print('Counts',out['level_counts'],out['growth_counts'],'level',chosen,'growth',gchosen,'radii',rad,grad)
for y,r in level_results.items():
 q=r['chosen_calibrated'];print('LEVEL',y,'all',q['all'],'cheap',q['budget'].get('300000'))
for y,r in gres.items():
 print('GROWTH',y,{k:(round(v['all']['mae_log'],4),round(v['all']['above'],3)) for k,v in r.items() if 'all'in v},'priorcheap',r['prior_budget'].get('300000'))
print('EVENT',event_results)

print('HORIZON',out['horizon_counts'],hchosen,hrad)
for y,r in hres.items(): print(y,{k:(round(v['all']['mae_log'],4),round(v['all']['above'],3)) for k,v in r.items() if 'all' in v},'priorcheap', {k:(round(v['mae_log'],4),round(v['above'],3),v['n']) for k,v in r['prior_budget'].get('300000',{}).items()})
