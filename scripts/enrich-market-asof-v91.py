#!/usr/bin/env python3
"""Recover real historical market observations, exact IDs / DOB only.
Writes a separate patch directory, never changes inputs. Last published value at
or before season-end (or current reference 2026-12-27), no estimated price or
future leakage. The original TCC frozen outcome sample is unchanged.
"""
import argparse, collections, csv, datetime as dt, gzip, hashlib, json, re, unicodedata
from pathlib import Path
ap=argparse.ArgumentParser()
ap.add_argument('--root',type=Path,required=True)
ap.add_argument('--output',type=Path,required=True)
ap.add_argument('--sources',type=Path,default=Path('/tmp'))
ap.add_argument('--manual',type=Path,default=None)
ap.add_argument('--cutoff',default='2026-12-27')
args=ap.parse_args(); D=args.root/'dist'; P=args.root/'docs'; T=args.sources; O=args.output; O.mkdir(parents=True,exist_ok=True)
cutoff=dt.date.fromisoformat(args.cutoff)
def read(p): return json.loads(Path(p).read_text())
def write(p,a):
 p=O/p;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n')
def norm(n):return ' '.join(re.findall(r'[a-z0-9]+',unicodedata.normalize('NFKD',str(n or '')).encode('ascii','ignore').decode().lower()))
def dob(v):
 s=str(v or '')[:10]
 try:return dt.date.fromisoformat(s).isoformat()
 except ValueError:return None
def tm(v):return str(v) if str(v).isdigit() and int(v)>0 else None
def positive(v):
 try:return int(float(v)) if float(v)>0 else None
 except (ValueError,TypeError,OverflowError):return None
sourcefiles={
 'dcaribou_profiles':T/'tcc-scouting-data/players.csv.gz',
 'salimt_profiles':T/'halftime-tm-historical/player_profiles.csv',
 'dcaribou_valuations':T/'tcc-scouting-data/player_valuations.csv.gz',
 'salimt_valuations':T/'halftime-tm-historical/player_market_value.csv',
}
profile=collections.defaultdict(set); names=collections.defaultdict(set)
for src in ['dcaribou_profiles','salimt_profiles']:
 f=sourcefiles[src]
 with (gzip.open(f,'rt')if f.suffix=='.gz'else f.open())as fp:
  for r in csv.DictReader(fp):
   i=tm(r['player_id']);b=dob(r.get('date_of_birth'))
   if not (i and b):continue
   profile[i].add(b)
   for n in [r.get('name'),r.get('player_name'),r.get('name_in_home_country'),' '.join([r.get('first_name')or'',r.get('last_name')or''])]:
    n=norm(n)
    if n:names[n,b].add(i)
def exact(ns,b):
 if not b:return None
 c=set()
 for n in ns:
  if norm(n):c.update(names[norm(n),b])
 if len(c)==1:
  i=next(iter(c))
  if len(profile[i])==1:return i
 return None
links=collections.defaultdict(set); evidence=collections.defaultdict(set); bdates=collections.defaultdict(set)
def add_link(source,i,b,why):
 i=tm(i);b=dob(b)
 if not source or not i:return
 links[source].add(i);evidence[source].add(why)
 if b:bdates[source].add(b)
def from_names(s,ns,b,why):
 b=dob(b);i=exact(ns,b)
 if i:add_link(s,i,b,why+' · unique exact name/DOB in both pinned TM registries')
base=read(D/'identity-2026.json')
for s,p in base['officialProfiles'].items():
 if p.get('dobConflict'):continue
 b=p.get('dob')
 from_names('cbf:'+s,[p.get('fullName'),p.get('alias')],b,p.get('url')or'CBF official profile')
 q=base['links'].get(s,{})
 if b and q.get('tm') and (not q.get('dateOfBirth')or dob(q['dateOfBirth'])==dob(b)):
  add_link('cbf:'+s,q['tm'],b,'Existing verified CBF/TM persistent link')
low=read(P/'cbf-lower-identity-market-v71.json')['records']
for p in low:
 s='cbf:'+str(p['cbfId']);b=p.get('dob')
 from_names(s,[p.get('fullName'),p.get('alias')],b,p.get('cbfSource')or'CBF official profile')
 if p.get('tm'):add_link(s,p['tm']['tmId'],b,'V71 verified CBF/TM')
