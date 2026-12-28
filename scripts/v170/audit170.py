from common import *
from collections import Counter
from pathlib import Path
out=Path('../halftime-keeper-v170')
p=b.new_page();p.set_default_timeout(60000)
body=pathlib.Path('new/app-v170.mjs').read_text();body=body.replace('const liveRankingLeagues=new Set(currentPlayers.map(r=>r.league));',"""const aa=rankFotmobV105(fotmobRanking,currentPlayers,{mode:'general'});window.scoreAudit=[...aa.ranked,...aa.unscored].map(r=>{const c=fotmobCandidate(fotmobRanking,r);return {id:r.id,league:r.league,club:r.club,clubs:r.clubIds,sourceIds:r.sourceIds,name:r.name,role:r.role,minutes:r.minutes,games:r.games,goals:r.goals,dob:r.dateOfBirth,score:r.fotmobScore?.score??null,reason:r.fotmobUnavailable,candidate:c?{player:c.player,team:c.team,phase:c.phase,minutes:c.minutes,roles:Object.keys(c.roles||{})}:null,espn:r.espnAlternate?{id:r.espnAlternate.espnId,minutes:r.espnAlternate.minutes,games:r.espnAlternate.games,goals:r.espnAlternate.goals}:null}});const liveRankingLeagues=new Set(currentPlayers.map(r=>r.league));""")
pos=body.index('const espn2026=');end=body.index('\n',pos);body=body[:end]+'\n'+"window.keeperAudit=currentPlayers.filter(r=>r.role==='Goalkeeper').map(r=>({id:r.id,league:r.league,role:r.role,name:r.name,summary:keeperCardSummary(r,statDisplay(r),espn2026),reference:[currentMicro(r,'savesTotal',espn2026),currentMicro(r,'savePct',espn2026)]}));"+body[end:]
p.route('**/app-v168.mjs',lambda route:route.fulfill(content_type='text/javascript',body=body))
p.goto(f'http://127.0.0.1:{server.server_port}/new/build.html',wait_until='commit');p.wait_for_function('Array.isArray(window.scoreAudit)&&Array.isArray(window.keeperAudit)')
scores=p.evaluate('window.scoreAudit');reference=json.load(open('../halftime-club-identity-v168/score-runtime.json'))
assert scores==reference, (len(scores),len(reference))
gks=p.evaluate('window.keeperAudit');assert all(g['summary'] is not None for g in gks)
for g in gks:
 d=g['summary'];assert (d['saves'] is None or d['saves']==g['reference'][0]) and (d['savePct'] is None or d['savePct']==g['reference'][1]);assert d['scope'] is not None or d['saves'] is None and d['savePct'] is None
summary={'rawRecords':len(scores),'score':sum(r['score'] is not None for r in scores),'goalkeepers':len(gks),'gkWithSaves':sum(g['summary']['saves'] is not None for g in gks),'gkWithPct':sum(g['summary']['savePct'] is not None for g in gks),'byLeague':dict(Counter(g['league'] for g in gks if g['summary']['saves'] is not None))}
print(summary,flush=True)
(out/'audit-summary.json').write_text(json.dumps(summary,indent=2));(out/'keepers.json').write_text(json.dumps(gks,ensure_ascii=False,indent=1))
b.close()
