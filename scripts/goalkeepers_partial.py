#!/usr/bin/env python3
"""Complementary goalkeeper season totals from Salimt's October 2025 published snapshot. Not a full season."""
import csv,io,urllib.request,collections,hashlib,json
from pathlib import Path
from datetime import date
PIN='62ca05786a63f65ebf1220eaa8de6a4ef29abf69'
ROOT=f'https://raw.githubusercontent.com/salimt/football-datasets/{PIN}/datalake/transfermarkt/'
MEDIA=f'https://media.githubusercontent.com/media/salimt/football-datasets/{PIN}/datalake/transfermarkt/'
hashes={}
class HashRaw(io.RawIOBase):
 def __init__(self,f):self.f=f;self.h=hashlib.sha256()
 def readable(self):return True
 def readinto(self,b):
  v=self.f.read(len(b));b[:len(v)]=v;self.h.update(v);return len(v)
def get(url,key):
 req=urllib.request.Request(url,headers={'User-Agent':'ScoutSulAcademicResearch/1.0'})
 with urllib.request.urlopen(req,timeout=90) as r:
  raw=HashRaw(r)
  with io.TextIOWrapper(io.BufferedReader(raw),encoding='utf-8-sig',newline='') as f:
   yield from csv.DictReader(f)
  hashes[key]=raw.h.hexdigest()
def num(x):
 try:
  v=float(x);return int(v) if v>=0 and v==int(v) else None
 except (ValueError,TypeError,OverflowError):return None
def clean(x): return x.strip() if x and x.strip().lower() not in ('n/a','unknown','none','-') else None
p={}
for r in get(ROOT+'player_profiles/player_profiles.csv','profiles'):
 if r.get('main_position','')=='Goalkeeper' or r.get('position','').startswith('Goalkeeper'):p[r['player_id']]=r
print('keeper profiles',len(p),flush=True)
mapping={'BRA1':'BRA1','BRA2':'BRA2','ARG1':'ARG','AR1N':'ARG','ARGC':'ARG','CDLP':'ARG','CLPD':'CLPD','TDeA':'PER1','TDeC':'PER1'}
a={}; seasons=collections.Counter(); duplicate_count=0
for r in get(MEDIA+'player_performances/player_performances.csv','performance'):
 league=mapping.get(r['competition_id'])
 if not league:continue
 season=r['season_name'];seasons[(league,season)]+=1
 if season not in ('2025','25'):continue
 i=r['player_id']
 if i not in p:continue
 games=num(r['nb_on_pitch']);mins=num(r['minutes_played']);subs=num(r['subed_in'])
 if not games or games<=0:continue
 # prevent aggregate duplicates (athlete, competition, club, season)
 key=(i,league,r['competition_id'],r['team_id'])
 if key in a: duplicate_count+=1;continue
 a[key]=dict(games=games,minutes=mins,starts=(games-subs if subs is not None and subs<=games else None),clubId=r['team_id'],club=r['team_name'],competitionId=r['competition_id'])
print('season labels',[(k,v) for k,v in seasons.items() if k[1] in ('2025','25','24/25','25/26')],'filtered',len(a),flush=True)
result=[]
groups=collections.defaultdict(list)
for (i,league,comp,club),r in a.items():groups[i,league].append(r)
for (i,league),rows in groups.items():
 pr=p[i]
 def sum_known(k):return sum(r[k] for r in rows) if all(r[k] is not None for r in rows) else None
 dob=clean(pr.get('date_of_birth'));age=None
 if dob:
  try:
   d=date.fromisoformat(dob);ref=date(2025,10,18);age=ref.year-d.year-((ref.month,ref.day)<(d.month,d.day))
  except ValueError:dob=None
 height=num(pr.get('height'))
 result.append({'id':i,'name':pr['player_name'].rsplit(' (',1)[0],'league':league,'club':' | '.join(dict.fromkeys(r['club'] for r in rows)),'clubIds':list(dict.fromkeys(r['clubId'] for r in rows)),'season':2025,'macro':'goleiro','role':'Goalkeeper','source':'snapshot2025','games':sum_known('games'),'minutes':sum_known('minutes'),'starts':sum_known('starts'),'gamesAreObservedStarts':False,'goalsConceded':None,'cleanSheets':None,'fullGames':0,'saves':None,'savePct':None,'estimate':None,'scores':None,'value':None,'valuationDate':None,'referenceDate':'2025-10-18','days':None,'valid':True,'age':age,'dateOfBirth':dob,'height':height if height and 120<=height<=240 else None,'foot':clean(pr.get('foot')),'nationality':clean(pr.get('citizenship')),'photo':clean(pr.get('player_image_url')),'url':'https://www.transfermarkt.com/spieler/profil/spieler/'+i,'snapshotPeriod':'Fonte publicada 18/10/2025; coleta anterior, data exata desconhecida. Edição 2025 incompleta.','scopeDetails':rows})
result.sort(key=lambda p:(p['league'],-(p['minutes'] or 0),p['id']))
source={'url':f'https://github.com/salimt/football-datasets/tree/{PIN}/datalake/transfermarkt','snapshot':'2025-10-18 publication, collection date unknown','sha256':hashes}
manifest={'source':source,'season':2025,'records':len(result),'uniquePlayers':len(set(r['id'] for r in result)),'coverage':{k:{'keeperRecords':sum(r['league']==k for r in result),'minutes':sum(r['league']==k and r['minutes'] is not None for r in result),'starts':sum(r['league']==k and r['starts'] is not None for r in result)} for k in ('ARG','BRA1','BRA2','CLPD','PER1')},'duplicatesDiscarded':duplicate_count,'notes':['Totais por jogador, clube e competição no cadastro publicado em outubro de 2025; não temporada completa, não misturar com escalações de dezembro.','Somente season_name literal 25/2025, IDs das cinco ligas originais, goleiros no cadastro.','Gols sofridos e jogos sem sofrer gol null por não ser possível validar a permanência integral; saves não existe.','Nenhum ranking ofensivo ou projeção financeira.']}
Path('/tmp/scout-goalkeepers-salimt.json').write_text(json.dumps({'manifest':manifest,'players':result},ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print(json.dumps(manifest,ensure_ascii=False,indent=2),flush=True)
