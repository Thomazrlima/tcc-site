"""Official continental-club performance proxy, distinct from league translation.
No extrapolation to Mexico or Brazilian lower divisions. Source dates prevent leakage.
"""
from pathlib import Path
import json,re,hashlib,collections,statistics,urllib.request,subprocess
R=Path(__file__).resolve().parents[1];P=Path('/tmp/halftime-conmebol');P.mkdir(exist_ok=True)
sources={2023:'https://fcf.com.co/wp-content/uploads/2022/12/Ranking-CONMEBOL-2023_para-publicacion.pdf',2024:'https://cdn.conmebol.com/wp-content/uploads/2023/12/Ranking-CONMEBOL-2024-Final-1.pdf',2025:'https://cdn.conmebol.com/wp-content/uploads/2024/12/Ranking-CONMEBOL-2025-Final.pdf',2026:'https://cdn.conmebol.com/wp-content/uploads/2025/12/Ranking-de-Clubes-CONMEBOL-2026-1.pdf',2027:'https://cdn.conmebol.com/wp-content/uploads/2026/12/Ranking-de-Clubes-Conmebol-2027-1.pdf'}
dates={2023:'2022-12-09',2024:'2023-12-18',2025:'2024-12-16',2026:'2025-12-15',2027:'2026-12-14'}
# actual publication dates read from each PDF header below rather than relying on date guesses.
country={'Brasil':'BRA1','Argentina':'ARG','Chile':'CLPD','Colombia':'COL1','Ecuador':'ECU1','Bolivia':'BOL1','Perú':'PER1','Peru':'PER1','Uruguay':'URU1','Paraguay':'PAR1','Venezuela':'VEN1','México':'MEX1','Mexico':'MEX1'}
pat=re.compile(r'^\s*(\d+|S/R)\s+(.+?)\s+('+'|'.join(country)+r')\s+([\d.,]+)\s+([\d.,]+)\s+([\d.,]+)\s*$')
def number(x,y):
 return float(x.replace(',','') if y==2023 else x.replace('.','').replace(',','.'))
out=[]
for year,url in sources.items():
 pdf=P/f'{year}.pdf';txt=P/f'{year}.txt'
 if not pdf.exists():
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Halftime academic research'}),timeout=25)as response:pdf.write_bytes(response.read())
 if not txt.exists():subprocess.run(['pdftotext','-layout',str(pdf),str(txt)],check=True)
 content=txt.read_text(); date=re.search(r'Emitido (?:em|el)\s*(\d{2})/(\d{2})/(\d{4})',content)
 assert date,(year,'missing date');issued=f'{date[3]}-{date[2]}-{date[1]}'
 rows=[];malformed=[]
 for line in content.splitlines():
  m=pat.match(line)
  if not m:
   if re.match(r'^\s*(\d+|S/R)\s+\S',line):malformed.append(line.strip()[:100])
   continue
  pos,name,co,his,pf,total=m.groups();h,p,t=[number(x,year) for x in [his,pf,total]]
  if abs(h+p-t)>.15:malformed.append('numeric sum mismatch: '+name);continue
  rows.append({'club':name.strip(),'league':country[co],'performance':p,'historic':h,'total':t})
 # Numerical check, full ranking parsable; repeated S/R ties permitted.
 assert len(rows)>=260,(year,len(rows),malformed[:5])
 groups=collections.defaultdict(list)
 for r in rows:groups[r['league']].append(r)
 top=lambda rs,k:statistics.mean(sorted((r['performance'] for r in rs),reverse=True)[:k]) if len(rs)>=k else None
 ref={k:top(groups['BRA1'],k) for k in (3,5,10)}
 vals={}
 for lg,rs in groups.items():
  if lg=='MEX1':vals[lg]={'available':False,'reason':'Not represented in recent CONMEBOL competition; historic participation cannot compare contemporary Mexican league.'};continue
  vals[lg]={'available':True,'rankedClubs':len(rs),'positivePerformance':sum(r['performance']>0 for r in rs),'top10OverallCount':sum(r in sorted(rows,key=lambda x:x['total'],reverse=True)[:10] for r in rs),'top5MeanPerformance':top(rs,5),'relativeToBrazil':{str(k):round(top(rs,k)/ref[k],4) if top(rs,k)!=None else None for k in (3,5,10)}}
 out.append({'edition':year,'issued':issued,'source':url,'sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'parsedRows':len(rows),'excludedOutsideSouthAmerica':sum(any(x in z for x in ['United States','Costa Rica','Honduras']) for z in malformed),'unparsedNumericRows':sum(not any(x in z for x in ['United States','Costa Rica','Honduras']) for z in malformed),'leagueProxy':vals})
(R/'docs/conmebol-elite-proxy-v76.json').write_text(json.dumps({'method':'Official ten-year performance component (not historic/total). Equal count top 3/5/10 clubs per country, mean divided by Brazil same edition. Measures elite continental competition performance, not average league strength or player goal translation; no Mexico or Brazil B/C/D inference. Edition issued before target season, 2027 is post-2026 descriptive only.','editions':out},ensure_ascii=False,indent=2)+'\n')
for e in out: print(e['edition'],e['issued'],e['parsedRows'],e['unparsedNumericRows'],{k:v.get('relativeToBrazil',{}).get('5') for k,v in e['leagueProxy'].items()})
