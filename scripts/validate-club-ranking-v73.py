"""Ranking validation: same complete cases, chronological selection, club×role groups."""
from pathlib import Path
import json, hashlib
ROOT=Path(__file__).resolve().parents[1]
ns={'__file__':str(ROOT/'scripts/validate-score-2026-holdout.py')}
exec((ROOT/'scripts/validate-score-2026-holdout.py').read_text().split('hist=df[df.style_complete]')[0],ns)
np,pd=ns['np'],ns['pd'];hist=ns['df'];hold=ns['hold'];predict=ns['predictions']
from sklearn.metrics import ndcg_score
from scipy.stats import spearmanr
from itertools import combinations
# G+A is an attacking outcome, not a goalkeeper/defender or general quality outcome.
roles=['atacante','meio-campista']
print('macro values',hist.macro.value_counts().to_dict(),flush=True)
roles=[r for r in roles if r in set(hist.macro)]
assert roles, 'no matching role'
hist=hist[hist.style_complete & hist.macro.isin(roles)].copy()
hold=hold[hold.style_complete & hold.macro.isin(roles)].copy()
def ranking_stats(t,p):
 t=t.assign(pred=p)
 out=[]
 for (club,role),g in t.groupby(['destinationClub','macro']):
  if len(g)<3 or g.target.max()<=0:continue
  y=g.target.to_numpy();z=g.pred.to_numpy()
  pairs=[np.sign(y[i]-y[j])*np.sign(z[i]-z[j]) for i,j in combinations(range(len(g)),2) if y[i]!=y[j]]
  out.append({'club':club,'role':role,'rows':len(g),'ndcg5':float(ndcg_score([y],[z],k=5)), 'pair_concordance':float(np.mean([(x+1)/2 for x in pairs])) if pairs else None})
 return out
results=[];group_results=[]
for year in (2023,2024,2025,2026):
 tr=hist[hist.target_year<year];te=hist[hist.target_year==year] if year<2026 else hold
 assert tr.target_year.max()<year
 pp=predict(tr,te)
 for name,p in pp.items():
  groups=ranking_stats(te,p)
  if not groups:continue
  result={'year':year,'model':name,'n':len(te),'training':len(tr),'groups':len(groups),'ranked_rows':sum(g['rows'] for g in groups),'ndcg5':float(np.mean([g['ndcg5'] for g in groups])),'pair_concordance':float(np.mean([g['pair_concordance'] for g in groups if g['pair_concordance'] is not None])),'mae':float(np.mean(np.abs(te.target.to_numpy()-p)))}
  results.append(result)
  group_results.extend({'year':year,'model':name,**g} for g in groups)
# Equal-year selection, frozen before the evaluation years. Bootstrap grouped by destination club.
eligible=[m for m in pp if sum(r['model']==m and r['year']<=2024 for r in results)==2]
val={m:float(np.mean([r['ndcg5'] for r in results if r['model']==m and r['year']<=2024])) for m in eligible}
best=max(val,key=val.get)
rng=np.random.default_rng(731)
cis=[]
for year in (2025,2026):
 for baseline in ('persistence','competition'):
  a=pd.DataFrame([r for r in group_results if r['year']==year and r['model']==best]);b=pd.DataFrame([r for r in group_results if r['year']==year and r['model']==baseline])
  d=a.merge(b,on=['club','role'],suffixes=('_new','_ref'))
  d['delta']=d.ndcg5_new-d.ndcg5_ref
  clusters=d.groupby('club').delta.agg(['sum','count']).to_numpy()
  samples=[clusters[rng.integers(0,len(clusters),len(clusters))] for _ in range(1000)]
  cis.append({'year':year,'baseline':baseline,'delta':float(d.delta.mean()),'ci95':[float(x) for x in np.quantile([s[:,0].sum()/s[:,1].sum() for s in samples],[.025,.975])],'clubs':len(clusters)})
out={'protocol':'Chronological rolling origin, fixed ridge alpha=10. Select mean NDCG@5 on 2023/24 only, 2025 reproduction and 2026 observational test. Attacking outcome goals+assists per 90, restricted to forwards/midfielders with >=450 min, single club and complete origin/destination prior-year style. Groups destination club × macro role with >=3 players and positive outcome. Not a test of counterfactual recruitment or isolated causal style effect. Bootstrap destination-club clusters, 1000 samples.','roles':roles,'validation_ndcg5':val,'selected':best,'results':results,'comparisons':cis,'sourceHashes':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['dist/biographies.json','dist/team-style.json','dist/current-players-2026.json']},'groupResults':group_results}
(ROOT/'docs/club-ranking-validation-v73.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('SELECT',best,val,flush=True)
for r in results:print(r,flush=True)
print('CI',cis,flush=True)
