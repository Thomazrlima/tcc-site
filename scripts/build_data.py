"""Reproduces the 2025 scouting snapshot from the original CSV and frozen external data."""
import csv,gzip,json,sys,hashlib,statistics,collections
from pathlib import Path
from bisect import bisect_left,bisect_right
src=Path(sys.argv[1]); out=Path(sys.argv[2])
def rows(name):
 p=src/name
 with (gzip.open(p,'rt',encoding='utf8') if name.endswith('.gz') else open(p,encoding='utf-8-sig')) as f:
  yield from csv.DictReader(f)
def num(x):
 try:return float(x)
 except:return None
def integer(x):
 n=num(x);return int(n) if n is not None else None
base=list(rows('base.csv')); current=[r for r in base if r['temporada']=='2025']
keys={(r['transfermarkt_id'],r['liga_codigo']):r for r in current}
ids={k[0] for k in keys}
profiles={r['player_id']:r for r in rows('players.csv.gz') if r['player_id'] in ids}
phases={p:r['liga_codigo'] for r in current for p in r['fases_codigos'].replace(';','|').replace(',','|').split('|')}
# Explicit identifiers from original dataset phases.
phases.update({'BRA1':'BRA1','BRA2':'BRA2','ARG1':'ARG','AR1N':'ARG','ARGC':'ARG','CDLP':'ARG','CLPD':'CLPD','TDeA':'PER1','TDeC':'PER1'})
games={r['game_id']:(phases[r['competition_id']],r['date']) for r in rows('games.csv.gz') if r['competition_id'] in phases and r['date'].startswith('2025')}
counts=collections.defaultdict(collections.Counter); types=collections.Counter()
for r in rows('game_lineups.csv.gz'):
 g=games.get(r['game_id'])
 if not g: continue
 k=(r['player_id'],g[0]); b=keys.get(k)
 if not b or g[1]>b['data_referencia']:continue
 types[r['type']]+=1
 if r['type'] in ('starting_lineup','starting_lineups','starting','starter') and r['position'] and r['position']!='Unknown':
  counts[k][r['position']]+=1
print('lineup types',types,'covered records',len(counts))
pred={(r['transfermarkt_id'],r['liga_codigo']):r for r in rows('pred.csv')}
def clean(r):
 return all(num(r[x]) is not None for x in ('minutos','gols','assistencias','jogos','titularidades','valor_mercado_eur','defasagem_avaliacao_dias','desvio_minutos_clube')) and num(r['minutos'])>=0 and num(r['jogos'])>0 and 0<=num(r['titularidades'])<=num(r['jogos']) and num(r['desvio_minutos_clube'])==0 and num(r['valor_mercado_eur'])>0 and num(r['defasagem_avaliacao_dias'])>=0
groups=collections.defaultdict(list)
for r in current:
 if clean(r) and num(r['minutos'])>=600:
  groups[r['liga_codigo'],r['posicao']].append(r)
refs={}
def metric(r,mean):
 m=num(r['minutos'])/90
 return [(num(r['assistencias'])+5*mean[0])/(m+5),(num(r['gols'])+5*mean[1])/(m+5),num(r['titularidades'])/num(r['jogos'])]
for k,rs in groups.items():
 exposure=sum(num(r['minutos'])/90 for r in rs)
 mean=[sum(num(r[c]) for r in rs)/exposure for c in ('assistencias','gols')]
 vs=[metric(r,mean) for r in rs]
 refs[k]=(mean,[sorted(v[i] for v in vs) for i in range(3)],len(rs))
def percentile(xs,x):return round(100*(bisect_left(xs,x)+bisect_right(xs,x))/(2*len(xs)),2)
result=[]
for r in current:
 key=(r['transfermarkt_id'],r['liga_codigo']); p=profiles.get(key[0],{}); c=counts[key]; n=sum(c.values()); most=c.most_common(1)
 historical=bool(n>=5 and most[0][1]/n>=.6)
 # Strong dominant starter role, otherwise only the later profile as exploratory.
 role=most[0][0] if historical else p.get('sub_position') or ''
 origin='historical' if historical else ('snapshot' if role else 'unknown')
 ref=refs.get((key[1],r['posicao'])); valid=clean(r)
 scores=None
 if ref and ref[2]>=15 and valid and num(r['minutos'])>0:
  vals=metric(r,ref[0]);scores=[percentile(ref[1][i],v) for i,v in enumerate(vals)]
 a={ 'id':key[0],'name':r['jogador'],'league':key[1],'club':r['clubes'],'macro':r['posicao'],'role':role,'source':origin,
 'startsRole':dict(c),'roleCount':n,'roleShare':round(most[0][1]/n,3) if n else None,'registeredRole':p.get('sub_position') or None,
 'age':integer(r['idade_na_data_referencia']),'minutes':integer(r['minutos']),'games':integer(r['jogos']),'starts':integer(r['titularidades']),'goals':integer(r['gols']),'assists':integer(r['assistencias']),
 'value':integer(r['valor_mercado_eur']),'valuationDate':r['data_avaliacao'],'referenceDate':r['data_referencia'],'days':integer(r['defasagem_avaliacao_dias']),'valid':valid,'scores':scores,'peers':ref[2] if ref else 0,'estimate':num(pred.get(key,{}).get('floresta_com','')),'url':r['url_perfil']}
 result.append(a)
coverage={}
for league in sorted({r['league'] for r in result}):
 rs=[r for r in result if r['league']==league];coverage[league]={'records':len(rs),'historical':sum(r['source']=='historical' for r in rs),'snapshot':sum(r['source']=='snapshot' for r in rs),'unknown':sum(r['source']=='unknown' for r in rs),'games':sum(g[0]==league for g in games.values())}
manifest={'season':2025,'reference':'2025 — retrospective season-end data','profileSnapshot':'2026-07-06 (upstream dataset snapshot; not a historical position)','sources':{'base':'Thomazrlima/tcc@85a9fc033e237f5ce4a86aff971dc40379bdc44a','external':'https://github.com/dcaribou/transfermarkt-datasets','market':'https://www.transfermarkt.com/navigation/mwdefinition'},'sha256':{p.name:hashlib.file_digest(p.open('rb'),'sha256').hexdigest() for p in src.iterdir() if p.is_file() and p.name in ('base.csv','pred.csv','players.csv.gz','games.csv.gz','game_lineups.csv.gz')},'coverage':coverage,'records':len(result),'athletes':len({r['id'] for r in result}),'lineupTypes':dict(types)}
out.mkdir(parents=True,exist_ok=True)
(out/'data.json').write_text(json.dumps({'manifest':manifest,'players':result},ensure_ascii=False,separators=(',',':')))
(out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print(json.dumps(coverage,ensure_ascii=False));print('candidate examples',[(r['name'],r['value'],r['minutes'],r['age'],r['source'],r['scores']) for r in result if r['role']=='Left Winger' and r['value'] and r['value']<=300000 and r['minutes'] and r['minutes']>=600 and r['valid']])
