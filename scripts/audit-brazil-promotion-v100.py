"""Compare club season points rates across promotion/relegation, controlling prior points share.
This is an observational audit, not a causal estimate: promotion/relegation and squad changes are endogenous."""
import argparse,json,collections
from pathlib import Path
import numpy as np
from scipy.special import logit,expit
from sklearn.linear_model import Ridge
ap=argparse.ArgumentParser();ap.add_argument('--matches',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
raw=json.load(open(a.matches));L=['BRA1','BRA2','BRA3','BRA4'];g=collections.defaultdict(lambda:[0.,0])
for r in raw:
 l=r['tournament']
 if l not in L:continue
 y=r['season']
 # 2026 C/D incomplete excluded; 2020 COVID rounds assigned league season, not calendar.
 if y not in range(2020,2026):continue
 for team,pts in [(r['home'],1 if r['hs']>r['as_'] else .5 if r['hs']==r['as_'] else 0),(r['away'],1 if r['as_']>r['hs'] else .5 if r['hs']==r['as_'] else 0)]:
  v=g[team,y,l];v[0]+=pts;v[1]+=1
by=collections.defaultdict(list)
for (i,y,l),(p,n) in g.items():
 if n>=12:by[i,y].append((p,n,l))
pairs=[]
for (i,y),rows in by.items():
 next_=by.get((i,y+1),[])
 if len(rows)!=1 or len(next_)!=1:continue
 p,n,l=rows[0];q,m,k=next_[0];p=(p+3)/(n+6);q=(q+3)/(m+6)
 # Role of competition shift estimated with same-club adjacent-season records.
 pairs.append(dict(id=i,year=y+1,old=l,new=k,p=p,q=q,n=n,m=m))
cols=L[1:]
def design(rows,withleague):
 X=[];Y=[]
 for r in rows:
  x=logit(r['p']);z=[x,x*x]
  if withleague:z+=[int(r['old']==l)-int(r['new']==l) for l in cols]
  X.append(z);Y.append(logit(r['q']))
 return np.array(X),np.array(Y)
def fit(rows,withleague):
 X,Y=design(rows,withleague);return Ridge(alpha=2).fit(X,Y)
report={}
for y in [2024,2025]:
 tr=[r for r in pairs if r['year']<y];te=[r for r in pairs if r['year']==y and r['old']!=r['new']]
 m=fit(tr,True);b=fit(tr,False);X,Y=design(te,True);X0,_=design(te,False)
 report[y]={'n':len(te),'with_transition_mae':float(np.mean(abs(expit(m.predict(X))-expit(Y)))),'without_transition_mae':float(np.mean(abs(expit(b.predict(X0))-expit(Y))))}
m=fit(pairs,True);f={'BRA1':0.};f.update({l:float(m.coef_[-3+i]) for i,l in enumerate(cols)})
# Coefficient is relative strength on logit points share; old→new is old - new.
rng=np.random.default_rng(100);group=collections.defaultdict(list)
for p in pairs:group[p['id']].append(p)
groups=list(group.values());boot=[]
for _ in range(240):
 rows=[r for k in rng.integers(0,len(groups),len(groups))for r in groups[k]]
 fit_=fit(rows,True);boot.append(fit_.coef_[-3:])
ci=np.quantile(boot,[.025,.975],axis=0)
summary={l:{'logitStrength':f[l],'index':float(2*expit(f[l])),'interval':list(map(float,2*expit(ci[:,i]))) if i>=0 else [1.,1.]} for i,l in enumerate(L,start=-1)}
trans=collections.Counter((r['old'],r['new']) for r in pairs if r['old']!=r['new'])
out={'method':'Adjacent seasons, ≥12 matches in both, same persistent club, smoothed win-equivalent points share; ridge regression of next-season logit share from prior share and square and division incidence; 2024/25 temporal holdout. Selection and squad changes limit causal interpretation.','pairs':len(pairs),'transitions':{'→'.join(k):v for k,v in trans.items()},'validation':report,'relative':summary}
a.out.write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
