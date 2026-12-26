#!/usr/bin/env python3
"""Attach dated Salimt valuation observations, no forecasts."""
import csv,io,urllib.request,collections,hashlib,json
from pathlib import Path
from datetime import date,datetime,timezone
PIN='62ca05786a63f65ebf1220eaa8de6a4ef29abf69'
url=f'https://raw.githubusercontent.com/salimt/football-datasets/{PIN}/datalake/transfermarkt/player_market_value/player_market_value.csv'
src=Path('/tmp/scout-goalkeepers-salimt.json')
j=json.loads(src.read_text()); ids={p['id'] for p in j['players']}
class HashRaw(io.RawIOBase):
 def __init__(self,f):self.f=f;self.h=hashlib.sha256()
 def readable(self):return True
 def readinto(self,b):
  v=self.f.read(len(b));b[:len(v)]=v;self.h.update(v);return len(v)
def get():
 req=urllib.request.Request(url,headers={'User-Agent':'ScoutSulAcademicResearch/1.0'})
 with urllib.request.urlopen(req,timeout=90) as r:
  raw=HashRaw(r)
  with io.TextIOWrapper(io.BufferedReader(raw),encoding='utf-8-sig',newline='') as f:
   rd=csv.DictReader(f);print('fields',rd.fieldnames,flush=True)
   for row in rd: yield row
  hashes['market']=raw.h.hexdigest()
hashes={}; market=collections.defaultdict(dict); conflicts=0
for r in get():
 i=r.get('player_id')
 if i not in ids:continue
 d=r.get('date') or r.get('date_unix') or r.get('date_formatted')
 val=r.get('value') or r.get('market_value_in_eur')
 if not d or val is None:continue
 try:
  if d.isdigit():d=datetime.fromtimestamp(int(d)/(1000 if len(d)>10 else 1),timezone.utc).date().isoformat()
  else:d=date.fromisoformat(d[:10]).isoformat()
  v=int(float(val))
  if d>'2025-10-18' or d<'2020-01-01' or v<=0:continue
 except (ValueError,OverflowError):continue
 vs=market[i].setdefault(d,set());vs.add(v)
for p in j['players']:
 ms=market.get(p['id'],{})
 if not ms:continue
 d=max(ms);vs=ms[d]
 if len(vs)!=1:
  conflicts+=1;continue
 v=next(iter(vs))
 p['value']=v;p['valuationDate']=d;p['days']=(date(2025,10,18)-date.fromisoformat(d)).days;p['valuationSource']='salimt';p['latestObserved']={'value':v,'date':d,'source':'salimt'}
j['manifest']['marketSource']={'url':url.replace('raw.githubusercontent.com/','github.com/').replace('/datalake/','/datalake/'),'sha256':hashes['market'],'snapshot':'Publicado em 18/10/2025; data real por observação','valueAsOfRecords':sum(p['value'] is not None for p in j['players']),'conflictingLatestRows':conflicts}
j['manifest']['marketSource']['url']=f'https://github.com/salimt/football-datasets/blob/{PIN}/datalake/transfermarkt/player_market_value/player_market_value.csv'
Path('/tmp/scout-goalkeepers-salimt-values.json').write_text(json.dumps(j,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print(j['manifest']['marketSource'],flush=True)
