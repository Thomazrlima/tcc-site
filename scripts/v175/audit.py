from common import *
from collections import Counter
from pathlib import Path
p=b.new_page();p.set_default_timeout(60000)
body=pathlib.Path('new/app-v175.mjs').read_text()
pos=body.index('const espn2026=');end=body.index('\n',pos)
code="""const ranked172=rankFotmobV105(fotmobRanking,currentPlayers,{mode:'general'});window.rows172=[...ranked172.ranked,...ranked172.unscored].map(r=>{const c=fotmobCandidate(fotmobRanking,r),ref=marketRecord(r,2026,currentMarket.players,asOfHistory),proj=researchForecast(r,2026,ref);return {id:r.id,league:r.league,club:r.club,clubs:r.clubIds,sourceIds:r.sourceIds,name:r.name,role:r.role,minutes:r.minutes,games:r.games,goals:r.goals,dob:r.dateOfBirth,score:r.fotmobScore?.score??null,reason:r.fotmobUnavailable,candidate:c?{player:c.player,team:c.team,phase:c.phase,minutes:c.minutes,roles:Object.keys(c.roles||{})}:null,espn:r.espnAlternate?{id:r.espnAlternate.espnId,minutes:r.espnAlternate.minutes,games:r.espnAlternate.games,goals:r.espnAlternate.goals}:null,price:ref?{value:ref.value,date:ref.date}:null,projection:proj?{date:proj.priorMarketDate,value:proj.priorMarketEUR,median:proj.forecastMedianEUR}:null,roleEvidence:r.roleEvidence,roleSource:r.roleSource,position172:r.position172,macro:r.macro};});window.gk172=currentPlayers.filter(r=>r.role==='Goalkeeper').map(r=>({id:r.id,league:r.league,name:r.name,summary:keeperCardSummary(r,statDisplay(r),espn2026,fotmobCandidate(fotmobRanking,r))}));"""
body=body[:end]+'\n'+code+body[end:]
p.route('**/app-v168.mjs',lambda route:route.fulfill(content_type='text/javascript',body=body));p.goto(f'http://127.0.0.1:{server.server_port}/new/build.html',wait_until='commit');p.wait_for_function('Array.isArray(window.rows172)&&Array.isArray(window.gk172)')
rows=p.evaluate('window.rows172');gks=p.evaluate('window.gk172')
ref=json.load(open('../ht174percentis/rows.json'));price=json.load(open('../halftime-price-eligibility-v171/runtime.json'));prices={(x['league'],str(x['id'])):x for x in price};expected={(x['league'],str(x['id'])):x for x in json.load(open('../halftime-role-label-v174/verified-seven.json'))}
assert len(rows)==len(ref)==3552
changed=[];diffs=[]
for x,y in zip(rows,ref):
 key=(x['league'],str(x['id']))
 assert (x['league'],str(x['id']))==(y['league'],str(y['id'])),(key,y['id'])
 if x.get('role')!=y.get('role'):
  assert key in expected and x['role']==expected[key]['role'] and y['role'] is None
  changed.append(x)
 for k,v in y.items():
  if k not in ('role','roleEvidence','roleSource','position172') and x.get(k)!=v:diffs.append((key,k,x.get(k),v))
 for k in ['price','projection']:
  if x[k]!=prices[key][k]:diffs.append((key,k,x[k],prices[key][k]))
print('changed',len(changed),'diffs',len(diffs),diffs[:10],flush=True)
print('role evidence',Counter(x['roleEvidence'] for x in changed),flush=True)
print('GK',len(gks),sum(x['summary']['savesP90'] is not None for x in gks),sum(x['summary']['savePct'] is not None for x in gks),flush=True)
Path('rows.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1));Path('gks.json').write_text(json.dumps(gks,ensure_ascii=False,indent=1));Path('changes.json').write_text(json.dumps(changed,ensure_ascii=False,indent=1))
assert len(changed)==7 and len(diffs)==0
assert Counter(x['roleEvidence'] for x in changed)=={'observed':1,'registered':6}
b.close()
