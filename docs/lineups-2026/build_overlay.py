"""Join independently observed lineup formations to the 40 CBF XIs.
Only match-specific facts, not season position or market evidence.
"""
import json,re,unicodedata,pathlib,datetime
P=pathlib.Path(__file__).resolve().parent
root=P.parents[1]
data=json.load(open(P/'source-match-evidence.json'))
idx=json.load(open(root/'dist/historical-roster-index.json'))
clubids={'Sport Recife':'8718','Goiás':'3197','Cruzeiro':'609','Internacional':'6600','Santos':'221','Botafogo':'537','Grêmio':'210','Mirassol':'3876','RB Bragantino':'8793','Fluminense':'2462','Bahia':'10010','Atlético-MG':'330','Flamengo':'614','Chapecoense':'17776','Remo':'10997','Corinthians':'199','Athletico Paranaense':'679','São Paulo':'585','Juventude':'10492','Botafogo SP':'9030','Fortaleza':'10870','Criciúma':'7178','Vasco da Gama':'978','Vitória':'2125','Novorizontino':'37474','Ponte Preta':'1134','Operário-PR':'27214','Londrina':'1693','Náutico':'2646','São Bernardo':'16439','Athletic Club MG':'64918','Atlético-GO':'15172','Cuiabá':'28022','Vila Nova':'5677','América-MG':'2863','Avaí':'2035','CRB':'11449','Ceará':'2029','Palmeiras':'1023','Coritiba':'776'}
# Published lineup order: goal, then each line right-to-left, from defensive to attacking.
shapes={
 '4-2-3-1':['GOL','LD','ZD','ZE','LE','VOL-D','VOL-E','PD','MEI','PE','CA'],
 '4-4-1-1':['GOL','LD','ZD','ZE','LE','MD','MC-D','MC-E','ME','SA','CA'],
 '4-4-2':['GOL','LD','ZD','ZE','LE','MD','MC-D','MC-E','ME','CA-D','CA-E'],
 '4-1-4-1':['GOL','LD','ZD','ZE','LE','VOL','MD','MC-D','MC-E','ME','CA'],
 '4-3-3':['GOL','LD','ZD','ZE','LE','MC-D','VOL','MC-E','PD','CA','PE'],
 '3-4-3':['GOL','ZD','ZC','ZE','ALA-D','MC-D','MC-E','ALA-E','PD','CA','PE'],
 '3-4-2-1':['GOL','ZD','ZC','ZE','ALA-D','MC-D','MC-E','ALA-E','MEI-D','MEI-E','CA'],
 '5-4-1':['GOL','LD','ZD','ZC','ZE','LE','MD','MC-D','MC-E','ME','CA'],
}
# Name aliases reviewed against same club, date, starting number and unique XI,
# source truncation or common football name spelling.
aliases={('9030',31),('3197',5),('330',40),('614',21),('2125',98),('37474',3),('1134',7),('16439',90),('16439',36),('16439',16),('16439',30),('64918',20),('15172',7),('11449',10),('11449',97),('2029',40)}
def norm(x):
 return set(re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFKD',x).encode('ascii','ignore').decode().lower()).split())
overlay={};audit=[]
for x in data:
 m=re.search(r'(November|December) (\d{1,2}), (\d{1,2}):(\d\d) (AM|PM) UTC',x['date'])
 assert m,x['date'];month={'November':11,'December':12}[m[1]];hour=int(m[3])%12+(12 if m[5]=='PM' else 0)
 local=(datetime.datetime(2026,month,int(m[2]),hour,int(m[4]))-datetime.timedelta(hours=3)).date().isoformat()
 for t in x['teams']:
  cid=clubids[t['club']]; k=next(k for k in idx['lineups'] if k.startswith(cid+'|2026|')); original=idx['lineups'][k]
  if original['date']!=local:continue
  assert len(t['groups'])==len(t['shape'].split('-'))+1
  assert [len(g) for g in t['groups']]==[1]+list(map(int,t['shape'].split('-')))
  ps=[p for g in t['groups'] for p in g];by_num={p['number']:p for p in original['players']}
  assert len(ps)==11 and len(by_num)==11
  entries=[]
  for s,p in zip(shapes[t['shape']],ps):
   jersey=p['number'];orig=44 if cid=='9030' and jersey==4 and p['name']=='Vilar' else jersey
   q=by_num[orig]
   exact=bool(norm(p['name'])&norm(q['name']))
   if not exact and (cid,jersey) not in aliases: raise ValueError((cid,p,q))
   if not exact or orig!=jersey:audit.append({'key':k,'number':jersey,'sourceNumber':orig,'sourceName':q['name'],'displayName':p['name'],'method':'reviewed alias' if orig==jersey else 'CBF web explicit shirt 4, duplicate parser number 44, same Vilar'})
   entries.append({'sourcePlayerId':q['sourcePlayerId'],'number':jersey,'displayName':p['name'],'slot':s})
  assert len({p['sourcePlayerId'] for p in entries})==11
  assert k not in overlay
  overlay[k]={'date':local,'gameId':original['gameId'],'formation':t['shape'],'source':'CBF + FotMob (observed match formation)','sourceUrl':x['url'],'players':entries}
assert len(overlay)==40,len(overlay)
out={'schemaVersion':1,'scope':'2026, Brasileirão A/B: one observed starting XI per club, not season role, not current 2027 roster','sourceAttribution':'CBF/BrazilianFootball/Data; match-specific formation and name/number evidence from FotMob public match pages, accessed 26/12/2026','lineups':overlay,'aliases':audit}
(root/'dist/lineup-positions-2026.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
print(len(overlay),'clubs,',sum(len(v['players']) for v in overlay.values()),'players,',len(audit),'reviewed aliases')
