"""Correct only out-of-calendar-year valuation displays, preserving original dataset in Git.
Exact TM athlete ID; latest actual date in year. No name joins or model refits.
"""
import json,csv,gzip,collections,datetime,hashlib
from pathlib import Path
D=Path('dist');P=Path('docs');f=D/'biographies.json';data=json.loads(f.read_text());b=data['players']
files=[(Path('/tmp/tcc-scouting-data/player_valuations.csv.gz'),'date','market_value_in_eur','Transfermarkt via dcaribou (snapshot July 2026)'),(Path('/tmp/halftime-tm-historical/player_market_value.csv'),'date_unix','value','Transfermarkt via salimt (snapshot October 2025)')]
pairs={(str(k),h['season'])for k,p in b.items()for h in p['history']if h.get('valuationDate') and not str(h['valuationDate']).startswith(str(h['season'])+'-')}
v={};conf=set()
for src,datekey,valkey,label in files:
 with (gzip.open(src,'rt') if src.suffix=='.gz' else src.open()) as fp:
  for r in csv.DictReader(fp):
   id=str(r['player_id']);date=r[datekey][:10]
   try:y=datetime.date.fromisoformat(date).year;value=int(float(r[valkey]))
   except (ValueError,TypeError):continue
   if (id,y) not in pairs or value<=0:continue
   key=(id,date)
   if key in v and v[key]['value']!=value:conf.add(key)
   else:v[key]={'value':value,'date':date,'source':label}
for key in conf:v.pop(key,None)
last={}
for (id,date),record in v.items():
 key=(id,int(date[:4]));previous=last.get(key)
 if previous is None or date>previous['date']:last[key]=record
summary=collections.defaultdict(collections.Counter)
for id,p in b.items():
 for h in p['history']:
  y=h['season'];date=h.get('valuationDate')
  if not date or str(date).startswith(str(y)+'-'):continue
  count=summary[h['league'],y];count['incorrectCalendarDate']+=1
  r=last.get((str(id),y));ref=datetime.date(y,12,31);h.update(referenceDate=ref.isoformat())
  if r:
   h.update(value=r['value'],valuationDate=r['date'],valuationSource=r['source'],days=(ref-datetime.date.fromisoformat(r['date'])).days,valid=True,calendarMarketCorrected=True)
   count['recoveredExactDatedValue']+=1
  else:
   h.update(value=None,valuationDate=None,valuationSource=None,days=None,valid=False,calendarMarketCorrected=True)
   count['unavailableWithoutFutureLeakage']+=1
f.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
out={'method':'Only historical biography display fields with date outside year. Exact TM ID, latest calendar year assessment, conflicting same-day values rejected. Historical statistical records and frozen research sources unaffected. Reference is year-end; this is NOT model training or an estimate.','sources':[{'name':label,'sha256':hashlib.sha256(src.read_bytes()).hexdigest()}for src,_,_,label in files],'sameDayConflicts':len(conf),'byLeagueYear':[{'league':l,'year':y,**dict(n)}for(l,y),n in sorted(summary.items())]}
(P/'calendar-history-market-v82.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out['byLeagueYear'],ensure_ascii=False))
