"""Prospective value change, not intrinsic valuation. Origin season only, no future destination.
Train <=2022, select 2023, calibrate 2024, report 2025/2026. Actual price required in both years.
"""
from pathlib import Path
import json,collections,hashlib,datetime
import numpy as np,pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import roc_auc_score,average_precision_score
from scipy.stats import spearmanr
R=Path(__file__).resolve().parents[1];D=R/'dist'
bio=json.loads((D/'biographies.json').read_text())['players'];current=json.loads((D/'current-players-2026.json').read_text())['players']+json.loads((D/'current-latam-tactical-2026.json').read_text())['players']
def valid(h,y):
 v=h.get('value');d=h.get('valuationDate')
 return float(v) if isinstance(v,(float,int)) and v>0 and str(d).startswith(str(y)+'-') else None
def row(i,a,b,y):
 v=valid(a,y-1);t=valid(b,y)
 if not v or not t or a['league'] not in ['BRA1','BRA2','ARG','CLPD','PER1'] or not all(isinstance(a.get(k),(float,int))for k in ['age','minutes','games','starts','goals','assists']) or a['minutes']<450 or a['games']<=0:return None
 if str(b.get('valuationDate'))<=str(a.get('referenceDate') or f'{y-1}-12-31'):return None
 return {'id':i,'year':y,'price':v,'target':t,'change':np.log(t/v),'log_price':np.log(v),'age':a['age'],'age2':a['age']**2,'league':a['league'],'macro':a['macro'],'minutes':np.log1p(a['minutes']),'starts':a['starts']/a['games'],'g90':90*a['goals']/a['minutes'],'a90':90*a['assists']/a['minutes']}
rows=[]
for pid,p in bio.items():
 d=collections.defaultdict(list)
 for a in p['history']:d[a['season']].append(a)
 for y in range(2021,2026):
  if len(d[y-1])==len(d[y])==1:
   r=row(pid,d[y-1][0],d[y][0],y)
   if r:rows.append(r)
by=collections.defaultdict(list)
for a in current:by[str(a['id'])].append(a)
for i,d in by.items():
 if len(d)!=1 or i not in bio:continue
 h=[x for x in bio[i]['history'] if x['season']==2025]
 if len(h)==1:
  r=row(i,h[0],d[0],2026)
  if r:rows.append(r)
df=pd.DataFrame(rows);market=['log_price','age','age2'];sport=market+['minutes','starts','g90','a90'];cats=['league','macro']
def make(kind,features):
 prep=ColumnTransformer([('num',StandardScaler(),features),('cat',OneHotEncoder(handle_unknown='ignore',sparse_output=False),cats)])
 est=Ridge(alpha=10) if kind=='ridge' else GradientBoostingRegressor(n_estimators=150,max_depth=2,learning_rate=.05,loss='huber',random_state=76)
 return make_pipeline(prep,est)
def evaluation(t,p):
 y=t.change.to_numpy();v=t.price.to_numpy();q=np.exp(p)*v
 event=y>=np.log(1.25)
 rho=spearmanr(y,p).statistic if np.std(p)>0 else None
 top=np.argsort(-p,kind='stable')[:max(1,int(np.ceil(len(t)*.1)))];top_precision=float(np.mean(event[top])) if np.std(p)>0 else float(np.mean(event));
 return {'n':len(t),'top_decile_precision_growth25':top_precision,'mae_log_change':float(np.mean(abs(p-y))),'median_abs_eur':float(np.median(abs(q-t.target.to_numpy()))),'within_factor2':float(np.mean(abs(p-y)<=np.log(2))),'growth_event_share':float(np.mean(event)),'average_precision_growth25':float(average_precision_score(event,p)) if np.any(event) else None,'roc_auc_growth25':float(roc_auc_score(event,p)) if 0<event.sum()<len(event) else None,'spearman_change':float(rho)if rho is not None and np.isfinite(rho)else None}
train=df[df.year<=2022];val=df[df.year==2023];train2=df[df.year<=2023];cal=df[df.year==2024]
choices={f'{k}_{scope}':(k,features)for k in ('ridge','boost')for scope,features in [('market',market),('sport',sport)]}
selection={}
for name,(kind,features) in choices.items():m=make(kind,features);m.fit(train,train.change);selection[name]=evaluation(val,m.predict(val))
selected=min(selection,key=lambda k:selection[k]['mae_log_change']);models={}
for k,(kind,features) in choices.items():m=make(kind,features);m.fit(train2,train2.change);models[k]=m
m=models[selected];res=np.abs(cal.change.to_numpy()-m.predict(cal));q=float(np.quantile(res,min(1,np.ceil((len(res)+1)*.9)/len(res)),method='higher'))
out={'method':'Prior dated market value plus age/role/origin league and optional prior-season sports. Predict next-year log value change, no destination feature. Fixed train validation and calibration dates. A change >25% means recorded market appraisal growth, not actual investment return. No inference to unpriced athletes.','counts':df.groupby('year').size().to_dict(),'selection':selection,'selected':selected,'radius90':q,'reports':{}}
for y in (2024,2025,2026):
 t=df[df.year==y];results={'persistence':evaluation(t,np.zeros(len(t)))}
 for name,model in models.items():results[name]=evaluation(t,model.predict(t))
 pp=m.predict(t);results['chosen_interval_coverage']=float(np.mean(abs(t.change.to_numpy()-pp)<=q));results['chosen_lower_above_current']=float(np.mean(pp-q>0));results['prior_budget_groups']={str(cap):{name:evaluation(t[t.price<=cap],model.predict(t[t.price<=cap])) for name,model in models.items()} for cap in [300000,1000000,3000000] if sum(t.price<=cap)>=20};out['reports'][y]=results
(R/'docs/market-growth-validation-v85.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('counts',out['counts'],'selected',selected,'radius',q)
for y,rs in out['reports'].items():
 print(y,{k:(round(v['mae_log_change'],3),round(v['average_precision_growth25'],3)) for k,v in rs.items() if isinstance(v,dict) and 'mae_log_change' in v},'coverage',round(rs['chosen_interval_coverage'],3),'lower > current',round(rs['chosen_lower_above_current'],3))