for p in read(P/'espn-latam-market-2026.json')['matches']:
 if p.get('identitySourceLevel')=='club_shirt_fullname_no_espn_dob':continue
 add_link('espn:'+str(p['espnId']),p['tmId'],p.get('dob'),'V72 permanent ESPN/TM crosswalk')
for p in read(T/'halftime-historical-espn-tm-values.json')['records']:
 add_link('espn:'+str(p['espnId']),p['tmId'],p.get('dob'),'Historical ESPN+TM exact name/DOB: '+p.get('source',''))
cross=json.load(gzip.open(T/'halftime-player-identity-crosswalk-2026.json.gz','rt'))
for p in cross['links']:
 if p.get('conflict'):continue
 if p.get('cbfId'):add_link('cbf:'+str(p['cbfId']),p.get('transfermarktId'),p.get('dateOfBirth'),'Verified 2026 crosswalk with independent provider evidence')
 for i in p.get('espnIds',[]):add_link('espn:'+str(i),p.get('transfermarktId'),p.get('dateOfBirth'),'Verified 2026 crosswalk')
 for i in p.get('cbfIds',[]):add_link('cbf:'+str(i),p.get('transfermarktId'),p.get('dateOfBirth'),'Verified 2026 crosswalk')
for n in ['halftime-historical-match-espn-identities.jsonl','halftime-espn-current-latam-identities.jsonl','halftime-espn-core-historical-athletes.jsonl']:
 f=T/n
 for line in f.open():
  p=json.loads(line)
  if p.get('valid') and p.get('birth'):from_names('espn:'+str(p['id']),[p.get('name'),p.get('alias'),p.get('matchName'),p.get('rosterName')],p['birth'],p.get('source')or n)
for n in ['halftime-cbf-lower-current-profiles.jsonl','halftime-cbf-profiles-2026.jsonl']:
 for line in (T/n).open():
  p=json.loads(line)
  if p.get('dob')and not p.get('dobConflict'):
   source=p.get('cbfId') or p.get('cbf') or p.get('id')
   if source:from_names('cbf:'+str(source),[p.get('alias'),p.get('fullName'),p.get('name')],p['dob'],p.get('source')or n)
# Consolidate already verified source IDs for active CBF/ESPN cohort and
# historical CBF rows carrying explicit canonical TM ID plus birth evidence.
# Do not use legacy API numeric IDs across providers.
for f in ['current-players-2026.json','current-latam-tactical-2026.json']:
 for p in read(D/f)['players']:
  i=tm(p['id'])
  if i:
   for sid in p.get('sourceIds',[]):
    if sid.startswith(('cbf:','espn:')):add_link(sid,i,p.get('dateOfBirth'),'Existing verified V90 active cohort identity')
for c in read(D/'latam-data/index.json')['coverage']:
 if c.get('source')!='CBF' or not c.get('file'):continue
 for r in read(D/'latam-data'/c['file']):
  if len(r)>18 and tm(r[16]) and dob(r[18]) and dob(r[18]) in profile[tm(r[16])]:
   add_link('cbf:'+str(r[0]),r[16],r[18],'Explicit CBF/TM verified canonical ID and consistent DOB in V90 historical observation')
manual=read(args.manual) if args.manual else {'observations':[],'limits':[]}
for p in manual['observations']:
 s='cbf:'+p['cbfId'];i=p['tmId'];b=p['dob']
 if p['sourceUrl'].endswith('/'+i) and p['cbfSource']:
  add_link(s,i,b,p['cbfSource']+'; '+p['sourceUrl']+' · exact full name/DOB and club as observed in official primary profiles')
amb={s for s,c in links.items() if len(c)!=1 or len(bdates[s])>1}
def identity(s,known=None,ns=(),birth=None):
 # Dataset-explicit registered TM ID only (not any numeric provider ID).
 known=tm(known); candidates=set()
 if s in amb:return None,None
 if known:candidates.add(known)
 if s in links:candidates.update(links[s])
 v=exact(ns,dob(birth))
 if v:candidates.add(v)
 if len(candidates)!=1:return None,None
 i=next(iter(candidates))
 if dob(birth) and profile[i] and dob(birth) not in profile[i]:
  # An already verified AUF identity sometimes has a one-day discrepancy;
  # only existing explicit linked ID may retain its corroborated identity.
  if not known or s not in links:return None,None
 why=('existing explicit verified TM ID' if known else 'persistent verified '+str(s).split(':')[0]+' ID' if s in links else 'unique exact normalized name + DOB across pinned registries')
 return i,why
