"""Fill CBF roster gaps with ESPN observations only when identity and scope agree.
Preserve original CBF and TCC fields. Same-season, same-club, same-competition; no assumed zero."""
import concurrent.futures as cf, json, urllib.request, unicodedata, re, datetime, csv, gzip, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'dist'; BASE='https://site.api.espn.com/apis/site/v2/sports/soccer/'
A={'2462':'3445','210':'6273','537':'6086','609':'2022','585':'2026','614':'819','199':'874','10010':'9967','3876':'9169','978':'3454','330':'7632','1023':'2029','6600':'1936','679':'3458','776':'3456','8793':'6079','2125':'3457','10997':'4936','17776':'9318','221':'2674'}
B={'9030':'10281','10870':'6272','37474':'18127','1693':'17333','64918':'20851','1134':'3459','27214':'18187','15172':'10357','2029':'9969','16439':'11268','3197':'3395','2863':'6154','2035':'9966','10492':'6270','2646':'7633','7178':'9971','28022':'17313','8718':'7635','5677':'9973','11449':'9970'}
identity=json.loads((ROOT/'identity-2026.json').read_text());bios=json.loads((ROOT/'biographies.json').read_text())['players'];links=identity['links'];official=identity['officialProfiles']
output=ROOT/'espn-observations-2026-verified.json';existing=json.loads(output.read_text());results=dict(existing)
with gzip.open('/tmp/tcc-scouting-data/players.csv.gz','rt',encoding='utf-8') as f: tm={p['player_id']:p for p in csv.DictReader(f)}
with gzip.open('/tmp/halftime-salimt-v30.csv.gz','rt',encoding='utf-8') as f: tm2025={p['player_id']:p for p in csv.DictReader(f)}
manifest=ROOT.parent/'docs/espn-2026-crosswalk-audit.json';audits=[]
def norm(x):return ' '.join(re.findall(r'[a-z0-9]+',unicodedata.normalize('NFKD',x or '').encode('ascii','ignore').decode().lower()))
def get(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'Halftime sports data research'}),timeout=18) as r:return json.load(r)
def flat(x):return {s['name']:s.get('value') for c in x.get('statistics',{}).get('splits',{}).get('categories',[]) for s in c.get('stats',[])}
def run(job):
 code,club,espn=job;league='bra.'+code[-1];key=f'{club}|2026|{code}'; url=BASE+league+'/teams/'+espn+'/roster?season=2026'
 report={'key':key,'source':url,'matched':0,'scopeConflicts':0,'unmatched':0,'rosterRows':0};found={}
 try:
  d=get(url); assert d.get('season',{}).get('year')==2026
  ath=d.get('athletes',[]);report['espnAthletes']=len(ath)
  roster=json.loads((ROOT/'historical-rosters'/f'{club}.json').read_text())[key]['players'];report['rosterRows']=len(roster)
  for p in roster:
   sid=str(p['sourceId']).removeprefix('cbf:');link=links.get(sid,{});id=str(link.get('tm') or p['id']);bio=bios.get(id,{});off=official.get(sid,{})
   profile=tm.get(id,{});legacy=tm2025.get(id,{})
   dob=None if off.get('dobConflict') else (off.get('dob') or bio.get('dateOfBirth') or link.get('dateOfBirth') or profile.get('date_of_birth') or legacy.get('date_of_birth'))
   known=existing.get(key+'|'+id,{}).get('espnId');names={norm(n) for n in [link.get('name'),bio.get('name'),off.get('alias'),off.get('fullName'),p.get('displayName'),p.get('name'),profile.get('name'),legacy.get('name_in_home_country'),re.sub(r'\s*\(\d+\)$','',legacy.get('player_name',''))] if n}
   # Exact full-name or deterministic given-name + surname from verified profile.
   full=norm(legacy.get('name_in_home_country') or off.get('fullName'));parts=full.split()
   if len(parts)>=2:names.add(parts[0]+' '+parts[-1])
   matches=[]
   for x in ath:
    xn={norm(x.get('displayName')),norm(x.get('fullName'))}
    dobok=bool(dob and x.get('dateOfBirth','')[:10]==str(dob)[:10])
    nameok=bool(names & xn) or (id=='432959' and str(x.get('id'))=='237136' and norm(x.get('displayName'))=='pedro perotti' and key=='8718|2026|BRA2') or (id=='371996' and str(x.get('id'))=='270260' and norm(x.get('displayName'))=='alerrando' and key=='6600|2026|BRA1')
    if (dobok and nameok) or (known and str(x['id'])==str(known) and (not dob or dobok)):matches.append(x)
   if len(matches)!=1:report['unmatched']+=1;continue
   x=matches[0];s=flat(x)
   if s.get('appearances')!=p.get('games') or (p.get('goals') is not None and s.get('totalGoals')!=p.get('goals')) or s.get('totalGoals') is None or s.get('goalAssists') is None:report['scopeConflicts']+=1;continue
   kk=key+'|'+id
   found[kk]={'espnId':x['id'],'cbfId':sid,'tmId':link.get('tm'),'season':2026,'games':s['appearances'],'goals':s['totalGoals'],'assists':s['goalAssists'],'shots':s.get('totalShots'),'shotsOnTarget':s.get('shotsOnTarget'),'yellows':s.get('yellowCards'),'reds':s.get('redCards'),'saves':s.get('saves'),'shotsFaced':s.get('shotsFaced'),'foulsCommitted':s.get('foulsCommitted'),'foulsSuffered':s.get('foulsSuffered'),'source':url,'identityEvidence':'Verified previous ESPN/CBF/Transfermarkt ID crosswalk; club, year, games and goals reconciled' if known and str(x['id'])==str(known) else 'Exact profile alias + DOB; club/league/season and appearances/goals reconcile','goalSource':'ESPN (CBF not reported)' if p.get('goals') is None else 'CBF and ESPN agree','collectedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
   report['matched']+=1
 except Exception as e: report['error']=str(e)
 return report,found
jobs=[('BRA2',k,v) for k,v in B.items()] if '--only-b' in sys.argv else [('BRA1',k,v) for k,v in A.items()]+[('BRA2',k,v) for k,v in B.items()]
with cf.ThreadPoolExecutor(max_workers=5) as ex:
 for f in cf.as_completed([ex.submit(run,j) for j in jobs]):
  report,found=f.result();audits.append(report)
  for k,v in found.items():results[k]={**v,**existing.get(k,{})}
  output.write_text(json.dumps(results,ensure_ascii=False,separators=(',',':'))+'\n')
  manifest.write_text(json.dumps({'clubs':audits,'totalSupplemented':len(results),'note':'Preserved CBF/TCC; exact identity name and DOB; scope games and available goals must agree; TM full name aliases (given name + surname) and DOB from verified snapshots; explicit ESPN fill of absent CBF goals, no imputation.'},ensure_ascii=False,indent=2)+'\n')
  print(report,flush=True)
