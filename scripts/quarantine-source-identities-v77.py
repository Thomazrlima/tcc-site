"""Quarantine demonstrably invalid legacy source IDs from derived public views.
No name-only matching, no deletion of the original source files. Historical roster
pre-cleaning records remain reproducible from source commit and source metadata.
"""
import json,collections,glob
from pathlib import Path
D=Path('dist');L=D/'latam-data';P=Path('docs')
def read(p):return json.loads(Path(p).read_text())
def write(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
files={Path(p):read(p)for p in glob.glob(str(D/'historical-rosters/*.json'))};roles=collections.defaultdict(set);names=collections.defaultdict(set)
for f,doc in files.items():
 for k,r in doc.items():
  if not isinstance(r,dict):continue
  for p in r.get('players',[]):
   i=str(p.get('id')or'')
   if i.startswith('af:') and not p.get('tccLinked'):
    roles[i,r['season']].add((r['league'],str(r['clubId'])));names[i,r['season']].add(p.get('name'))
# More than four different clubs spanning at least three different leagues in
# one season is the collision condition; never assume ordinary transfers invalid.
collisions={k:v for k,v in roles.items()if len(v)>4 and len({lg for lg,c in v})>=3}
hidx=read(D/'historical-roster-index.json');removed=collections.Counter();changed=0
for f,doc in files.items():
 dirty=False
 for k,r in doc.items():
  if not isinstance(r,dict):continue
  before=r.get('players',[])
  after=[p for p in before if (str(p.get('id')or''),r['season'])not in collisions and str(p.get('id')) not in ('0','','None') and str(p.get('sourceId')) not in ('0','api:0','af:0')]
  if len(after)==len(before):continue
  removed[r['league'],r['season']]+=len(before)-len(after);dirty=True
  r['players']=after;r['relatedCount']=len(after);r['playedCount']=sum((p.get('games')or 0)>0 for p in after);r['minutesCount']=sum(p.get('minutes')is not None for p in after);r['linkedCount']=max(0,r.get('linkedCount',0)-sum(bool(p.get('tccLinked')) for p in before if p not in after))
  r['identityQuarantined']=r.get('identityQuarantined',0)+len(before)-len(after)
  if k in hidx['rosters']:
   hidx['rosters'][k].update({q:r[q]for q in ['relatedCount','playedCount','minutesCount','linkedCount','identityQuarantined']})
 if dirty:write(f,doc);changed+=1
write(D/'historical-roster-index.json',hidx)
idx=read(L/'index.json');legacy=[]
for c in idx['coverage']:
 for view,r in [('primary',c),('secondary',c.get('secondaryCoverage')or{})]:
  if r.get('source')!='API'or not r.get('file')or r.get('rawFile'):continue
  raw=r['file'];rows=read(L/raw);good=[p for p in rows if str(p[0]).strip()not in ('0','','None')]
  if len(good)==len(rows):continue
  clean=raw.replace('.json','-identity-clean.json');write(L/clean,good)
  r.update(file=clean,rawFile=raw,rows=len(good),players=len({str(p[0])for p in good}),identityQuarantined=len(rows)-len(good),min900=sum((p[3]or 0)>=900 for p in good))
  if view=='secondary':c['secondaryFile']=clean
  legacy.append({'league':c['league'],'year':c['year'],'view':view,'rawFile':raw,'cleanFile':clean,'quarantined':len(rows)-len(good)})
write(L/'index.json',idx)
out={'method':'Derived public views quarantine zero source identifiers and unlinked API ID collisions appearing at >4 clubs in ≥3 different leagues in the same year; do not reconstruct a player from placeholder names. The original league files remain byte-identical and roster source versions in Git history. Ordinary transfer cases retained.','collisions':[{'id':i,'year':y,'clubs':len(v),'leagues':len({k[0]for k in v}),'names':sorted(str(n)for n in names[i,y])}for(i,y),v in sorted(collisions.items())],'rosterRowsQuarantined':sum(removed.values()),'rosterFilesChanged':changed,'rosterByLeagueYear':[{'league':l,'year':y,'rows':n}for(l,y),n in sorted(removed.items())],'legacyRowsQuarantined':sum(a['quarantined']for a in legacy),'legacyViews':legacy}
(P/'identity-collision-v77.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('quarantined roster',out['rosterRowsQuarantined'],'files',changed,'legacy',out['legacyRowsQuarantined'],'views',len(legacy),'collisions',len(collisions))
