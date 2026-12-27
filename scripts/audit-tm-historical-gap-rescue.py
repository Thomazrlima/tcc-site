"""Quantify Transfermarkt-derived historical observations for missing ESPN team-seasons.
Explicit reviewed team ID mappings; source snapshot pinned. Preserve phase-level records,
date actual valuations, do not claim full squad or impute missing minutes.
"""
import csv,json,collections,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];P=Path('/tmp/halftime-tm-historical')
hashes={'player_performances.csv':'21eda6556654478fe986de8972d3b94aea6551ebcd74d5eb153b65edb53d132b','player_market_value.csv':'e9e1868c883f0f40559127a407f5755c6a7f2e1ded1b4cec842d9185c4edb984','player_profiles.csv':'7ef9afbacf97577d099f21a0ef0ea0d46381bd4806a119f095b9562762a20096'}
for k,h in hashes.items():assert hashlib.sha256((P/k).read_bytes()).hexdigest()==h
maps={'ECU1':{'1011':'19304','11124':'25569','17086':'19309','17176':'25576','18439':'17426','20694':'19310','20695':'36020','2668':'4561','2686':'3523','4812':'8781','4816':'9855','4819':'9854','6017':'6362','882':'1143','9283':'17584','9292':'19104'},
'BOL1':{'10311':'23171','18984':'64676','19425':'42208','20654':'78591','20655':'35165','20889':'30854','20890':'75558','21379':'92977','21778':'19311','22137':'92979','22174':'132121','22523':'100047','2681':'6878','2682':'6985','2687':'5570','6046':'12621','6047':'8056','6051':'966','6052':'17314','6054':'4862','9497':'17422'},
'URU1':{'10000':'18075','10004':'20762','10005':'1806','1007':'2619','19002':'37535','21403':'42149','2683':'861','2684':'866','2689':'3829','4726':'18077','4817':'1306','5490':'14806','5492':'10663','5495':'6044','5497':'10632','5498':'2419','5501':'2403','6866':'17595','9902':'20189','9903':'14758','9908':'3858','9999':'18074'}}
codes={'BO1A':'BOL1','BO1C':'BOL1','B1AP':'BOL1','EL1A':'ECU1','EL1S':'ECU1','EC1N':'ECU1','URU1':'URU1','URUC':'URU1','URUI':'URU1'}
missing=[r for r in map(json.loads,Path('/tmp/halftime-espn-historical-rosters.jsonl').read_text().splitlines())if not r.get('players')]
look={(m['league'],str(m['year']),maps[m['league']].get(m['teamId'])):m for m in missing}
observed=collections.defaultdict(list)
def num(s):
 try:return float(s) if s!='' else None
 except:return None
with open(P/'player_performances.csv')as f:
 for r in csv.DictReader(f):
  lg=codes.get(r['competition_id']);k=lg,r['season_name'],r['team_id']
  if k not in look:continue
  observed[k].append({'tmId':r['player_id'],'tmTeamId':r['team_id'],'teamName':r['team_name'],'competition':r['competition_id'],'competitionName':r['competition_name'],'year':int(r['season_name']),'games':num(r['nb_on_pitch']),'listed':num(r['nb_in_group']),'minutes':num(r['minutes_played']),'goals':num(r['goals']),'assists':num(r['assists']),'yellows':num(r['yellow_cards']),'reds':num(r['direct_red_cards'])})
pairs={(r['tmId'],str(r['year']))for a in observed.values()for r in a};prices={};conflicts=set()
with open(P/'player_market_value.csv')as f:
 for r in csv.DictReader(f):
  dt=r['date_unix'];k=r['player_id'],dt[:4]
  if k not in pairs:continue
  v=num(r['value'])
  if v is None or v<=0:continue
  if k in prices and prices[k]['date']==dt and prices[k]['value']!=v:conflicts.add(k)
  if k not in prices or prices[k]['date']<dt:prices[k]={'date':dt,'value':v,'source':'Transfermarkt via salimt pinned October 2025 datalake'}
profiles={}
ids={k[0]for k in pairs}
with open(P/'player_profiles.csv')as f:
 for r in csv.DictReader(f):
  if r['player_id']in ids:profiles[r['player_id']]={k:r.get(k)for k in ['player_name','name_in_home_country','date_of_birth','position','player_image_url']}
out=[]
for k,m in look.items():
 a=observed[k];group={}
 for r in a:
  t=r['tmId'];group.setdefault(t,[]).append(r)
 records=[]
 for t,v in group.items():
  price=prices.get((t,k[1])) if (t,k[1])not in conflicts else None
  records.append({'tmId':t,'profile':profiles.get(t,{}),'phases':v,'market':price})
 out.append({'league':k[0],'year':int(k[1]),'espnTeamId':m['teamId'],'team':m['team'],'tmTeamId':k[2],'espnSource':m['source'],'players':records,'marketCount':sum(bool(r['market'])for r in records),'minutesCount':sum(any(p['minutes']is not None for p in r['phases'])for r in records)})
summary=collections.defaultdict(lambda:collections.Counter())
for r in out:
 k=r['league'];summary[k].update({'missingEspnClubs':1,'partiallyRecoveredClubs':int(bool(r['players'])),'observedAthleteClubRows':len(r['players']),'datedValues':r['marketCount'],'partialMinutes':r['minutesCount']})
result={'source':'https://github.com/salimt/football-datasets/tree/62ca05786a63f65ebf1220eaa8de6a4ef29abf69/datalake/transfermarkt','sourceHashes':hashes,'summary':{k:dict(v)for k,v in summary.items()},'note':'Observed TM league phase rows, not full annual roster. Same-year observed market values only. 2025 snapshot stops before year-end. Raw source archives stay private. Explicit club ID mapping by country, team names reviewed; no synthetic players.','rows':out}
(ROOT/'docs/tm-historical-gap-rescue-v63.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
print(json.dumps(result['summary'],ensure_ascii=False))
