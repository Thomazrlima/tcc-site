"""Lagged sporting-profile market reference, not a fair transfer price or score.
Temporal model selection 2023, interval calibration 2024, historical reproduction
2025 and observational 2026 evaluation. No current/prior market value features
in the sporting model; past price only as separately reported persistence baseline.
"""
from pathlib import Path
import json,hashlib,collections,datetime
import numpy as np,pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge
from sklearn.ensemble import GradientBoostingRegressor
from scipy.stats import spearmanr
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'dist';P=ROOT/'docs'
bio=json.load(open(D/'biographies.json'))['players'];curr=json.load(open(D/'current-players-2026.json'))['players']
validleagues={'BRA1','BRA2','ARG','CLPD','PER1'};ex=collections.Counter()
def num(x):return isinstance(x,(int,float)) and np.isfinite(x)
def price(h,y):
 v=h.get('value');d=h.get('valuationDate')
 return float(v)if num(v)and v>0 and str(d).startswith(str(y)+'-')else None
def row(pid,h,n,y,observed=True):
 if h['league']not in validleagues or n['league']not in validleagues or h.get('macro')not in ['goleiro','defensor','meio-campista','atacante']:
  ex['domain']+=1;return None
 if not all(num(h.get(k))for k in ['minutes','games','starts','goals','assists','age']) or h['minutes']<450 or h['games']<=0:
  ex['prior_incomplete_or_under450']+=1;return None
 target=price(n,y)
 if observed and target is None:
  ex['no_dated_target']+=1;return None
 # The prior reference date must be before the valuation being predicted.
 ref=h.get('referenceDate') or f'{y-1}-12-31'
 if target and str(n.get('valuationDate'))<str(ref):
  ex['target_before_prior_reference']+=1;return None
 return {'athlete':pid,'year':y,'macro':h['macro'],'originLeague':h['league'],'destLeague':n['league'],'age':h['age']+1,'age2':(h['age']+1)**2,'log_minutes':np.log1p(h['minutes']),'games':h['games'],'startsShare':h['starts']/h['games'],'goals90':90*h['goals']/h['minutes'],'assists90':90*h['assists']/h['minutes'],'target':target,'targetDate':n.get('valuationDate'),'priorPrice':price(h,y-1)}
hist=[];predRows=[]
for pid,p in bio.items():
 years=collections.defaultdict(list)
 for h in p.get('history',[]):years[h['season']].append(h)
 for y in range(2021,2026):
  if len(years[y-1])!=1 or len(years[y])!=1:continue
  r=row(pid,years[y-1][0],years[y][0],y)
  if r:hist.append(r)
by=collections.defaultdict(list)
for a in curr:by[a['id']].append(a)
for pid,rs in by.items():
 if len(rs)!=1 or pid not in bio:continue
 prior=[h for h in bio[pid]['history']if h['season']==2025]
 if len(prior)!=1:continue
 r=row(pid,prior[0],rs[0],2026,observed=False)
 if r:predRows.append(r)
h=pd.DataFrame(hist);p26=pd.DataFrame(predRows);h['target']=h.target.astype(float);numf=['age','age2','log_minutes','games','startsShare','goals90','assists90'];cats=['macro','originLeague','destLeague']
def make(kind):
 prep=ColumnTransformer([('num',StandardScaler(),numf),('cat',OneHotEncoder(handle_unknown='ignore',sparse_output=False),cats)])
 est={'ridge3':Ridge(alpha=3),'ridge30':Ridge(alpha=30),'gradient':GradientBoostingRegressor(n_estimators=200,learning_rate=.04,max_depth=2,random_state=20261227,loss='huber')}[kind]
 return make_pipeline(prep,est)
def medianPredict(train,test):
 g=train.groupby(['destLeague','macro']).target.median();fallback=train.target.median()
 return np.array([g.get((a,b),fallback)for a,b in zip(test.destLeague,test.macro)])
def evalm(y,pred,lower=None,upper=None):
 y=np.array(y,dtype=float);pred=np.array(pred,dtype=float);err=np.abs(np.log(pred/y));rho=spearmanr(y,pred).statistic if len(y)>1 else np.nan
 r={'n':len(y),'median_abs_eur':float(np.median(abs(pred-y))),'mae_eur':float(np.mean(abs(pred-y))),'mean_abs_log_error':float(np.mean(err)),'median_abs_log_error':float(np.median(err)),'within_factor_2':float(np.mean(err<=np.log(2))),'point_above_share':float(np.mean(pred>y)),'spearman':float(rho)if np.isfinite(rho)else None}
 if lower is not None:
  lo=np.array(lower);hi=np.array(upper)
  r.update(interval_coverage=float(np.mean((y>=lo)&(y<=hi))),lower_above_market=float(np.mean(lo>y)),upper_below_market=float(np.mean(hi<y)),median_interval_ratio=float(np.median(hi/lo)))
 return r