def status(row,y):return {'date':row[14],'value':positive(row[13])} if len(row)>14 and dob(row[14]) and positive(row[13]) and row[14][:10]<=min(cutoff,dt.date(y,12,31)).isoformat() else None
def rstatus(r,y,k='latestMarket'):
 p=r.get(k)
 if not p:return None
 return p if dob(p.get('date'))and positive(p.get('value'))and p['date'][:10]<=min(cutoff,dt.date(y,12,31)).isoformat() else None
idx=read(D/'latam-data/index.json'); arrays={}; refs=collections.defaultdict(list); requests=[]; ids=set()
def record(file,row,lg,y,view,source_id,known,names_,birth,existing,active):
 i,why=identity(source_id,known,names_,birth)
 if i:ids.add(i)
 refs[file].append({'row':row,'league':lg,'year':y,'view':view,'sourceId':source_id,'tmId':i,'identity':why,'previous':existing,'active':active})
for c in idx['coverage']:
 lg=c['league'];y=c['year']
 for view,v in [('primary',c),('secondary',c.get('secondaryCoverage')or{})]:
  f=v.get('file')
  if not f:continue
  a=arrays.setdefault(f,read(D/'latam-data'/f));src=v.get('source')
  for r in a:
   sid=str(r[0]);known=r[16]if len(r)>16 else None;birth=r[18]if len(r)>18 else None
   if src=='API': # previously quarantined identity mappings cannot be revived
    source_id=None;known=None;birth=None
   elif src=='CBF':source_id='cbf:'+sid
   elif ':' in sid:source_id=sid
   else:source_id=None
   record(f,r,lg,y,view,source_id,known,[r[1]],birth,status(r,y),(r[4]or 0)>0)
rosters={}
bios=read(D/'biographies.json')['players']
for f in sorted((D/'historical-rosters').glob('*.json')):
 a=read(f);rosters[f.name]=a
 for k,r in a.items():
  lg=r['league'];y=r['season']
  for p in r['players']:
   sid=str(p.get('sourceId')or p['id']);i=tm(p['id']);source=p.get('source')
   known=i if i and (source in ['ESPN','AUF','CBF','Transfermarkt'] or i in bios) else None
   if not ':'in sid:sid=None
   record('roster/'+f.name,p,lg,y,'club_rosters',sid,known,[p['name'],p.get('sourceName')],p.get('profileBirth'),rstatus(p,y),(p.get('games')or 0)>0)
cohorts={}
for f in ['current-players-2026.json','current-latam-tactical-2026.json']:
 a=read(D/f);cohorts[f]=a
 for p in a['players']:
  sid=next((s for s in p.get('sourceIds',[])if s.startswith(('cbf:','espn:'))),None)
  record(f,p,p['league'],2026,'cohort',sid,p['id'],[p['name']],p.get('dateOfBirth'),rstatus(p,2026,'marketReference'),(p.get('games')or 0)>0)
# Include all known canonical players in frozen TCC biographies, plus current
# market index. No mutation of frozen data/targets.
ids.update(i for i in bios if tm(i))
mkt=read(D/'current-market-index.json');ids.update(i for i in mkt['players']if tm(i))
# Values from real source observations, dates preserved. Same-day disagreements
# are removed unless the original row's existing verified observation is kept.
values=collections.defaultdict(dict);conflicts=set()
def add_value(i,date,v,source,sourceUrl=None):
 i=tm(i);v=positive(v);date=dob(date)
 if not i or i not in ids or not date or not v or date>args.cutoff:return
 k=(i,date);old=values[i].get(date)
 if old and old['value']!=v:conflicts.add(k);return
 if old:
  old['sources']=sorted(set(old['sources']+[source]))
  if sourceUrl:old['sourceUrl']=sourceUrl
 else:
  url=sourceUrl or ('https://github.com/dcaribou/transfermarkt-datasets' if 'dcaribou' in source else None)
  values[i][date]={'date':date,'value':v,'source':source,'sources':[source],**({'sourceUrl':url}if url else {})}
