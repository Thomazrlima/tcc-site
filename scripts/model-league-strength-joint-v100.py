"""Independent competitive-strength model from actual fixture results; no goals/assists from players.
Train ≤2023, tune 2024, held-out 2025 then rolling 2026. Draws count 0.5 of win.
"""
import argparse,collections,datetime,json,math,re,unicodedata
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.optimize import minimize
from scipy.special import expit,logit
from sklearn.linear_model import Ridge
from scipy.stats import norm
ap=argparse.ArgumentParser();ap.add_argument('--cache',type=Path,required=True);ap.add_argument('--site',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
L=['BRA1','BRA2','BRA3','BRA4','ARG','MEX1','COL1','CLPD','PER1','ECU1','BOL1','URU1']; cups=['CUP','LIB','SUD','CWC','IC']
def normal(s):
 s=unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower()
 return ' '.join(re.findall('[a-z0-9]+',s))
def names(team):return {normal(team.get(k,''))for k in ['name','shortDisplayName','displayName','location']}-{''}
def cbfname(s):return normal(re.sub(r'\s*/\s*[A-Z]{2}\s*$','',s))
def parse(e,l):
 c=e['competitions'][0];status=c.get('status',{}).get('type',{})
 if not status.get('completed') or status.get('name') in ['STATUS_CANCELED','STATUS_POSTPONED','STATUS_ABANDONED','STATUS_FORFEIT']:return None
 # ESPN final score often includes extra time; exclude ET/SO/penalty shootout matches in primary test.
 if 'PENAL' in status.get('name','') or 'SHOOTOUT' in status.get('name','') or 'EXTRA_TIME' in status.get('name',''):return None
 rr=c.get('competitors',[]);side={r['homeAway']:r for r in rr if 'homeAway'in r}
 if set(side)!= {'home','away'}:return None
 h,aw=side['home'],side['away']
 try:hs,as_=int(h['score']),int(aw['score'])
 except:return None
 day=e['date'][:10];season=int(e['season']['year']);year=int(day[:4])
 if not 2020<=year<=2026 or day>'2026-12-27':return None
 return dict(id='ESPN:'+str(e['id']),date=day,season=season,year=year,tournament=l,home=str(h['team']['id']),away=str(aw['team']['id']),hs=hs,as_=as_,neutral=bool(c.get('neutralSite') or l=='CWC'),home_names=list(names(h['team'])),away_names=list(names(aw['team'])))
events={}; membership=collections.defaultdict(set);espnames=collections.defaultdict(set)
for f in sorted(args.cache.glob('*.json')):
 z=f.stem.rsplit('-',1)
 if len(z)!=2 or z[0] not in L+cups:continue
 l=z[0]
 for e in json.load(open(f)).get('events',[]):
  r=parse(e,l)
  if r is None:continue
  events[r['id']]=r
  for side in ['home','away']:
   key=(r['season'],r[side])
   espnames[key].update(r[side+'_names'])
   if l in L:membership[key].add(l)
# CBF D games, exact full normalized names (state suffix retained for identity),
# and uniquely matched ESPN Copa participants not already in A/B/C in same season.
dnames=collections.defaultdict(set);draw=[]
for season in range(2020,2027):
 p=args.cache/f'CBF-D-{season}.json'
 if p.exists():
  for mid,g in json.load(open(p)).items():
   try:day=datetime.datetime.strptime(g['Date'],'%d/%m/%Y').date().isoformat();s=re.fullmatch(r'\s*(\d+)\s*[xX]\s*(\d+)\s*',g['Result'])
   except:continue
   if not s:continue
   if day<'2020-01-01' or day>'2026-12-27':continue
   h,aw=g['Home'],g['Away'];dnames[season].update([h,aw]);draw.append((season,mid,day,h,aw,int(s[1]),int(s[2])))
 # 2026 roster membership allows cross-cup mapping even without D domestic match scores.
 data=args.site/'dist'/'latam-data'/f'BRA4-{season}.json'
 if data.exists():dnames[season].update(r[2]for r in json.load(open(data))if r[2])
# ESPN Série C 2026 returns no matches: establish cup membership from official CBF 2026 clubs.
# Exact normalized name must be unique across C/D and not already classified in A/B.
ccup={i for e in events.values()if e['tournament']=='CUP' and e['season']==2026 for i in (e['home'],e['away'])}
cnames={r[2]for r in json.load(open(args.site/'dist'/'latam-data'/'BRA3-2026.json')) if r[2]}
crosswalk={};cross=[]
for raw in cnames:
 z=cbfname(raw)
 if sum(cbfname(s)==z for s in cnames|dnames[2026])!=1:continue
 hits=[i for i in ccup if z in espnames.get((2026,i),set()) and not membership.get((2026,i))]
 if len(hits)==1:
  membership[2026,hits[0]].add('BRA3')
  cross.append({'year':2026,'cbf':raw,'espnId':hits[0],'basis':'unique exact CBF C roster and Copa do Brasil 2026 name; not mapped A/B'})

for y,nn in dnames.items():
 for raw in nn:
  z=cbfname(raw)
  same=[n for n in nn if cbfname(n)==z]
  if len(same)!=1 or (y==2026 and z in {cbfname(n) for n in cnames}):continue
  hits=[i for (yy,i),ns in espnames.items()if yy==y and z in ns and not membership.get((y,i))]
  # Only Copa do Brasil participants whose normalized club name is unique.
  cupids={i for e in events.values()if e['tournament']=='CUP' and e['season']==y for i in (e['home'],e['away'])}
  hits=[i for i in hits if i in cupids]
  if len(hits)==1:crosswalk[y,raw]=hits[0];membership[y,hits[0]].add('BRA4');cross.append({'year':y,'cbf':raw,'espnId':hits[0],'basis':'unique exact normalized club name in CBF D + Copa do Brasil, not mapped to A/B/C'})
# Reuse a stable ESPN club ID across D seasons if exact name uniquely identifies the
# club among all Brazilian domestic/cup clubs and all CBF D state-qualified names.
brazil_ids={i for (y,i),ls in membership.items()if ls&{'BRA1','BRA2','BRA3','BRA4'}}
brazil_ids|={i for e in events.values()if e['tournament']=='CUP' for i in [e['home'],e['away']]}
all_d=collections.defaultdict(set)
for nn in dnames.values():
 for n in nn:all_d[cbfname(n)].add(normal(n))
byname=collections.defaultdict(set)
for (y,i),ns in espnames.items():
 if i in brazil_ids:
  for n in ns:byname[n].add(i)
for y,nn in dnames.items():
 for raw in nn:
  if (y,raw) in crosswalk:continue
  z=cbfname(raw);hits=byname.get(z,set())
  if len(all_d[z])!=1 or len(hits)!=1:continue
  i=next(iter(hits))
  if membership.get((y,i),set())&{'BRA1','BRA2','BRA3'}:continue
  crosswalk[y,raw]=i;membership[y,i].add('BRA4')
  cross.append({'year':y,'cbf':raw,'espnId':i,'basis':'unique exact name across all Brazilian competition seasons and CBF state-qualified D names'})
def d_id(y,s):return crosswalk.get((y,s),'CBFD:'+normal(s))
for y,mid,day,h,aw,hs,as_ in draw:
 i,j=d_id(y,h),d_id(y,aw)
 if i==j:continue
 membership[y,i].add('BRA4');membership[y,j].add('BRA4')
 events[f'CBF:{y}:{mid}']=dict(id=f'CBF:{y}:{mid}',date=day,year=int(day[:4]),season=y,tournament='BRA4',home=i,away=j,hs=hs,as_=as_,neutral=False,home_names=[h],away_names=[aw])
rows=[];skips=collections.Counter()
for r in events.values():
 l=r['tournament']
 if l in L:lh=la=l
 else:
  def find(side):
   m=membership.get((r['season'],r[side]),set())
   return next(iter(m))if len(m)==1 else None
  lh,la=find('home'),find('away')
  if lh is None or la is None:skips[l]+=1;continue
 if lh not in L or la not in L:continue
 r['lh']=lh;r['la']=la;r['y']=float(r['hs']>r['as_'])+.5*float(r['hs']==r['as_']);rows.append(r)
rows.sort(key=lambda r:r['date'])
leagues=[l for l in L if l!='BRA1'];teams=sorted({r[k]for r in rows for k in ['home','away']})
keys={'home':0,**{l:i+1 for i,l in enumerate(leagues)},**{'t:'+t:i+1+len(leagues) for i,t in enumerate(teams)}}
def matrix(rr,clubs=True,league=True):
 coord=[];ij=[]
 for k,r in enumerate(rr):
  v={}
  if not r['neutral']:v[0]=1.
  if league:
   for l,s in [(r['lh'],1.),(r['la'],-1.)]:
    if l!='BRA1':ix=keys[l];v[ix]=v.get(ix,0)+s
  if clubs:
   for t,s in [(r['home'],1.),(r['away'],-1.)]:
    ix=keys['t:'+t];v[ix]=v.get(ix,0)+s
  for ix,s in v.items():
   if s:ij.append((k,ix));coord.append(s)
 x=csr_matrix((coord,tuple(np.array(ij).T)),shape=(len(rr),len(keys)))
 return x,np.array([r['y']for r in rr])
def promotion_prior(rr):
 # Aggregate observed domestic results to team-season; do not use season outcomes after train cutoff.
 g=collections.defaultdict(lambda:[0.,0]); brazil=['BRA1','BRA2','BRA3','BRA4'];last=min(2025,max(r['year']for r in rr))
 for r in rr:
  l=r['tournament'];y=r['season']
  if l not in brazil or y>last:continue
  for i,p in [(r['home'],r['y']),(r['away'],1-r['y'])]:
   g[i,y,l][0]+=p;g[i,y,l][1]+=1
 by=collections.defaultdict(list)
 for (i,y,l),(p,n)in g.items():
  if n>=12:by[i,y].append((l,(p+3)/(n+6)))
 X=[];Y=[]
 for (i,y),a in by.items():
  b=by.get((i,y+1),[])
  if len(a)!=1 or len(b)!=1:continue
  l,p=a[0];k,q=b[0];x=logit(p)
  X.append([x,x*x]+[int(l==j)-int(k==j)for j in brazil[1:]]);Y.append(logit(q))
 model=Ridge(alpha=2).fit(X,Y)
 P=[];target=[]
 for j,l in enumerate(brazil[1:]):
  v=np.zeros(len(keys));v[keys[l]]=1.
  ids={i for (y,i),ls in membership.items() if y==last and ls=={l} and 't:'+i in keys};ref={i for (y,i),ls in membership.items() if y==last and ls=={'BRA1'} and 't:'+i in keys}
  for i in ids:v[keys['t:'+i]]+=1/len(ids)
  for i in ref:v[keys['t:'+i]]-=1/len(ref)
  P.append(v);target.append(model.coef_[-3+j])
 return np.asarray(P),np.asarray(target)
def fit(rr,lpen,cpen,clubs=True,league=True,half=3,prior_weight=0):
 X,y=matrix(rr,clubs,league);last=max(r['year']for r in rr);w=np.array([2**(-(last-r['year'])/half) for r in rr])
 penalty=np.array([0.5]+[lpen]*len(leagues)+[cpen]*len(teams))
 active=np.unique(X.indices);Xs=X[:,active];ps=penalty[active];scale=w.sum()
 if prior_weight: P,t=promotion_prior(rr);P=P[:,active]
 def loss(b):
  q=Xs@b;v=(np.logaddexp(0,q)-y*q)@w+.5*np.sum(ps*b*b)
  grad=np.asarray(Xs.T@((expit(q)-y)*w)).ravel()+ps*b
  if prior_weight:
   error=P@b-t;v+=.5*prior_weight*(error@error);grad+=prior_weight*P.T@error
  return float(v)/scale,grad/scale
 m=minimize(loss,np.zeros(len(active)),jac=True,method='L-BFGS-B',options={'maxiter':300,'ftol':1e-10,'gtol':1e-7,'maxls':50})
 assert m.success,m.message
 b=np.zeros(len(keys));b[active]=m.x;return b
def evaluate(rr,b,clubs=True,league=True):
 if not rr:return None
 X,y=matrix(rr,clubs,league);p=expit(X@b)
 return {'n':len(rr),'log_loss':float(np.mean(-y*np.log(np.clip(p,1e-10,1))-(1-y)*np.log(np.clip(1-p,1e-10,1)))),'mae_expected_points':float(np.mean(abs(y-p)))}
train=lambda y:[r for r in rows if r['year']<=y]
crosses=lambda y:[r for r in rows if r['year']==y and r['lh']!=r['la']]
# Tune only on 2024 cross-league matches; do not tune against 2025 or 2026.
grid=[]
for lp in [1.,4.,12.]:
 for cp in [5.,15.,40.]:
  b=fit(train(2023),lp,cp);v=evaluate(crosses(2024),b);grid.append((v['log_loss'],lp,cp))
_,lp,cp=min(grid)
joint_candidates=[]
def league_means(x,y):
 vals=[]
 for l in ['BRA1','BRA2','BRA3','BRA4']:
  ids={i for (yy,i),ls in membership.items()if yy==y and ls=={l} and 't:'+i in keys}
  z=(x[keys[l]] if l!='BRA1' else 0.)+np.mean([x[keys['t:'+i]] for i in ids]);vals.append(float(z))
 return vals
for w in [0,20,50,100,200,500,1000]:
 b=fit(train(2023),lp,cp,prior_weight=w);v=evaluate(crosses(2024),b);means=league_means(b,2023)
 ordered=all(x>=y for x,y in zip(means,means[1:]))
 joint_candidates.append({'weight':w,'test2024':v,'domestic_order':ordered,'domestic_means':means})
eligible=[j for j in joint_candidates if j['domestic_order']]
if not eligible:
 prior=promotion_prior(train(2023))[1].tolist();args.out.mkdir(parents=True,exist_ok=True);(args.out/'joint-negative-v100.json').write_text(json.dumps({'result':'No hierarchy-compatible candidate on 2024 development test. Not deployed.','candidates':joint_candidates,'promotion_prior_2023':prior},indent=2));print('no order; candidates',joint_candidates,'promotion prior',prior,flush=True)
 raise SystemExit('No hierarchy-compatible empirically anchored candidate')
best=min(eligible,key=lambda j:j['test2024']['log_loss']);pw=best['weight']
print('joint validation candidates',joint_candidates,'selected',pw,flush=True)

report={}
for y in [2025,2026]:
 rr=train(y-1);te=crosses(y)
 b=fit(rr,lp,cp,prior_weight=pw);b0=fit(rr,lp,cp,clubs=False,league=False);bl=fit(rr,lp,cp,clubs=False,league=True)
 report[y]={'cross_league':evaluate(te,b),'home_only':evaluate(te,b0,False,False),'league_only':evaluate(te,bl,False,True),'per_league':{l:evaluate([r for r in te if l in [r['lh'],r['la']]],b)for l in L}}
# Strength as neutral expected points share versus equal-mean Brazilian A reference.
# Freeze as-of 31 Dec 2025 for the 2026 baseline; post-2026 fit is supplemental current estimate.
b=fit(train(2025),lp,cp,prior_weight=pw);latest=fit(train(2026),lp,cp,prior_weight=pw)
# League coefficient alone is not identified independently of club residuals. Average the
# full fitted club ability over the last completed-season membership, equal club weighting.
def average_ability(x,l):
 ids={i for (y,i),ls in membership.items() if y==2025 and ls=={l} and 't:'+i in keys}
 assert ids,l
 return (float(x[keys[l]]) if l!='BRA1' else 0.)+float(np.mean([x[keys['t:'+i]] for i in ids])),len(ids)
def idx(x,l):
 u,n=average_ability(x,l); ref,_=average_ability(x,'BRA1')
 return float(2*expit(u-ref))

# Statistical uncertainty: cluster outcomes by calendar year / bootstrap training years;
# provide cross-match counts and spread across three prechosen ridge choices; no false precise CI.
st={}
sensitivity_models=[fit(train(2025),x,cp,prior_weight=pw)for x in [1.,4.,12.]]
for l in L:
 tr=[r for r in train(2025) if r['lh']!=r['la'] and l in (r['lh'],r['la'])]
 allies=collections.Counter(r['la'] if r['lh']==l else r['lh']for r in tr)
 simulations=[idx(z,l)for z in sensitivity_models]
 st[l]={'asof2026':idx(b,l),'club_count_2025':average_ability(b,l)[1],'latest_exploratory':idx(latest,l),'ridge_sensitivity_minmax':[min(simulations),max(simulations)],'cross_matches_development':len(tr),'opponent_leagues':dict(allies),'cross_matches_2026':sum(l in (r['lh'],r['la']) for r in crosses(2026))}
out={'method':'Weighted regularized Bradley-Terry fractional win score (win=1, draw=.5, loss=0); team and division difference + home advantage; league index=2×expected neutral win-equivalent share of equally weighted mean fitted club ability (2025 membership) against Brazil A mean, equal=1, not a multiplier for assists. Older seasons downweighted with 3y half-life. 2020–23 train, 2024 tune, 2025 & 2026 rolling holdout; 2026 factors use through 2025. Domestic ordering anchored in historical promotion/relegation regression; prior strength selected in 2024 among hierarchy-consistent candidates, no arbitrary fixed gaps. Cup matches classify by exact ESPN domestic season; CBF D exact unique name across linked cups. No extra time/shootout, unclassified opponents left out; selection bias remains, especially Mexican bridge and Série D.','rows':len(rows),'rows_by_year':dict(collections.Counter(r['year']for r in rows)),'rows_by_competition':dict(collections.Counter(r['tournament']for r in rows)),'unclassified_skips':dict(skips),'cbf_cup_crosswalk':cross,'tune':grid,'selected':{'leagueL2':lp,'clubL2':cp,'promotionPrior':pw},'joint_candidates':joint_candidates,'validation':report,'strength':st}
args.out.mkdir(parents=True,exist_ok=True)
(args.out/'league-strength-joint-v100.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
(args.out/'league-strength-joint-matches-v100.json').write_text(json.dumps([{k:r[k]for k in ['id','date','season','year','tournament','home','away','hs','as_','neutral','lh','la']}for r in rows],ensure_ascii=False,separators=(',',':'))+'\n')
print('matches',len(rows),'cross',len(crosses(2025)),len(crosses(2026)),'tune',lp,cp,'validation',report,flush=True)
for l,x in st.items():print(l,x,flush=True)