train=h[h.year<=2022];val=h[h.year==2023];cal=h[h.year==2024];hold=h[h.year==2025];obs=p26[p26.target.notna()].copy()
scores={};choice=['ridge3','ridge30','gradient']
for k in choice:
 model=make(k);model.fit(train,np.log(train.target));pred=np.exp(model.predict(val));scores[k]=evalm(val.target,pred)
scores['median_league_role']=evalm(val.target,medianPredict(train,val))
selected=min(choice,key=lambda k:scores[k]['mean_abs_log_error'])
# Train through 2023; 2024 is exclusively interval calibration.
train2=h[h.year<=2023];model=make(selected);model.fit(train2,np.log(train2.target))
calpred=np.exp(model.predict(cal));res=np.abs(np.log(cal.target.to_numpy()/calpred))
# Split conformal 90% on absolute log residuals, using only calibration data.
q=float(np.quantile(res,min(1,np.ceil((len(res)+1)*.9)/len(res)),method='higher'))
# Separate predicted price bands only if calibration has enough records, never observed price band at inference.
bands=[0,300000,1000000,3000000,np.inf];bandq={}
for i in range(len(bands)-1):
 mask=(calpred>=bands[i])&(calpred<bands[i+1]);rs=res[mask]
 if len(rs)>=50:bandq[i]=float(np.quantile(rs,min(1,np.ceil((len(rs)+1)*.9)/len(rs)),method='higher'))
def predict(t):
 p=np.exp(model.predict(t));b=np.digitize(p,bands[1:-1]);qq=np.array([bandq.get(int(i),q)for i in b])
 return p,p*np.exp(-qq),p*np.exp(qq)
reports={}
for label,t in [('2024_calibration',cal),('2025_reproduction',hold),('2026_observed',obs)]:
 y=t.target.to_numpy(dtype=float);pred,lo,hi=predict(t);r={'all':evalm(y,pred,lo,hi),'median_league_role':evalm(y,medianPredict(train2,t)),'groups':{}}
 mask=t.priorPrice.notna().to_numpy()
 if sum(mask)>0:r['prior_price_persistence']=evalm(y[mask],t.priorPrice.to_numpy(dtype=float)[mask])
 for k,m in [('up_to_300k',y<=300000),('up_to_3m',y<=3000000),('above_3m',y>3000000)]:
  if sum(m)>5:r['groups'][k]=evalm(y[m],pred[m],lo[m],hi[m])
 for lg in sorted(t.destLeague.unique()):
  mask=t.destLeague.to_numpy()==lg
  if sum(mask)>10:r['groups'][lg]=evalm(y[mask],pred[mask],lo[mask],hi[mask])
 reports[label]=r
p,lo,hi=predict(p26);preds=[{'id':a.athlete,'league':a.destLeague,'macro':a.macro,'referenceYear':2026,'inputSeason':2025,'value':round(float(v)),'lower90':round(float(l)),'upper90':round(float(hh)),'observedMarket':None if pd.isna(a.target)else float(a.target),'observedDate':a.targetDate,'source':'Sporting-profile lagged reference; no current or past market value in estimator'}for a,v,l,hh in zip(p26.itertuples(),p,lo,hi)]
out={'method':'Predict next-year dated market assessment from previous season sporting features, age and origin/destination league. Choose estimator by 2023 validation MALE; 2024 split conformal calibration; 2025 and 2026 held from fitting and model selection. Market appraisal not transfer fee and not proof of undervaluation. No actual market feature in sporting estimator; previous price only separate benchmark. Conditional on source coverage and prior >=450 min, not all market players.','counts':{'train_to2022':len(train),'val2023':len(val),'train_to2023':len(train2),'cal2024':len(cal),'hold2025':len(hold),'obs2026':len(obs),'pred2026':len(p26)},'selection':scores,'selected':selected,'calibration':{'global_log_radius':q,'band_log_radius':bandq,'band_edges':[0,300000,1000000,3000000,None]},'reports':reports,'exclusions':dict(ex),'sourceHashes':{x:hashlib.sha256((D/x).read_bytes()).hexdigest()for x in ['biographies.json','current-players-2026.json']},'predictions':preds}
(P/'market-reference-validation-v73.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('selected',selected,'counts',out['counts'])
for k,r in reports.items():
 print(k,'all',r['all'],'cheap',r['groups'].get('up_to_300k'))