for src,dkey,vkey,label in [('dcaribou_valuations','date','market_value_in_eur','Transfermarkt via dcaribou · snapshot julho/2026'),('salimt_valuations','date_unix','value','Transfermarkt via salimt · snapshot outubro/2025')]:
 f=sourcefiles[src]
 with (gzip.open(f,'rt')if f.suffix=='.gz'else f.open())as fp:
  for p in csv.DictReader(fp):add_value(p['player_id'],p[dkey],p[vkey],label)
for p in manual['observations']:
 if 'cbf:'+p['cbfId'] not in amb:
  add_value(p['tmId'],p['date'],p['value'],'Transfermarkt · perfil primário indexado',p['sourceUrl'])
# Explicit published dated observations already verified and indexed.
for i,p in mkt['players'].items():add_value(i,p.get('date'),p.get('value'),p.get('source')or'Transfermarkt · índice validado anterior')
for a in refs.values():
 for r in a:
  p=r['previous']
  if r['tmId'] and p:add_value(r['tmId'],p.get('date'),p.get('value'),p.get('source')or'Transfermarkt · observação validada na base V90')
for i,date in conflicts:values[i][date]={'date':date,'value':None,'source':'Conflict between published source snapshots','conflict':True}
# Unique as-of reference for each season, and actual source date. Avoid storing
# entire underlying raw source: only observations actually selected per year.
obs={}
def asof(i,y):
 d=min(cutoff,dt.date(y,12,31)).isoformat()
 vv=[v for k,v in values.get(i,{}).items()if k<=d]
 if not vv:return None
 return max(vv,key=lambda r:r['date'])
for i in ids:
 a={v['date']:v for y in range(2020,2027)if (v:=asof(i,y))}
 if a:obs[i]=list(sorted(a.values(),key=lambda r:r['date']))
write(Path('dist/market-asof-history.json'),{'method':'Latest positive actual dated Transfermarkt observation ≤ end of selected calendar year; 2026 cutoff '+args.cutoff+'; same-day conflicts excluded; dates retained; no model estimates or identity guessed from name alone. Older values are historical references, not current prices.','cutoff':args.cutoff,'players':obs})
counts=collections.defaultdict(collections.Counter);changes=collections.Counter();audit=[]
for f,rs in refs.items():
 for m in rs:
  r=m['row'];lg=m['league'];y=m['year'];i=m['tmId'];c=counts[lg,y,m['view']]
  c['rows']+=1;c['active']+=m['active'];c['linked']+=bool(i)
  old=m['previous'];new=asof(i,y)
  if new and new.get('conflict') and (not old or old['date']<=new['date']):
   c['latestConflict']+=1
   if isinstance(r,list):
    while len(r)<21:r.append(None)
    r[20]={'conflict':True,'date':new['date'],'source':new['source'],'tmId':i}
   else:r['marketConflict']={'date':new['date'],'source':new['source'],'tmId':i}
   changes[f]+=1
   continue
  c['before']+=bool(old);c['activeBefore']+=bool(old and m['active'])
  c['sameYearBefore']+=bool(old and old['date'].startswith(str(y)))
  c['recentBefore']+=bool(old and int(old['date'][:4])>=y-1);c['activeRecentBefore']+=bool(old and m['active']and int(old['date'][:4])>=y-1)
  # Do not override newer verified existing records; unresolved same-day
  # conflicts are neither propagated nor relabelled as newly established.
  if old and (not new or old['date']>=new['date']):new=old
  if new:
   c['after']+=1;c['activeAfter']+=m['active'];c['sameYearAfter']+=new['date'].startswith(str(y));c['activeSameYearAfter']+=bool(m['active'] and new['date'].startswith(str(y)))
   if not new['date'].startswith(str(y)):c['carryForward']+=1
   c['recentAfter']+=int(new['date'][:4])>=y-1;c['activeRecentAfter']+=bool(m['active']and int(new['date'][:4])>=y-1)
   c['staleAfter']+=int(new['date'][:4])<y-1;c['activeStaleAfter']+=bool(m['active']and int(new['date'][:4])<y-1)
   if not old or new['date']>old['date']:
    c['added' if not old else 'newer']+=1
    if isinstance(r,list):
     while len(r)<20:r.append(None)
     r[13]=new['value'];r[14]=new['date']
     while len(r)<21:r.append(None)
     r[20]={'source':new.get('source'),'sourceUrl':new.get('sourceUrl'),'tmId':i,'identityEvidence':m['identity'],'date':new['date'],'referenceDate':min(cutoff,dt.date(y,12,31)).isoformat(),'days':(min(cutoff,dt.date(y,12,31))-dt.date.fromisoformat(new['date'])).days,'carryForward':int(new['date'][:4])<y,'stale':int(new['date'][:4])<y-1}
     # This is explicit canonical TM ID, not replacing source athlete ID.
     if i and not r[16]:r[16]=i
     if not r[18] and m['sourceId'] and len(bdates[m['sourceId']])==1:r[18]=next(iter(bdates[m['sourceId']]))
    else:
     if m['view']=='cohort':r['marketReference']=new;r['value']=new['value'];r['valuationDate']=new['date']
     else:r['latestMarket']=new
    changes[f]+=1
    audit.append({'file':f,'league':lg,'year':y,'view':m['view'],'sourceId':m['sourceId'],'tmId':i,'identity':m['identity'],'market':new,'old':old})
