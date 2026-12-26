"""Link CBF identity to historical API/TCC evidence, preserving source IDs.
Run: python build_crosswalk.py CBF_CSV HISTORICAL_DIR PREVIOUS_CBF_IDENTITY_JSON OUTPUT_DIR
Historical JSONs are the versioned site roster files, 2020–2025 only.
"""
import sys,csv,json,pathlib,re,unicodedata,collections,hashlib
cbf,rosterDir,previous,out=map(pathlib.Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
club_names={'Athletico Paranaense / PR':'679','Atlético Mineiro / MG':'330','Bahia / BA':'10010','Botafogo / RJ':'537','Chapecoense / SC':'17776','Corinthians / SP':'199','Coritiba / PR':'776','Cruzeiro / MG':'609','Flamengo / RJ':'614','Fluminense / RJ':'2462','Grêmio / RS':'210','Internacional / RS':'6600','Mirassol / SP':'3876','Palmeiras / SP':'1023','Red Bull Bragantino / SP':'8793','Remo / PA':'10997','Santos / SP':'221','São Paulo / SP':'585','Vasco da Gama / RJ':'978','Vitória / BA':'2125','América / MG':'2863','Athletic / MG':'64918','Atlético Goianiense / GO':'15172','Avaí / SC':'2035','Botafogo / SP':'9030','CRB / AL':'11449','Ceará / CE':'2029','Criciúma / SC':'7178','Cuiabá / MT':'28022','Fortaleza / CE':'10870','Goiás / GO':'3197','Gremio Novorizontino - / SP':'37474','Novorizontino / SP':'37474','Juventude / RS':'10492','Londrina / PR':'1693','Náutico / PE':'2646','Operário / PR':'27214','Ponte Preta / SP':'1134','Sport / PE':'8718','São Bernardo / SP':'16439','Vila Nova / GO':'5677','Brasil / RS':'10560','CSA / AL':'18545','Confiança / SE':'3280','Figueirense / SC':'4064','Guarani / SP':'1755','Oeste / SP':'21829','Paraná / PR':'309','Sampaio Corrêa / MA':'3319','Brusque / SC':'14390','Ituano / SP':'4773','Tombense / MG':'3234','ABC / RN':'7209','Amazonas / AM':'87727','Paysandu / PA':'6347','Ferroviária / SP':'15882','Volta Redonda / RJ':'4176'}
old={};new={}
for p in rosterDir.glob('*.json'):
 for k,v in json.loads(p.read_text()).items():
  if v['season']<=2025:old[k]=v
  elif v['season']==2026:new[k]=v
prev=json.loads(previous.read_text())['links']
# Normalize only accents, spaces and punctuation; retain source ellipses as evidence of truncation.
def norm(s):return re.findall(r'[a-z0-9]+|\.\.\.',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower())
def match_name(cbfname,alias):
 a=[t for t in norm(alias) if t!='...'];b=norm(cbfname)
 if not a:return None
 pairs=[(t,i+1<len(b) and b[i+1]=='...') for i,t in enumerate(b) if t!='...']
 if len(a)==1:
  return 'literal_single' if a[0] in [x for x,_ in pairs] and len(a[0])>=3 else None
 if any(pairs[i:i+len(a)] and [x for x,_ in pairs[i:i+len(a)]]==a for i in range(len(pairs)-len(a)+1)):return 'literal_contiguous'
 # Ordered distinct tokens, at most one truncated token, leading literal exact.
 if a[0] not in [x for x,_ in pairs]:return None
 i=0;trunc=0
 for token,cut in pairs:
  if i>=len(a):break
  if token==a[i]:i+=1
  elif i>0 and cut and len(token)>=3 and a[i].startswith(token) and trunc==0:i+=1;trunc+=1
 return ('ordered_truncated' if trunc else 'literal_ordered') if i==len(a) else None
def nint(v):
 try:return int(float(v))
 except:return None
links=collections.defaultdict(set);rev=collections.defaultdict(set);evidence=[];rejected=[];tm_for=collections.defaultdict(set)
for r in csv.DictReader(cbf.open()):
 cid=club_names.get(r['club']);k=f"{cid}|{r['season']}|{r['league']}"
 if not cid or k not in old:continue
 rg=nint(r['games']);rs=nint(r['starts']);rm=nint(r['regulation_minutes']);full=nint(r['minutes']);goals=nint(r['goals'])
 if not rg or not rm or rg<2:continue
 cand=[]
 for p in old[k]['players']:
  if not p.get('sourceId') or not p.get('minutes') or p['games']<2 or not p.get('name'):continue
  mode=match_name(r['name'],p['name']) or match_name(r['name'],p.get('sourceName',''))
  if not mode:continue
  pg=p['games'];pm=p['minutes'];ps=p['starts'];td=p.get('tcc') or {}
  if abs(pg-rg)>1 or abs(ps-rs)>1:continue
  if min(abs(rm-pm),abs(full-pm))>max(60,.055*rm):continue
  if mode in ('literal_single','ordered_truncated') and (rg<4 or rm<150 or pg!=rg):continue
  if mode=='literal_ordered' and (rg<3 or rm<90):continue
  if rg<=3 and (pg!=rg or abs(rm-pm)>25):continue
  if p['tccLinked'] and not td.get('multipleClubs') and goals is not None and td.get('goals') is not None and goals!=td['goals']:continue
  cand.append((p,mode))
 if len(cand)!=1:continue
 p,mode=cand[0];pg=p['games'];pm=p['minutes'];ps=p['starts'];cbfid=str(r['cbf_id']);api=str(p['sourceId']);tm=str(p['id']) if p['tccLinked'] and str(p['id']).isdigit() else None
 if cbfid in prev and tm and prev[cbfid]!=tm:rejected.append({'cbf':cbfid,'api':api,'reason':'TCC earlier verified conflict'});continue
 links[cbfid].add(api);rev[api].add(cbfid)
 if tm:tm_for[cbfid].add(tm)
 evidence.append({'cbf':cbfid,'api':api,'tm':tm,'club':cid,'season':int(r['season']),'league':r['league'],'nameCBF':r['name'],'nameAPI':p['name'],'mode':mode,'gamesCBF':rg,'gamesAPI':pg,'startsCBF':rs,'startsAPI':ps,'regulationMinutesCBF':rm,'actualMinutesCBF':full,'minutesAPI':pm,'goalsCBF':goals})
# Require bijection across all years, preserve earlier TCC joins.
for e in evidence:
 c=e['cbf'];a=e['api']
 if len(links[c])!=1 or len(rev[a])!=1 or len(tm_for[c])>1:continue
 if c in prev and tm_for[c] and prev[c] not in tm_for[c]:continue
 # mapping kept even if only historical API profile, no market value invented
valid={}
for c,a in links.items():
 if len(a)!=1 or len(rev[next(iter(a))])!=1 or len(tm_for[c])>1:continue
 if c in prev and tm_for[c] and prev[c] not in tm_for[c]:continue
 valid[c]={'api':next(iter(a)),'tm':prev.get(c) or next(iter(tm_for[c]),None)}
# Every published TCC identity is one-to-one, including prior accepted CBF links.
bytm=collections.defaultdict(set)
for c,v in valid.items():
 if v['tm']:bytm[v['tm']].add(c)
for c,tm in prev.items():bytm[tm].add(c)
valid={c:v for c,v in valid.items() if not v['tm'] or len(bytm[v['tm']])==1}
all2026={str(p['sourceId']).removeprefix('cbf:') for k,v in new.items() for p in v['players']}
result={c:v for c,v in valid.items() if c in all2026}
audit=[e for e in evidence if e['cbf'] in result and e['api']==result[e['cbf']]['api']]
# Retain season-specific provenance. Name is presentation; CBF minutes and games remain unchanged.
photo=json.loads((rosterDir.parent/'historical-roster-index.json').read_text())['photos']
profiles=json.loads((rosterDir.parent/'biographies.json').read_text())['players']
for c,v in result.items():
 v['historicalSeasons']=sorted(set(e['season'] for e in audit if e['cbf']==c));v['name']=max([e['nameAPI'] for e in audit if e['cbf']==c],key=lambda n:(len(n),n))
 url=(profiles.get(v['tm'],{}).get('photo') if v['tm'] else None);v['photo']=(url if url and 'default.' not in url else None) or photo.get(v['api'])
 v['historicalPositionOnly']=True
 hist=[]
 for e in audit:
  if e['cbf']!=c:continue
  k=f"{e['club']}|{e['season']}|{e['league']}"
  r=next((r for r in old[k]['players'] if str(r['sourceId'])==v['api']),None)
  if r and r.get('positionMacro') in ('G','D','M','F'):hist.append({'year':e['season'],'clubId':e['club'],'macro':r['positionMacro']})
 if hist:v['historicalMacro']=max(hist,key=lambda h:h['year'])

manual={
'712776':{'name':'Augusto Pucci','profileTM':'1355323','photo':'https://live.staticflickr.com/65535/55173541354_0209aa8977_c.jpg','photoCredit':'Paulo Paiva / Sport Recife','identitySources':['https://www.cbf.com.br/futebol-brasileiro/atletas/campeonato-brasileiro/serie-b/2026/712776','https://www.transfermarkt.com/augusto/profil/spieler/1355323','https://sportrecife.com.br/futebol/sport-renova-com-lateral-direito-augusto-pucci/']},
'461774':{'name':'Biel Fonseca','profileTM':'867139','photo':'https://images.fotmob.com/image_resources/playerimages/1233136.png','photoCredit':'FotMob profile','identitySources':['https://www.cbf.com.br/futebol-brasileiro/atletas/campeonato-brasileiro/serie-d/2026/461774','https://www.transfermarkt.com.br/biel-fonseca/profil/spieler/867139','https://www.fotmob.com/players/1233136/biel']},
'432216':{'name':'Thiago Couto','profileTM':'546217','identitySources':['https://www.cbf.com.br/futebol-brasileiro/atletas/campeonato-brasileiro/serie-b/2026/432216','https://www.transfermarkt.com/thiago-couto/profil/spieler/546217']},
'566865':{'name':'Marcelo Ajul','photo':'https://images.fotmob.com/image_resources/playerimages/1277901.png','photoCredit':'FotMob profile','identitySources':['https://www.transfermarkt.com.br/marcelo-ajul/profil/spieler/910216','https://sportrecife.com.br/futebol/sport-renova-contrato-com-marcelo-ajul-mais-um-sonho-realizado/','https://www.fotmob.com/players/1277901/marcelo-ajul']}
}
for c,v in manual.items():
 if c not in result:result[c]={'api':None,'tm':None,'historicalSeasons':[],'historicalPositionOnly':True}
 result[c].update(v)
cover=[]
for k,v in new.items():
 r=v['players'];linked=[p for p in r if str(p['sourceId']).removeprefix('cbf:') in result];old_count=sum(p['tccLinked'] for p in r);new_count=sum(bool(p['tccLinked'] or result.get(str(p['sourceId']).removeprefix('cbf:'),{}).get('tm')) for p in r)
 cover.append({'key':k,'total':len(r),'historicalIdentity':len(linked),'photoAvailable':sum(bool(result[str(p['sourceId']).removeprefix('cbf:')]['photo']) for p in linked),'tmBefore':old_count,'tmAfter':new_count})
output={'schemaVersion':1,'source':'CBF stable player ID ⇔ API historical ID ⇔ TCC when already identity-linked (2020–25)','links':result,'coverage':cover}
(out/'identity-2026.json').write_text(json.dumps(output,ensure_ascii=False,separators=(',',':'))+'\n')
(out/'identity-evidence-2026.json').write_text(json.dumps(audit,ensure_ascii=False,separators=(',',':'))+'\n')
(out/'identity-rejected-2026.json').write_text(json.dumps(rejected,ensure_ascii=False,separators=(',',':'))+'\n')
print('unique historical identity',len(valid),'2026',len(result),'with photos',sum(bool(v['photo']) for v in result.values()),'TCC before',sum(c['tmBefore'] for c in cover),'after',sum(c['tmAfter'] for c in cover))
print('Perotti',result.get('419436'))
print('Sport',next(c for c in cover if c['key'].startswith('8718|2026')))
