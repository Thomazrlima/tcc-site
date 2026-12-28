from common import *
from collections import Counter
from pathlib import Path
out=Path('../halftime-keeper-v171')
p=b.new_page();p.set_default_timeout(60000)
body=pathlib.Path('new/app-v171.mjs').read_text();body=body.replace('const liveRankingLeagues=new Set(currentPlayers.map(r=>r.league));',"""const aa=rankFotmobV105(fotmobRanking,currentPlayers,{mode:'general'});window.scoreAudit=[...aa.ranked,...aa.unscored].map(r=>{const c=fotmobCandidate(fotmobRanking,r);return {id:r.id,league:r.league,club:r.club,clubs:r.clubIds,sourceIds:r.sourceIds,name:r.name,role:r.role,minutes:r.minutes,games:r.games,goals:r.goals,dob:r.dateOfBirth,score:r.fotmobScore?.score??null,reason:r.fotmobUnavailable,candidate:c?{player:c.player,team:c.team,phase:c.phase,minutes:c.minutes,roles:Object.keys(c.roles||{})}:null,espn:r.espnAlternate?{id:r.espnAlternate.espnId,minutes:r.espnAlternate.minutes,games:r.espnAlternate.games,goals:r.espnAlternate.goals}:null}});const liveRankingLeagues=new Set(currentPlayers.map(r=>r.league));""")
pos=body.index('const espn2026=');end=body.index('\n',pos);body=body[:end]+'\n'+"window.keeperAudit=currentPlayers.filter(r=>r.role==='Goalkeeper').map(r=>({id:r.id,league:r.league,role:r.role,name:r.name,clubIds:r.clubIds,candidate:fotmobCandidate(fotmobRanking,r),display:statDisplay(r),summary:keeperCardSummary(r,statDisplay(r),espn2026,fotmobCandidate(fotmobRanking,r)),reference:[currentMicro(r,'savesTotal',espn2026),currentMicro(r,'savePct',espn2026)]}));"+body[end:]
p.route('**/app-v168.mjs',lambda route:route.fulfill(content_type='text/javascript',body=body))
p.goto(f'http://127.0.0.1:{server.server_port}/new/build.html',wait_until='commit');p.wait_for_function('Array.isArray(window.scoreAudit)&&Array.isArray(window.keeperAudit)')
scores=p.evaluate('window.scoreAudit');reference=json.load(open('../halftime-club-identity-v168/score-runtime.json'))
assert scores==reference, (len(scores),len(reference))
gks=p.evaluate('window.keeperAudit');assert all(g['summary'] is not None for g in gks)
prev={g['league']+'|'+g['id']:g for g in json.load(open('../halftime-keeper-v170/keepers.json'))}
fm=json.load(open('../halftime-keeper-v171/fm-verified-53.json'))
for g in gks:
 d=g['summary'];k=g['league']+'|'+g['id'];old=prev[k]['summary']
 if d['source']=='FotMob':
  p=fm[k];assert d['savesTotal'] is None and d['savesP90']==p['savesP90'] and d['savePct']==p['savePct']
  assert d['games']==p['games'] and d['minutes']==p['minutes'];assert old['saves'] is None
 elif d['source']=='ESPN':
  assert d['savesTotal']==old['saves'] and d['savePct']==old['savePct'] and d['minutes']==old['minutes']
  assert d['savesP90']==old['saves']*90/old['minutes']
 else:assert d['savesTotal'] is None and d['savesP90'] is None and d['savePct'] is None
summary={'rawRecords':len(scores),'score':sum(r['score'] is not None for r in scores),'goalkeepers':len(gks),'gkWithSavesP90':sum(g['summary']['savesP90'] is not None for g in gks),'gkWithPct':sum(g['summary']['savePct'] is not None for g in gks),'both':sum(g['summary']['savesP90'] is not None and g['summary']['savePct'] is not None for g in gks),'sources':dict(Counter(g['summary']['source'] for g in gks)),'byLeague':dict(Counter(g['league'] for g in gks if g['summary']['savesP90'] is not None))}
assert summary['gkWithSavesP90']==148 and summary['gkWithPct']==124 and summary['both']==124
print(summary,flush=True)
(out/'audit-summary.json').write_text(json.dumps(summary,indent=2));(out/'keeper-candidates.json').write_text(json.dumps(gks,ensure_ascii=False,indent=1))
b.close()
