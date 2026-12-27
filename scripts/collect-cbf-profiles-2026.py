"""Fetch official identity evidence for unresolved Brazilian current-cohort athletes.
No joins or imputation here: name, birth date and source ID are captured verbatim."""
import json,re,html,urllib.request,concurrent.futures as cf,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'dist'
ids=json.loads((D/'identity-2026.json').read_text())
players=json.loads((D/'current-players-2026.json').read_text())['players']
jobs={}
for p in players:
 if p['league'] not in ('BRA1','BRA2'):continue
 for sid in p.get('sourceIds',[]):
  if not sid.startswith('cbf:'):continue
  cbf=sid.split(':')[1]
  if not ids['officialProfiles'].get(cbf,{}).get('dob') and (not ids['links'].get(cbf,{}).get('tm') or p.get('assists') is None):jobs[cbf]=p
out=Path('/tmp/halftime-cbf-profiles-2026.jsonl')
seen=set()
if out.exists():
 for line in out.read_text().splitlines():
  try:seen.add(json.loads(line)['cbfId'])
  except:pass
def run(j):
 cbf,p=j;lg=p['league'];u=f'https://www.cbf.com.br/futebol-brasileiro/atletas/campeonato-brasileiro/serie-{"a" if lg=="BRA1" else "b"}/2026/{cbf}'
 v={'cbfId':cbf,'league':lg,'club':p['club'],'name':p['name'],'source':u}
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Halftime academic identity reconciliation'}),timeout=18) as r:s=r.read(1500000).decode('utf8','ignore')
  m=re.search(r'<div class="styles_informations__[^"]+"><h1>([^<]+)</h1><h2>([^<]+)</h2>',s)
  dob=re.search(r'<strong>Nascimento</strong><span>([^<]+)</span>',s)
  if not m or not dob:raise ValueError('official name or DOB absent')
  alias,full=map(html.unescape,m.groups())
  v.update(alias=alias,fullName=full,dob=datetime.datetime.strptime(html.unescape(dob.group(1)),'%d/%m/%Y').strftime('%Y-%m-%d'))
 except Exception as e:v['error']=str(e)
 return v
ordered=sorted(jobs.items(),key=lambda j:(j[1]['league']!='BRA2',-j[1]['minutes']))
print('profiles',len(jobs),'already',len(seen),flush=True)
with out.open('a') as f,cf.ThreadPoolExecutor(max_workers=5) as e:
 for i,x in enumerate(e.map(run,[(k,v)for k,v in ordered if k not in seen]),1):
  f.write(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if i%25==0:print(i,'/',len(jobs)-len(seen),flush=True)
