"""Official CBF club list crest URLs mapped to CBF roster labels by name+state.
Match exact normal form first, then explicit aliases; unresolved/ambiguous left out."""
import json,urllib.request,re,html,unicodedata,urllib.parse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'dist/current-club-catalog-2026.json';x=json.loads(P.read_text())
def norm(n):return ' '.join(re.findall(r'[a-z0-9]+',unicodedata.normalize('NFKD',n).encode('ascii','ignore').decode().lower()))
def parts(name):
 m=re.split(r'\s+(?:/|-)\s+([A-Za-z]{2})\s*$',name)
 return (norm(m[0]),m[1].upper()) if len(m)>=3 else (norm(name),'')
def simplified(n):
 tokens=[t for t in n.split() if t not in {'saf','fc','f','c','e','clube','futebol','esporte','esportivo','sport','club','de','das','do','da','regatas'}]
 return ' '.join(tokens)
manual={'abecat':'agro esporte saf','rio branco':'rio branco a c saf','uniao de rondonopolis':'uniao','barra':'barra futebol clube','botafogo pb':'botafogo pb saf','volta redonda':'voltaco','atletico':'fc atletico cearense','brasil':'gremio esportivo brasil saf','democrata':'ec democrata','real noroeste':'real noroeste capixaba f c','sampaio':'sampaio rr','sampaio correa':'sampaio correa','guarany':'guarany fc','ivinh ema':'ivinhema futebol clube','maringa':'maringa fc saf','america f c':'america saf'}
audit=[];allmatches=0
for lg,slug in [('BRA3','serie-c'),('BRA4','serie-d')]:
 u=f'https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/{slug}/2026'
 req=urllib.request.Request(u,headers={'User-Agent':'Halftime academic metadata'})
 with urllib.request.urlopen(req,timeout=18) as r:d=r.read().decode()
 cards=[]
 for m in re.finditer(r'<a[^>]+href="(/futebol-brasileiro/times/campeonato-brasileiro/'+slug+r'/2026/(\d+))"[^>]*>(.*?)</a>',d,re.S):
  raw=m.group(3);st=re.search(r'<strong>(.*?)</strong>',raw,re.S);img=re.search(r'<img[^>]+\bsrc="([^"]+)"',raw,re.S)
  if not st or not img:continue
  name=html.unescape(re.sub('<[^>]*>','',st.group(1))).strip();src=html.unescape(img.group(1));logo=urllib.parse.parse_qs(urllib.parse.urlparse(src).query).get('url',[None])[0]
  if not logo or not logo.startswith('https://conteudo.cbf.com.br/clubes/'):continue
  cards.append({'name':name,'cbfId':m.group(2),'logo':logo,'url':'https://www.cbf.com.br'+m.group(1)})
 print(lg,'official cards',len(cards),flush=True)
 for id,c in x['clubs'].items():
  if c['league']!=lg:continue
  n,state=parts(c['sourceName']);cand=[z for z in cards if parts(z['name'])==(n,state)];method='name/state exact'
  if len(cand)!=1:
   cand=[z for z in cards if parts(z['name'])[1]==state and simplified(parts(z['name'])[0])==simplified(n)];method='normalized name/state unique'
  if len(cand)!=1:
   alias=manual.get(n);cand=[z for z in cards if parts(z['name'])==(norm(alias or ''),state)];method='reviewed alias/state'
  if len(cand)==1:
   z=cand[0];local=ROOT/'dist/assets/cbf-crests'/f"{z['cbfId']}.png";c.update(logo='./assets/cbf-crests/'+local.name if local.exists() else z['logo'],logoOriginal=z['logo'],logoSource=z['url'],cbfClubId=z['cbfId']);audit.append({'club':id,'rosterName':c['sourceName'],**z,'method':method});allmatches+=1
  else:audit.append({'club':id,'rosterName':c['sourceName'],'candidates':[z['name']for z in cand],'unmatched':True,'stateCandidates':[z['name']for z in cards if parts(z['name'])[1]==state]})
P.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n')
(ROOT/'docs/cbf-club-crests-2026.json').write_text(json.dumps({'matches':allmatches,'total':len(audit),'rows':audit},ensure_ascii=False,indent=2)+'\n')
print('matched',allmatches,'/',len(audit),flush=True)
for a in audit:
 if a.get('unmatched'):print(a['rosterName'],a['stateCandidates'],flush=True)
