#!/usr/bin/env python3
"""League translation from one frozen Transfermarkt performance source; 2024 untouched test.
Usage: python scripts/calibrate-latam-leagues-v99.py --performances ... --profiles ... --out ...
"""
import argparse,csv,collections,datetime,hashlib,json,math
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge
from scipy.stats import spearmanr
ap=argparse.ArgumentParser()
for name in ['performances','profiles','out']:ap.add_argument('--'+name,required=True,type=Path)
a=ap.parse_args()
codes={'BRA1':'BRA1','BRA2':'BRA2','BRA3':'BRA3','BRA4':'BRA4','AR1N':'ARG','MEXA':'MEX1','MEX1':'MEX1','URU1':'URU1','URUC':'URU1','URUI':'URU1','COLP':'COL1','COL1':'COL1','CLPD':'CLPD','TDeA':'PER1','TDeC':'PER1','BO1A':'BOL1','B1AP':'BOL1','BO1C':'BOL1','EL1A':'ECU1','EL1S':'ECU1'}
profiles=collections.defaultdict(set); data=collections.Counter()
for x in csv.DictReader(a.profiles.open()):
 try:d=datetime.date.fromisoformat(x['date_of_birth'][:10])
 except:continue
 if x['main_position'] in ['Attack','Midfield','Defender']:profiles[x['player_id']].add((d,x['main_position']))
def year(x):
 s=x['season_name'];c=x['competition_id']
 if c in ['MEXA','MEX1']:
  if len(s)!=5 or s[2]!='/':return None
  try:return 2000+int(s[:2] if c=='MEXA' else s[-2:])
  except:return None
 try:return int(s) if len(s)==4 else None
 except:return None
def number(v):
 try:q=float(v);return q if np.isfinite(q) and q>=0 else None
 except:return None
# Numeric cells only; blanks are not zero. Deduplicate repeated translated labels.
raw=collections.defaultdict(set)
for x in csv.DictReader(a.performances.open()):
 c=x['competition_id'];y=year(x)
 if c not in codes or y not in range(2020,2025):continue
 i=x['player_id']
 if len(profiles[i])!=1:continue
 r=tuple(number(x[n]) for n in ('minutes_played','nb_on_pitch','goals','assists'))
 key=(i,y,c,x['team_id'])
 raw[key].add(r)
# Distinct phases/teams are nonoverlapping league fixtures; no cup or playoff data.
by=collections.defaultdict(list)
for (i,y,c,t),v in raw.items():
 if len(v)!=1:data['conflicting_duplicate']+=1;continue
 by[i,y,codes[c]].append((c,t,next(iter(v))))
rows=[]
for (i,y,l),parts in by.items():
 d,role=next(iter(profiles[i]));date=datetime.date(y,12,31);age=date.year-d.year-((date.month,date.day)<(d.month,d.day))
 if not 15<=age<=50:continue
 # One player-year league exposure; multi-club within same league is summed only across distinct team/phase keys.
 if not all(p[2][0] is not None for p in parts):continue
 mins=sum(p[2][0] for p in parts)
 if mins<450 or mins>6000:continue
 metrics={}
 for name,j in [('goals',2),('assists',3)]:
  known=all(p[2][j] is not None for p in parts)
  metrics[name]=sum(p[2][j] for p in parts) if known else None
 rows.append(dict(id=i,year=y,league=l,age=age,macro=role,minutes=mins,**metrics,parts=len(parts)))
by_year=collections.defaultdict(list)
for r in rows:by_year[r['id'],r['year']].append(r)
pairs=[]
for (i,y),v in by_year.items():
 w=by_year.get((i,y+1),[])
 if len(v)==1 and len(w)==1:pairs.append((v[0],w[0]))
