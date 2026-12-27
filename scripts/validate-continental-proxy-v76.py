"""Test an external preseason continental proxy on observed player output, not causal strength.
Restrict to top-tier domains with original historical data; never extrapolate to new leagues from this test.
"""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
src=(ROOT/'scripts/validate-scout-temporal.py').read_text().split('out=[];sensitivity=[]')[0]
ns={'__file__':str(ROOT/'scripts/validate-scout-temporal.py')};exec(src,ns)
np,pd=ns['np'],ns['pd'];df=ns['df'];bio=ns['bio'];fit=ns['fit_predict'];num=ns['num'];calc=ns['calc']
proxy=json.loads((ROOT/'docs/conmebol-elite-proxy-v76.json').read_text())['editions'];p={e['edition']:{l:v['relativeToBrazil']['5'] for l,v in e['leagueProxy'].items() if v['available']}for e in proxy}
top=['BRA1','ARG','CLPD','PER1'];roles=['atacante','meio-campista']
# Holdout/reproduction scope: actual current 2026 observations joined by persistent identity.
cur=json.loads((ROOT/'dist/current-players-2026.json').read_text())['players']+json.loads((ROOT/'dist/current-latam-tactical-2026.json').read_text())['players']
counts={};by={}
for r in cur:by.setdefault(str(r['id']),[]).append(r)
target=[]
for pid,rs in by.items():
 if len(rs)!=1 or pid not in bio:continue
 n=rs[0];hs=[h for h in bio[pid]['history'] if h['season']==2025]
 if len(hs)!=1 or len(n['clubIds'])!=1 or len(hs[0]['clubs'])!=1:continue
 h=hs[0]
 if h['league'] not in top or n['league'] not in top or h['macro'] not in roles:continue
 if not all(isinstance(h.get(k),(int,float)) for k in ['minutes','goals','assists','age','starts','games']) or h['minutes']<450 or h['games']<=0:continue
 if not all(isinstance(n.get(k),(int,float)) for k in ['minutes','goals','assists']) or n['minutes']<450:continue
 o,d=str(h['clubs'][0]),str(n['clubIds'][0])
 target.append({'athlete':pid,'year':2025,'target_year':2026,'macro':h['macro'],'originLeague':h['league'],'destinationLeague':n['league'],'originClub':o,'destinationClub':d,'move':o!=d,'leagueMove':h['league']!=n['league'],'age':h['age'],'age2':h['age']**2,'log_minutes':np.log1p(h['minutes']),'goals90':90*h['goals']/h['minutes'],'assists90':90*h['assists']/h['minutes'],'startsShare':h['starts']/h['games'],'prior_rate':90*(h['goals']+h['assists'])/h['minutes'],'target':90*(n['goals']+n['assists'])/n['minutes'],'target_minutes':n['minutes']})
hold=pd.DataFrame(target)
hist=df[(df.target_year>=2023)&df.macro.isin(roles)&df.originLeague.isin(top)&df.destinationLeague.isin(top)].copy()
def enrich(d):
 d=d.copy()
 d['proxyOrigin']=[np.log(p[y][l])for y,l in zip(d.target_year,d.originLeague)]
 d['proxyDestination']=[np.log(p[y][l])for y,l in zip(d.target_year,d.destinationLeague)]
 d['proxyDelta']=d.proxyDestination-d.proxyOrigin
 return d
hist=enrich(hist);hold=enrich(hold)
models={'role_age':(num,['macro']),'competition':(num,['macro','originLeague','destinationLeague']),'continental_proxy':(num+['proxyOrigin','proxyDestination','proxyDelta'],['macro']),'competition_plus_proxy':(num+['proxyOrigin','proxyDestination','proxyDelta'],['macro','originLeague','destinationLeague'])}
results=[]
for year in [2024,2025,2026]:
 tr=hist[hist.target_year<year];te=hist[hist.target_year==year] if year<2026 else hold
 preds={'previous':te.prior_rate.to_numpy(),**{k:fit(tr,te,*v)for k,v in models.items()}}
 for label,mask in [('all',np.ones(len(te),dtype=bool)),('club_moves',te.move.to_numpy()),('league_moves',te.leagueMove.to_numpy())]:
  if sum(mask)<10:continue
  for k,v in preds.items():results.append({'year':year,'scope':label,'model':k,'train':len(tr),**calc(v[mask],te[mask])})
o={'method':'Common complete cases top tier BRA1/ARG/CLPD/PER1, attacker/midfielder, 2023 onward because this is first compatible preseason continental edition. Fixed Ridge alpha10, no tuning on 2025 or 2026. Train earlier target years only. Continental proxy log mean top5 performance rel. Brazil known before target year. 2025 reproduction and 2026 observational; no causal inference, no new domain extrapolation.','cohorts':{'historical':len(hist),'holdout2026':len(hold),'2026leagueMoves':int(hold.leagueMove.sum())},'results':results}
(ROOT/'docs/continental-proxy-validation-v76.json').write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
print(o['cohorts'])
for t in results:
 if t['scope']=='all' or t['year']==2026 and t['scope']=='league_moves':print(t['year'],t['scope'],t['model'],t['n'],round(t['mae'],4),round(t['spearman'] or 0,3),round(t['ndcg10_mean_groups'] or 0,3))
