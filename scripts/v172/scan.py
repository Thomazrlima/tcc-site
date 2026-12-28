from pathlib import Path
import json,re,hashlib,collections
P=Path(__file__).parent;H=P.parent
a=json.load(open(P/'runtime.json'))
ds=[H/x for x in ['fotmob-v109-profile-cache','short139/cache','serie-b-v135/cache','halftime-brazil-score/segunda/perfis','halftime-role-recovery-v144/cache','halftime-low-score-v147/cache','halftime-low-score-300-v148/cache']]+[Path('/tmp/opta-v101/fotmob_agent/cache')]
birth=json.loads((H/'ht171keeper/new/display-identity-v168-data.mjs').read_text().split('export const births168=')[1].split(';')[0])
rolemap={'GK':('Goalkeeper','GK','goleiro'),'CB':('Centre-Back','CB','defensor'),'RB':('Right-Back','FB','defensor'),'RWB':('Right-Back','FB','defensor'),'LB':('Left-Back','FB','defensor'),'LWB':('Left-Back','FB','defensor'),'DM':('Defensive Midfield','DM','meio-campista'),'CM':('Central Midfield','CM','meio-campista'),'AM':('Attacking Midfield','AM','meio-campista'),'ST':('Centre-Forward','CF','atacante'),'CF':('Centre-Forward','CF','atacante'),'RW':('Right Winger','W','atacante'),'LW':('Left Winger','W','atacante'),'RM':('Right Midfield','W','meio-campista'),'LM':('Left Midfield','W','meio-campista')}
accepted=[];reject=collections.Counter();audit=[]
for r in a:
 if r['score'] is None or r['league'] not in ('BRA1','BRA2')or not r.get('candidate'):continue
 c=r['candidate'];pid=str(c['player']);best=None
 if len(r['clubIds'])!=1 or str(c['canonicalClubId'])!=str(r['clubIds'][0]):reject['multiclub']+=1;continue
 q=birth.get(r['league']+'|'+str(r['id']));officialDob=r['dateOfBirth']
 if not officialDob and q and r['sourceIds']==['cbf:'+q[0]] and r['clubIds']==q[2]:officialDob=q[1]
 for dd in ds:
  f=dd/f'player-{pid}.html'
  if not f.is_file():continue
  try:
   raw=f.read_bytes();h=hashlib.sha256(raw).hexdigest();d=json.loads(re.search(rb'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',raw,re.S)[1])['props']['pageProps']['data']
   if str(d['id'])!=pid or str(d['primaryTeam']['teamId'])!=str(c['team']):continue
   dob=d['birthDate']['utcTime'][:10]
   if officialDob and officialDob!=dob:continue
   exactHash=c.get('identitySha256')==h
   if not exactHash and not officialDob:continue
   ps=[v for v in d.get('positionDescription',{}).get('positions',[])if v.get('isMainPosition') is True]
   if len(ps)!=1:continue
   label=ps[0]['strPosShort']['label'];mapped=rolemap.get(label)
   if not mapped or mapped[1] not in c.get('roles',{}):continue
   role,family,macro=mapped
   t={'id':r['id'],'league':r['league'],'name':r['name'],'sourceIds':r['sourceIds'],'clubIds':r['clubIds'],'siteGames':r['games'],'siteMinutes':r['minutes'],'siteGoals':r['goals'],'priorScore':r['score'],'role':role,'family':family,'macro':macro,'providerLabel':ps[0]['strPos']['label'],'positionCode':ps[0]['position'],'providerId':pid,'providerTeam':str(c['team']),'candidatePhase':c['phase'],'candidateMinutes':c['minutes'],'candidateIdentitySha256':c.get('identitySha256'),'profileSha256':h,'proof':'exact cached candidate profile SHA' if exactHash else 'exact provider ID, team, official DOB','dob':dob,'sourceUrl':f'https://www.fotmob.com/players/{pid}/','registrationOnly':True}
   if best and best['role']!=role:best=None;break
   best=t
   if exactHash:break
  except (KeyError,ValueError,AttributeError,TypeError,IndexError):continue
 if best:accepted.append(best)
 else:reject['missing/conflicting principal position or identity']+=1
print('accepted',len(accepted),collections.Counter((x['league'],x['family'])for x in accepted),'rejected',reject)
for x in accepted:print(x['name'],x['role'],x['proof'])
(P/'registration-candidates.json').write_text(json.dumps(accepted,ensure_ascii=False,indent=2))