leagues=sorted(set(codes.values())); cols=[l for l in leagues if l!='BRA1']
rng=np.random.default_rng(20261227)
out={'method':'Single-provider Transfermarkt salimt October 2025 snapshot; 2020–2023 development, 2024 held-out; calendar year and Apertura/Clausura, no cup/playoff; dedup by player/season/competition/club, preserve nulls; ≥450 min, one league per player-year; adjacent-season same-ID changes in smoothed goals/assists per 90 with age, position snapshot and initial rate. Inverse league incidence coefficient normalized to Brazil A; ridge regularization, player-cluster bootstrap. Exploratory, non-random coverage biased to known players; not causal league-strength rating.','codes':codes,'source_sha256':{k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in [('performances',a.performances),('profiles',a.profiles)]},'raw_conflicts':dict(data),'rows_by_league_year':[{ 'league':l,'year':y,'rows':sum(r['league']==l and r['year']==y for r in rows)}for l in leagues for y in range(2020,2025)],'rows':len(rows),'pairs':len(pairs),'metrics':{}}
for metric in ['goals','assists']:
 ps=[(x,y) for x,y in pairs if x[metric] is not None and y[metric] is not None]
 tr=[(x,y)for x,y in ps if y['year']<=2023];te=[(x,y)for x,y in ps if y['year']==2024]
 priors={role:90*sum(x[metric]for x in rows if x['year']<=2023 and x['macro']==role and x[metric] is not None)/sum(x['minutes']for x in rows if x['year']<=2023 and x['macro']==role and x[metric] is not None)for role in ['Attack','Midfield','Defender']}
 def rate(r):return max(.0001,90*(r[metric]+5*priors[r['macro']])/(r['minutes']+450))
 def design(p,league=True):
  X=[];Y=[];P=[];A=[]
  for x,y in p:
   z=[(x['age']-25)/10,((x['age']-25)/10)**2,np.log(x['minutes']/900),int(x['macro']=='Attack'),int(x['macro']=='Midfield'),np.log(rate(x))]
   if league:z+=[int(y['league']==l)-int(x['league']==l)for l in cols]
   X.append(z);Y.append(np.log(rate(y)/rate(x)));P.append(rate(x));A.append(rate(y))
  return np.array(X),np.array(Y),np.array(P),np.array(A)
 X,Y,_,_=design(tr); X0,Y0,_,_=design(tr,False)
 m=Ridge(alpha=10).fit(X,Y);m0=Ridge(alpha=10).fit(X0,Y0)
 # Player clustered bootstrap, category support/graph connectivity.
 edges=collections.defaultdict(set);moves=collections.Counter();moverids=collections.defaultdict(set)
 for x,y in tr:
  if x['league']!=y['league']:
   for u,v in [(x,y),(y,x)]:edges[u['league']].add(v['league']);moves[u['league']]+=1;moverids[u['league']].add(u['id'])
 reach={'BRA1'}
 while True:
  z=reach|set.union(*(edges[l]for l in reach))
  if z==reach:break
  reach=z
 clusters=collections.defaultdict(list)
 for j,(x,y)in enumerate(tr):clusters[x['id']].append(j)
 clusters=list(clusters.values());boot=[]
 for _ in range(240):
  chosen=rng.integers(0,len(clusters),len(clusters));ix=[j for k in chosen for j in clusters[k]]
  f=Ridge(alpha=10).fit(X[ix],Y[ix]);boot.append(np.exp(-f.coef_[-len(cols):]))
 boot=np.array(boot)
 factors={'BRA1':{'factor':1.,'ci95':[1.,1.],'moves':moves['BRA1'],'unique_movers':len(moverids['BRA1'])}}
 for j,l in enumerate(cols):
  factors[l]={'factor':float(np.exp(-m.coef_[-len(cols)+j])) if l in reach else None,'ci95':list(map(float,np.quantile(boot[:,j],[.025,.975]))) if l in reach else None,'moves':moves[l],'unique_movers':len(moverids[l])}
 def eval(p):
  if not p:return None
  x,y,prev,actual=design(p);x0,_,_,_=design(p,False);b=prev*np.exp(m0.predict(x0));v=prev*np.exp(m.predict(x))
  return {'n':len(p),'mae_previous':float(np.mean(abs(prev-actual))),'mae_no_league':float(np.mean(abs(b-actual))),'mae_league':float(np.mean(abs(v-actual))), 'movers':len([1 for x,y in p if x['league']!=y['league']])}
 tmove=[(x,y)for x,y in te if x['league']!=y['league']]
 out['metrics'][metric]={'train_pairs':len(tr),'test_pairs':len(te),'factors':factors,'test_all':eval(te),'test_moves':eval(tmove),'test_moves_by_league':{l:eval([(x,y)for x,y in tmove if l in (x['league'],y['league'])])for l in leagues},'train_prior':priors}
a.out.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
for metric,v in out['metrics'].items():
 print(metric,'train',v['train_pairs'],'test',v['test_all'],v['test_moves'])
 for l,x in v['factors'].items():print(l,x['unique_movers'],round(x['factor'],3) if x['factor'] is not None else None,x['ci95'],'test',v['test_moves_by_league'][l])
