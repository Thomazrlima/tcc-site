"""Cache public ESPN year scoreboards with source URL; no auth/login or scraping hidden endpoints."""
import argparse,urllib.request,concurrent.futures,json,hashlib
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
args.out.mkdir(parents=True,exist_ok=True)
slugs={'BRA1':'bra.1','BRA2':'bra.2','BRA3':'bra.3','BRA4':'bra.4','ARG':'arg.1','MEX1':'mex.1','COL1':'col.1','CLPD':'chi.1','PER1':'per.1','ECU1':'ecu.1','BOL1':'bol.1','URU1':'uru.1','LIB':'conmebol.libertadores','SUD':'conmebol.sudamericana','CUP':'bra.copa_do_brazil','CWC':'fifa.cwc','IC':'fifa.intercontinental_cup'}
def run(it):
 l,y=it;url=f'https://site.api.espn.com/apis/site/v2/sports/soccer/{slugs[l]}/scoreboard?dates={y}&limit=1000';p=args.out/f'{l}-{y}.json'
 try:
  if not p.exists():
   with urllib.request.urlopen(url,timeout=25) as r:b=r.read()
   x=json.loads(b);p.write_bytes(b)
  else:b=p.read_bytes();x=json.loads(b)
  return {'league':l,'year':y,'url':url,'sha256':hashlib.sha256(b).hexdigest(),'events':len(x.get('events',[])),'name':x.get('leagues',[{}])[0].get('name')}
 except Exception as e:return {'league':l,'year':y,'url':url,'error':str(e)}
# 6 concurrent public responses; each requested once. No evasion or retries.
tasks=[(l,y)for y in range(2020,2027)for l in slugs if l!='IC' or y>=2024]
out=[]
with concurrent.futures.ThreadPoolExecutor(6) as e:
 for r in e.map(run,tasks):out.append(r);print(r['league'],r['year'],r.get('events',r.get('error')),flush=True)
(args.out/'source-index.json').write_text(json.dumps(out,indent=2))
