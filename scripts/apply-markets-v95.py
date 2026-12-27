"""Apply audited market observation supplements without changing past model targets.
Inputs are explicit primary profiles/verified source links, source-specific IDs and actual dates.
The canonical index and aliases are separate; no name-based merge occurs in the app.
"""
import argparse,datetime,json,pathlib,collections
p=argparse.ArgumentParser();p.add_argument('--root',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--brazil',action='append',type=pathlib.Path,default=[]);p.add_argument('--latam',action='append',type=pathlib.Path,default=[]);a=p.parse_args()
D=a.root/'dist';O=a.output;cutoff='2026-12-27'
def read(f):return json.load(open(f))
def write(f,d):
 f=O/f;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
idx=read(D/'market-asof-history.json');aliases=idx.setdefault('aliases',{});obsidx=idx['players'];lidx=read(D/'latam-data/index.json');files={};before={};accepted=[];rejected=[];source_to_record={}
def recent(v):return bool(v and v.get('value',0)>0 and '2025-01-01'<=v.get('date','')<=cutoff)
def counts(rows):
 active=[r for r in rows if (r[4]or 0)>0];ps=[r for r in active if len(r)>14 and r[13] and isinstance(r[14],str) and r[14]<=cutoff]
 return {'active':len(active),'any':len(ps),'recent':sum(r[14]>='2025-01-01' for r in ps),'sameYear':sum(r[14].startswith('2026-') for r in ps),'min900':sum((r[3]or 0)>=900 for r in active),'min900Recent':sum((r[3]or 0)>=900 and r[14]>='2025-01-01' for r in ps)}
def file_rows(f):
 if f not in files:files[f]=read(D/'latam-data'/f);before[f]=counts(files[f])
 return files[f]
def apply(x,f,src):
 rows=file_rows(f);ident=str(x.get('cbfId') or x.get('id'));tm=str(x['tmId']);date=x['date']
 matches=[r for r in rows if str(r[0]).removeprefix('cbf:')==ident.removeprefix('cbf:') and (src.startswith('cbf:') or not x.get('rowDob') or len(r)>18 and r[18]==x['rowDob']) and (src.startswith('cbf:') or not x.get('file') or r[1]==x['name'] and r[2]==x['club'])]
 if not matches:return
 if not (tm.isdigit() and datetime.date.fromisoformat(date) and date<=cutoff and x['value']>0):raise ValueError(x)
 if src in aliases and aliases[src]!=tm:rejected.append({'sourceId':src,'reason':'alias conflict','input':x});return
 for rr in matches:
  if len(rr)>16 and rr[16] not in (None,'',tm):rejected.append({'sourceId':src,'reason':'existing canonical ID differs','input':x});return
 h=obsidx.setdefault(tm,[]);same=[v for v in h if v['date']==date]
 if any(v.get('conflict')or v.get('value')!=x['value']for v in same):rejected.append({'sourceId':src,'reason':'same-date price conflict','input':x});return
 reference={'date':date,'value':x['value'],'source':x.get('source')or 'Transfermarkt · perfil primário indexado','sourceUrl':x.get('sourceUrl') or 'https://www.transfermarkt.com/spieler/profil/spieler/'+tm}
 if not same:h.append(reference);h.sort(key=lambda v:v['date'])
 else:
  if x.get('sourceUrl'):same[0]['sourceUrl']=x['sourceUrl']
 aliases[src]=tm
 # latest preceding cutoff, don't silently fall back when newest is unresolved.
 eligible=[v for v in h if v['date']<=cutoff];last=max(eligible,key=lambda v:v['date'])
 if last.get('conflict') or not last.get('value'):rejected.append({'sourceId':src,'reason':'latest unresolved conflict','input':x});return
 out={**last,'tmId':tm,'identityEvidence':x.get('identityEvidence') or x.get('identitySource') or x.get('evidence'),'canonicalBirth':x.get('dob'),'referenceDate':cutoff,'carryForward':not last['date'].startswith('2026-'),'stale':last['date']<'2025-01-01'}
 source_to_record[src]=out
 for r in matches:
  while len(r)<21:r.append(None)
  if not r[14] or r[14]<=last['date']:
   r[13]=last['value'];r[14]=last['date'];r[16]=tm;r[20]=out
 accepted.append({'file':f,'sourceId':src,'matchedRows':len(matches),'tmId':tm,'marketReference':out,'evidence':x})
for pth in a.brazil:
 d=read(pth);d=d.get('observations',[]) if isinstance(d,dict) else d
 for x in d:
  src='cbf:'+str(x['cbfId']);# persistent CBF ID may legitimately play in both divisions in season
  for f in ('BRA1-2026.json','BRA2-2026.json','BRA3-2026.json','BRA4-2026.json'):
   if (D/'latam-data'/f).exists():apply(x,f,src)
for pth in a.latam:
 for x in read(pth):apply(x,x['file'],str(x['id']))
for f,r in files.items():
 write(pathlib.Path('dist/latam-data')/f,r)
 for c in lidx['coverage']:
  for cc in (c,c.get('secondaryCoverage')or{}):
   if cc.get('file')==f:
    cc['marketObserved']=sum(bool(len(q)>14 and q[13] and q[14])for q in r);cc['marketObservedSameYear']=sum(bool(len(q)>14 and q[13] and (q[14]or'').startswith('2026-'))for q in r)
# Carry into current roster views by the verified persistent provider ID, not alias names.
roster_changes=0
for f in (D/'historical-rosters').glob('*.json'):
 d=read(f);changed=False
 for m in d.values():
  if m.get('season')!=2026:continue
  for r in m.get('players',[]):
   sv=str(r.get('sourceId')or r.get('sourcePlayerId')or '')
   if r.get('source')=='CBF' and sv.isdigit():sv='cbf:'+sv
   v=source_to_record.get(sv)
   if not v:continue
   prev=r.get('latestMarket')or{}
   if prev.get('date','')<=v['date']:
    r['latestMarket']=v;changed=True;roster_changes+=1
 if changed:write(pathlib.Path('dist/historical-rosters')/f.name,d)
write(pathlib.Path('dist/market-asof-history.json'),idx);write(pathlib.Path('dist/latam-data/index.json'),lidx)
report={'method':'Source-specific persistent ID and corroborated identity; actual date and value only; aliases separate from canonical TM data; no model-target mutation','coverage':{f:{'before':before[f],'after':counts(r)}for f,r in files.items()},'accepted':accepted,'rejected':rejected,'canonicalIdsWithHistory':len(obsidx),'aliasCount':len(aliases),'rostersChanged':roster_changes}
write(pathlib.Path('docs/market-coverage-v95.json'),report)
print(json.dumps({k:v for k,v in report.items()if k not in ('accepted','rejected')},indent=2));print('accepted',len(accepted),'rejected',len(rejected))
