"""Use only current ESPN roster fields joined through a verified persistent ID + exact DOB."""
from pathlib import Path
import json,collections,hashlib
R=Path(__file__).resolve().parents[1];D=R/'dist';L=D/'latam-data';p=Path('/tmp/halftime-espn-biometry-v75.jsonl')
idx=json.loads((L/'index.json').read_text());cross=collections.defaultdict(set)
current=json.loads((D/'current-players-2026.json').read_text())['players'];cbfids=collections.defaultdict(set)
for r in current:
 for sid in r.get('sourceIds',[]):
  if str(sid).startswith('cbf:'):cbfids[(r['league'],str(sid).split(':')[1])].add(str(r['id']))
for r in json.loads((R/'docs/official-cbf-espn-identity-2026.json').read_text())['records']:
 ids=cbfids.get((r['league'],str(r['cbfId'])),set())
 canonical=str(r['tmId']) if r.get('tmId') else next(iter(ids)) if len(ids)==1 else None
 if not r.get('conflict') and canonical and r.get('dob'):cross[(r['league'],str(r['clubId']),str(r['espnId']))].add((canonical,str(r['dob'])[:10]))
identity=json.loads((D/'identity-2026.json').read_text());links=identity['links'];official=identity['officialProfiles']
for k,r in json.loads((D/'espn-observations-2026-verified.json').read_text()).items():
 club,year,lg,pid=k.split('|');cbf=str(r.get('cbfId') or '');o=official.get(cbf,{})
 if o.get('dobConflict') or not o.get('dob'):continue
 link=links.get(cbf,{})
 if link.get('dateOfBirth') and str(link['dateOfBirth'])[:10]!=str(o['dob'])[:10]:continue
 if r.get('tmId') and str(link.get('tm'))!=str(r['tmId']):continue
 if pid not in cbfids.get((lg,cbf),set()) and str(r.get('tmId'))!=pid:continue
 cross[(lg,club,str(r['espnId']))].add((pid,str(o['dob'])[:10]))
clubs=json.loads((D/'current-club-catalog-2026.json').read_text())['clubs'];byname=collections.defaultdict(list)
for cid,c in clubs.items():byname[(c['league'],str(c.get('sourceName') or ''))].append(cid)
for c in idx['coverage']:
 if c['year']!=2026 or c['league'].startswith('BRA'):continue
 for r in json.loads((L/c['file']).read_text()):
  if len(r)<19 or not r[16] or not r[18] or not str(r[0]).startswith('espn:'):continue
  match=byname.get((c['league'],r[2]),[])
  if len(match)==1:cross[(c['league'],match[0],str(r[0]).split(':')[1])].add((str(r[16]),str(r[18])[:10]))
cache={}
for line in p.read_text().splitlines():
 try:a=json.loads(line);cache[(a['league'],a['teamId'])]=a
 except ValueError:pass
fields=collections.defaultdict(list);counts=collections.defaultdict(collections.Counter)
for a in cache.values():
 c=counts[a['league']];c['teams_attempted']+=1
 if not a['valid']:continue
 c['teams_valid']+=1
 for b in a['athletes']:
  c['roster_rows']+=1;k=(a['league'],str(a['clubId']),b['espnId']);links=cross.get(k,set())
  if len(links)!=1:continue
  pid,dob=next(iter(links))
  if dob!=b['dob']:c['dob_conflict']+=1;continue
  c['linked']+=1;fields[pid].append({'dateOfBirth':dob,'height':b['heightCm'],'weight':b['weightKg'],'nationality':b['citizenship'],'source':a['source'],'collectedAt':a['collectedAt'],'league':a['league']})
  for k in ['heightCm','weightKg','citizenship']:c[k]+=b[k] is not None
out={};conflicts=collections.Counter()
for pid,rs in fields.items():
 vals={}
 for k in ('dateOfBirth','height','weight','nationality'):
  a={r[k] for r in rs if r[k] is not None}
  if len(a)==1:vals[k]=next(iter(a))
  if len(a)>1:conflicts[k]+=1
 if len(vals)>1:out[pid]={**vals,'sources':sorted({r['source'] for r in rs}),'collectedAt':max(r['collectedAt'] for r in rs),'fieldsSource':'ESPN · elenco 2026, identidade persistente + nascimento'}
m={'method':'Current-season ESPN roster biometry, exact persistent ID and DOB, explicitly displayed inches/pounds converted. Existing dated historical measurements remain untouched; no name-only joins, conflicts omitted.','counts':counts,'uniqueMatched':len(out),'fields':{k:sum(k in a for a in out.values()) for k in ['height','weight','nationality','dateOfBirth']},'conflicts':conflicts,'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
(D/'current-biometry-2026.json').write_text(json.dumps({'players':out,'method':m['method']},ensure_ascii=False,separators=(',',':'))+'\n');(R/'docs/espn-biometry-v75-audit.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n');print(json.dumps(m,ensure_ascii=False))