for f,a in arrays.items():
 if changes[f]:write(Path('dist/latam-data')/f,a)
for f,a in rosters.items():
 if changes['roster/'+f]:write(Path('dist/historical-rosters')/f,a)
for f,a in cohorts.items():
 if changes[f]:write(Path('dist')/f,a)
# Update current-market-index with latest <= reference, but preserve existing
# metadata and only fill actual confirmed canonical IDs, no estimates.
# Existing latest 2026 remains, previous years can now be shown as dated.
for i in ids:
 v=asof(i,2026)
 if v and not v.get('conflict') and (i not in mkt['players'] or mkt['players'][i].get('date','')<v['date']):mkt['players'][i]=v
write(Path('dist/current-market-index.json'),mkt)
for c in idx['coverage']:
 for v in [c,c.get('secondaryCoverage')or{}]:
  if v.get('file') in arrays:
   a=arrays[v['file']]
   v['marketObserved']=sum(bool(status(r,c['year']))for r in a)
   v['marketObservedSameYear']=sum(bool(status(r,c['year'])and str(r[14]).startswith(str(c['year'])))for r in a)
write(Path('dist/latam-data/index.json'),idx)
summary=[{'league':l,'year':y,'view':v,**dict(c)}for(l,y,v),c in sorted(counts.items())]
report={'method':'Persistent verified CBF/ESPN/TM IDs, or unique exact name+DOB in two frozen TM profile snapshots. API identity-quarantined views untouched. Only positive externally observed valuation dated ≤ selected reference. Existing latest value remains if newer. No imputation; same-day conflicting source observations marked in the index; do not fall back to an earlier price when the latest observation date conflicts. Prices from previous years explicitly distinguish carry-forward; a dated appraisal does not guarantee transfer fee or current value.','cutoff':args.cutoff,'canonicalIds':len(ids),'idsWithValuations':len(obs),'ambiguousIdentitySources':len(amb),'sameDayConflicts':len(conflicts),'sourceSHA256':{k:hashlib.sha256(f.read_bytes()).hexdigest()for k,f in sourcefiles.items()},'coverage':summary,'filesChanged':dict(changes)}
report['manualPrimaryObservations']=len(manual['observations']);report['manualSourceAudit']=manual['limits'];
if args.manual:report['sourceSHA256']['direct_primary_manual']=hashlib.sha256(args.manual.read_bytes()).hexdigest()
write(Path('docs/market-asof-coverage-v91.json'),report)
write(Path('docs/market-direct-v91.json'),manual)
write(Path('private-identity-price-audit-v91.json'),audit)
for x in summary:
 if x['year']==2026 and x['view']in ('primary','cohort'):print(x)
print('files',sum(bool(x)for x in changes.values()),'new observations',len(audit),'ids',len(ids),'priced',len(obs),'conflicts',len(conflicts))
