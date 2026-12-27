"""Experimental market-only forecast, distinct from sporting score. No projection without anchor.
Inputs: exact V119 derived site, pinned Transfermarkt valuation snapshots. No V77 ungated ESPN.
"""
import argparse,collections,csv,datetime as dt,gzip,hashlib,json,math
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder,StandardScaler
p=argparse.ArgumentParser();p.add_argument('--dist',type=Path,required=True);p.add_argument('--sources',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();D=a.dist;O=a.out;O.mkdir(exist_ok=True,parents=True)
files={}
def read(path):
 files[str(path.name)]=hashlib.sha256(path.read_bytes()).hexdigest()
 if path.suffix=='.gz':
  with gzip.open(path,'rt') as f:return json.load(f)
 return json.loads(path.read_text())
def date(x):
 try:return dt.date.fromisoformat(str(x)[:10])
 except (ValueError,TypeError):return None
def number(x):return isinstance(x,(float,int)) and not isinstance(x,bool) and math.isfinite(x)
def canonical(x):return str(x).isdigit()
cohort=collections.defaultdict(dict)
def add(pid,year,league,birth,age,games,evidence):
 pid=str(pid); b=date(birth)
 if not canonical(pid) or not 2020<=year<=2025 or not number(games) or games<=0:return
 if b: age=year-b.year
 if not number(age) or not 15<=age<=50:return
 k=(pid,year);v=cohort[k].setdefault(league,{'ages':set(),'evidence':set()});v['ages'].add(int(age));v['evidence'].add(evidence)
for pid,b in read(D/'biographies.json')['players'].items():
 if 'dateOfBirth' in (b.get('conflicts') or {}):continue
 for r in b.get('history',[]):
  year=r['season']; cutoff=dt.date(year,12,31)
  if date(r.get('referenceDate')) and date(r['referenceDate'])>cutoff:continue
  add(pid,year,r['league'],b.get('dateOfBirth'),r.get('age'),r.get('games'),'TCC original')
gate=D/'historical-identity-gate-v118'
for f in sorted(gate.glob('*espn-partidas.json.gz')):
 lg,y=f.name.split('-')[:2]; y=int(y)
 for r in read(f)['rows'].values():
  if r[10] and canonical(r[4]) and date(r[6]):add(r[4],y,lg,r[6],None,r[3][1],'V119 gate ESPN')
# Only verified CBF roster rows with independent exact DOB match; AUF allowlist exact.
cbf=read(D/'cbf-metadata-v119.json')['players'];au=read(D/'auf-identity-reconciliation-v117.json')['allowlist']
for f in sorted((D/'historical-overlays/list').glob('*.json.gz')):
 if not f.name.startswith(('BRA3-','BRA4-','URU1-')):continue
 for r in read(f)['players']:
  i=str(r['id']);b=r.get('dateOfBirth');sid=str(r.get('sourceId',''))
  if r['league'] in ('BRA3','BRA4'):
   m=cbf.get(sid[4:]) if sid.startswith('cbf:') else None
   if not (r.get('identityVerified') and not r.get('identityQuarantined') and m and b and b==m.get('dob')):continue
  else:
   e=au.get(r.get('observationKey'))
   if not r.get('identityVerified'):
    if not (e and e['id']==i and e['sourceId']==sid and e['sourceFile']==r.get('sourceFile') and e['sourceOrdinal']==r.get('sourceOrdinal') and e['club']==r.get('club') and e['year']==r['season'] and e['dobAUF']==b):continue
    b=e['dobTM']
  add(i,r['season'],r['league'],b,r.get('age'),r.get('games'),'CBF + DOB metadata' if r['league'].startswith('BRA') else 'AUF verified / exact allowlist')
# Only one league in origin year for this experiment (no transfer over-counting).
orig=[];ambiguous=0
for (i,y),v in cohort.items():
 if len(v)!=1:ambiguous+=1;continue
 lg,e=next(iter(v.items()))
 if len(e['ages'])!=1:ambiguous+=1;continue
 orig.append(dict(id=i,origin=y,league=lg,age=next(iter(e['ages'])),evidence=';'.join(sorted(e['evidence']))))
current=json.loads((O/'current-candidates.json').read_text());ids=set(r['id'] for r in orig)|set(r['id'] for r in current)
vals=collections.defaultdict(lambda:collections.defaultdict(set))
def val(i,d,v):
 d=date(d)
 if i in ids and d and d<=dt.date(2026,12,27) and number(v) and v>0:vals[i][d].add(float(v))
for path,dcol,vcol in [(a.sources/'tcc-scouting-data/player_valuations.csv.gz','date','market_value_in_eur'),(a.sources/'halftime-tm-historical/player_market_value.csv','date_unix','value')]:
 files[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
 op=gzip.open if path.suffix=='.gz' else open
 with op(path,'rt') as f:
  for r in csv.DictReader(f):
   if r['player_id'] not in ids:continue
   try:v=float(r[vcol])
   except (ValueError,TypeError):continue
   val(r['player_id'],r[dcol],v)
# Market history curated snapshot, including explicit conflict markers.
for f in ['market-asof-history.json','market-asof-update-v99.json']:
 for i,rs in read(D/f).get('players',{}).items():
  if i not in ids:continue
  for r in rs:
   if r.get('conflict') and date(r.get('date')):vals[i][date(r['date'])].add(-1)
   else:val(i,r.get('date'),r.get('value'))
observations=[];skips=collections.Counter(); noTarget=collections.Counter()
for r in orig:
 y=r['origin'];cut=dt.date(y,12,31);end=dt.date(y+1,6,30);v=vals[r['id']]
 prev=sorted(d for d in v if d<=cut);nxt=sorted(d for d in v if cut<d<=end)
 if not prev:skips['no_anchor']+=1;continue
 d=prev[-1];fresh=(cut-d).days
 if len(v[d])!=1 or min(v[d])<=0:skips['conflicting_anchor']+=1;continue
 if fresh>730:skips['anchor_over_730_days']+=1;continue
 if not nxt:noTarget[(r['league'],y+1)]+=1;continue
 t=nxt[-1]
 if len(v[t])!=1 or min(v[t])<=0:skips['conflicting_target']+=1;continue
 anchor=next(iter(v[d]));future=next(iter(v[t]))
 # prior trend only from dates known at origin. No imputation of unobserved sporting events.
 older=[q for q in prev[:-1] if len(v[q])==1 and min(v[q])>0]
 prevdate=older[-1] if older else None
 trend=math.log(anchor/next(iter(v[prevdate]))) if prevdate else 0.
 interval=(d-prevdate).days if prevdate else 0
 observations.append({**r,'year':y+1,'anchor':anchor,'anchorDate':d.isoformat(),'target':future,'targetDate':t.isoformat(),'freshDays':fresh,'fresh':math.log1p(fresh),'log_anchor':math.log(anchor),'age2':r['age']**2,'trend':trend,'trendKnown':int(bool(prevdate)),'trendGap':math.log1p(interval),'count':math.log1p(len(prev)),'change':math.log(future/anchor)})
df=pd.DataFrame(observations)
print('origins',len(orig),'ambiguous',ambiguous,'observed targets',df.groupby('year').size().to_dict(),'skips',dict(skips),flush=True)
f0=['log_anchor','age','age2','fresh'];f1=f0+['trend','trendKnown','trendGap','count']
def pipeline(kind,features,league):
 tr=[('num',StandardScaler(),features)]
 if league:tr.append(('league',OneHotEncoder(handle_unknown='ignore',sparse_output=False),['league']))
 m=Ridge(alpha=12) if kind=='ridge' else GradientBoostingRegressor(loss='huber',n_estimators=100,max_depth=2,learning_rate=.045,random_state=23)
 return make_pipeline(ColumnTransformer(tr),m)
train=df[df.year<=2022];select=df[df.year==2023];refit=df[df.year<=2023];cal=df[df.year==2024]
def mae(t,delta):return float(np.mean(np.abs(t.change.to_numpy()-delta)))
selection={'persistence':mae(select,np.zeros(len(select)))};options={}
for kind in ['ridge','huber']:
 for j,features in enumerate([f0,f1]):
  for lg in [False,True]:
   model=pipeline(kind,features,lg);model.fit(train,train.change);v=model.predict(select)
   for w in [.25,.5,.75,1.]:
    key=f'{kind}_f{j}_league{int(lg)}_w{w}'
    selection[key]=mae(select,v*w);options[key]=(kind,features,lg,w)
chosen=min(selection,key=selection.get);print('selected',chosen,selection[chosen],flush=True)
if chosen=='persistence':raw=lambda t:np.zeros(len(t))
else:
 kind,features,lg,w=options[chosen];model=pipeline(kind,features,lg);model.fit(refit,refit.change);raw=lambda t:model.predict(t)*w
# Calibration only, anchored price bands and stale vs fresh. No use of evaluation targets.
bounds=np.log([300000,1000000,3000000])
def bands(t):return np.digitize(t.log_anchor.to_numpy(),bounds)
def stale(t):return (t.freshDays.to_numpy()>365).astype(int)
res=cal.change.to_numpy()-raw(cal);b=bands(cal);z=stale(cal)
offset={};radius={}
def q(x):return float(np.quantile(np.abs(x),min(1,math.ceil((len(x)+1)*.9)/len(x)),method='higher')) if len(x) else None
for i in range(4):
 for j in range(2):
  mask=(b==i)&(z==j)
  if mask.sum()<60:mask=b==i
  if mask.sum()<60:mask=np.ones(len(cal),bool)
  v=res[mask];off=float(np.median(v));offset[(i,j)]=off;radius[(i,j)]=q(v-off)
def predict(t):
 keys=list(zip(bands(t),stale(t)));x=raw(t)+np.array([offset[k] for k in keys]);r=np.array([radius[k] for k in keys]);return x,r
def eval_group(t,delta,rad):
 if len(t)==0:return None
 err=delta-t.change.to_numpy();p=t.anchor.to_numpy()*np.exp(delta);target=t.target.to_numpy();base=abs(t.change.to_numpy());diff=abs(err)-base
 rng=np.random.default_rng(20261227)
 # one origin per athlete/year in each test slice
 bs=np.array([np.mean(rng.choice(diff,size=len(diff),replace=True)) for _ in range(1000)])
 return {'n':len(t),'maePersistence':float(np.mean(base)),'maeModel':float(np.mean(abs(err))),'deltaMAE':float(np.mean(diff)),'ciDelta95':[float(v) for v in np.quantile(bs,[.025,.975])],'abovePct':float(np.mean(p>target+1e-6)*100),'medianRatio':float(np.median(p/target)),'intervalCoveragePct':float(np.mean(abs(err)<=rad)*100),'medianAbsoluteErrorEUR':float(np.median(abs(p-target)))}
results={};metrics=[]
for y in [2025,2026]:
 t=df[df.year==y].copy();pred,rad=predict(t);res={'all':eval_group(t,pred,rad),'league':{},'budget':{},'freshness':{}}
 for lg in sorted(t.league.unique()):
  mask=t.league.to_numpy()==lg;res['league'][lg]=eval_group(t[mask],pred[mask],rad[mask])
 for cap in [300000,1000000,3000000]:
  mask=t.anchor.to_numpy()<=cap;res['budget'][str(cap)]=eval_group(t[mask],pred[mask],rad[mask])
 for key,mask in [('fresh',t.freshDays.to_numpy()<=365),('stale',t.freshDays.to_numpy()>365)]:
  res['freshness'][key]=eval_group(t[mask],pred[mask],rad[mask])
 results[str(y)]=res;print(y,'overall',res['all'],flush=True)
# Gate: only leagues with ≥60 test rows each year, non-worsening point MAE both years,
# and interval coverage ≥80%; no promise of future performance. Stale subgroup separately.
allowed=[]
for lg in sorted(df.league.unique()):
 rr=[results[str(y)]['league'].get(lg) for y in [2025,2026]]
 if all(x and x['n']>=60 and x['deltaMAE']<=0 and x['intervalCoveragePct']>=80 for x in rr):allowed.append(lg)
stale_allowed=all((v:=results[str(y)]['freshness']['stale']) and v['n']>=60 and v['deltaMAE']<=0 and v['intervalCoveragePct']>=80 for y in [2025,2026])
out={'status':'research_only_not_operational','sourceHashes':files,'origins':len(orig),'ambiguous':ambiguous,'countsByYear':df.groupby('year').size().to_dict(),'countsByLeagueYear':df.groupby(['league','year']).size().reset_index(name='n').to_dict('records'),'skipReasons':dict(skips),'noObservedH1Target':[{'league':k[0],'year':k[1],'n':v} for k,v in sorted(noTarget.items())],'selection':selection,'chosen':chosen,'calibration':{f'{i}|{j}':{'offset':offset[i,j],'radius':radius[i,j]} for i,j in offset},'results':results,'eligibleLeaguesExploratory':allowed,'staleSubgroupPasses':stale_allowed,'limitations':'Only observed subsequent appraisal, conditional selection; retrospective already-known test years, no blind holdout or success-of-transfer target; market-only separate from sporting score. Identity/league gates retain only exact V119 evidence and original core. Do not publish automatically.'}
(O/'market-fallback-experiment.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print('league gate',allowed,'stale passes',stale_allowed,flush=True)
for r in json.loads((O/'confirmed-7.json').read_text())['rows']:
 if r['date'].startswith('2026') and r['league']=='BRA2':val(r['tmId'],r['date'],r['value'])

# Candidate inference only. Require exact DOB from independent official/provider record and TM.
# Existing forecast model remains preferred. No multiple-league conflicts.
bio=read(D/'current-biometry-2026.json')['players']
birth=collections.defaultdict(set)
for f in [a.sources/'tcc-scouting-data/players.csv.gz',a.sources/'halftime-tm-historical/player_profiles.csv']:
 files[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
 op=gzip.open if f.suffix=='.gz' else open
 with op(f,'rt') as file:
  for q in csv.DictReader(file):
   if q['player_id'] not in ids:continue
   d=date(q.get('date_of_birth'))
   if d:birth[q['player_id']].add(d)
# Expand independent immutable provider IDs from local official CBF profile captures.
provider_birth=collections.defaultdict(set)
for file in [a.sources/'halftime-cbf-profiles-2026.jsonl',a.sources/'halftime-cbf-lower-current-profiles.jsonl']:
 files[file.name]=hashlib.sha256(file.read_bytes()).hexdigest()
 with file.open() as f:
  for line in f:
   try:q=json.loads(line)
   except ValueError:continue
   b=date(q.get('dob'))
   if b and q.get('cbfId') and 'cbf.com.br/' in str(q.get('source','')):provider_birth['cbf:'+str(q['cbfId'])].add(b)
for i,q in read(D/'cbf-metadata-v119.json')['players'].items():
 b=date(q.get('dob'))
 if b:provider_birth['cbf:'+i].add(b)
for file in [a.sources/'halftime-espn-historical-rosters.jsonl',a.sources/'halftime-espn-historical-rosters-brazil.jsonl',a.sources/'halftime-espn-brazil-rosters-2026.jsonl']:
 files[file.name]=hashlib.sha256(file.read_bytes()).hexdigest()
 with file.open() as f:
  for line in f:
   try:q=json.loads(line)
   except ValueError:continue
   if q.get('valid') is False:continue
   for r in q.get('players',[]):
    b=date(r.get('dob') or r.get('dateOfBirth'))
    if b and r.get('id'):provider_birth['espn:'+str(r['id'])].add(b)
groups=collections.defaultdict(list)
for q in current:groups[q['id']].append(q)
candidate=[];excluded=collections.Counter();cut=dt.date(2026,12,27)
for i,rr in groups.items():
 if any(r['existingProjection'] for r in rr):continue
 if len(set(r['league'] for r in rr))!=1:excluded['multi_league']+=1;continue
 r=rr[0]
 if r['league'] not in allowed:excluded['league_gate']+=1;continue
 if not r.get('sourceIds'):excluded['no_id_evidence']+=1;continue
 if r['carriedForward']:excluded['stale_anchor_gate']+=1;continue
 obs={date(q.get('dateOfBirth')) for q in rr if date(q.get('dateOfBirth'))}
 b=date(bio.get(i,{}).get('dateOfBirth'))
 if b:obs.add(b)
 for x in rr:
  for sid in x.get('sourceIds',[]):obs|=provider_birth[sid]
 if not obs:excluded['provider_DOB_absent']+=1;continue
 if len(obs)!=1:excluded['provider_DOB_conflict']+=1;continue
 if birth[i]!=obs:excluded['TM_DOB_absent_or_mismatch']+=1;continue
 b=next(iter(obs));age=2026-b.year
 if not 15<=age<=50 or abs(r['age']-age)>1:excluded['age_conflict']+=1;continue
 d=date(r['anchorDate']);anchor=float(r['anchor']);v=vals[i]
 past=sorted(x for x in v if x<=cut)
 if not past or past[-1]!=d or v[d]!={anchor}:excluded['anchor_mismatch']+=1;continue
 older=[q for q in past[:-1] if len(v[q])==1 and min(v[q])>0]
 olderdate=older[-1] if older else None
 candidate.append(dict(id=i,league=r['league'],age=age,age2=age**2,anchor=anchor,anchorDate=d.isoformat(),fresh=math.log1p((cut-d).days),freshDays=(cut-d).days,log_anchor=math.log(anchor),trend=math.log(anchor/next(iter(v[olderdate]))) if olderdate else 0.,trendKnown=int(bool(olderdate)),trendGap=math.log1p((d-olderdate).days) if olderdate else 0.,count=math.log1p(len(past)),minutes=max(q['minutes'] or 0 for q in rr),evidence='exact current provider ID/DOB and TM DOB; exact last dated market anchor'))
c=pd.DataFrame(candidate)
forecast=[]
if len(c):
 pred,rad=predict(c)
 for j,r in enumerate(c.itertuples()):
  forecast.append(dict(id=r.id,league=r.league,originYear=2026,targetCutoff='2027-06-30',priorMarketDate=r.anchorDate,priorMarketEUR=int(r.anchor),forecastMedianEUR=max(1,int(round(r.anchor*np.exp(pred[j])/1000)*1000)),lower90EUR=max(1,int(round(r.anchor*np.exp(pred[j]-rad[j])/1000)*1000)),upper90EUR=max(1,int(round(r.anchor*np.exp(pred[j]+rad[j])/1000)*1000)),method='V122-H1-market-only-exploratory',minutes=r.minutes,evidence=r.evidence))
(O/'forecast-candidate.json').write_text(json.dumps({'status':'research_only_not_operational','method':'separate market history fallback; do not combine with sporting score','sourceHashes':files,'n':len(forecast),'exclusions':dict(excluded),'coverage':dict(collections.Counter(r['league'] for r in forecast)),'players':forecast},indent=2,ensure_ascii=False))
print('candidate forecasts',len(forecast),'league counts',dict(collections.Counter(r['league'] for r in forecast)),'exclusions',dict(excluded),flush=True)
