"""Cards by stable CBF athlete ID from match sheet, same games as roster cohort.
Yellow/red as distinct official categories; bench cards excluded. Ambiguous
card events mark match/team incomplete, not zero. Verify appearance counts.
"""
import json,zipfile,re,collections,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];z=zipfile.ZipFile(ROOT.parent/'Halftime-Fontes-2026-CBF-e-LATAM.zip')
def norm(n):return ''.join(re.findall(r'[a-z0-9]+',unicodedata.normalize('NFKD',n).encode('ascii','ignore').decode().lower()))
summary={};out={}
for label,lg in [('A','BRA1'),('B','BRA2')]:
 games=json.load(z.open(f'Serie_{label}_2026_games.json'));squads=json.load(z.open(f'Serie_{label}_2026_squads.json'));seen=collections.Counter();cards=collections.defaultdict(lambda:collections.Counter());unknown=collections.Counter();issues=[];total=0
 for gid,g in games.items():
  ss=squads.get(gid,{})
  home,away=g.get('Home'),g.get('Away')
  if not home or not away or not g.get('Players') or not g.get('Result') or not ss.get('Summary'):continue
  used={team:set()for team in [home,away]}
  for k,v in ss.items():
   if k.isdigit() and isinstance(v,dict):
    for side,team in [('Home',home),('Away',away)]:used[team].update(map(str,v.get(side,{}).get('Squad',[])))
  if any(len(used[t])<11 for t in [home,away]):continue
  roster=collections.defaultdict(list)
  for desc,team in g['Players']:
   mm=re.match(r'^(\d+).*P(\d+)$',desc)
   if mm:roster[(norm(team),int(mm[1]))].append(mm[2])
  for ids in used.values():
   for id in ids:seen[id]+=1
  for field,typ in [('Yellow cards','yellows'),('Red cards','reds')]:
   if not isinstance(g.get(field),list):
    for ids in used.values():
     for id in ids:unknown[id]+=1
    continue
   for ev in g[field]:
    total+=1;m=re.search(r'(?:1T|2T|INT)\s*(\d+)',ev);teams=[t for t in [home,away]if norm(ev).endswith(norm(t))]
    if len(teams)!=1 or not m:
     for ids in used.values():
      for id in ids:unknown[id]+=1
     issues.append({'match':gid,'kind':typ,'reason':'unmatched club/number'});continue
    team=teams[0];ids=roster.get((norm(team),int(m[1])),[])
    if len(ids)!=1:
     for id in used[team]:unknown[id]+=1
     issues.append({'match':gid,'kind':typ,'reason':'ambiguous shirt'});continue
    if ids[0] in used[team]:cards[ids[0]][typ]+=1
 for id,n in seen.items():
  if not unknown[id]:out[lg+'|cbf:'+id]={'games':n,'yellows':cards[id]['yellows'],'reds':cards[id]['reds'],'source':'CBF match sheets, official Yellow cards / Red cards; only players participating, exact team+shirt to CBF ID'}
 summary[lg]={'rawMatches':len(games),'cardEvents':total,'unresolvedEvents':len(issues),'verifiedPlayers':sum(k.startswith(lg+'|')for k in out),'unresolved':issues}
(ROOT/'docs/cbf-cards-2026.json').write_text(json.dumps({'rows':out,'audit':summary},ensure_ascii=False,separators=(',',':'))+'\n')
print([(k,v['rawMatches'],v['cardEvents'],v['unresolvedEvents'],v['verifiedPlayers'])for k,v in summary.items()])
print('Villasanti',out.get('BRA1|cbf:727270'))
