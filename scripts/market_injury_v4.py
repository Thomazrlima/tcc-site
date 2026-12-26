#!/usr/bin/env python3
"""Public sporting absence history and dated market observations; no health prognosis."""
from pathlib import Path
from datetime import date
import csv,gzip,json,hashlib,collections,sys
src=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/tcc-scouting-data')
out=Path(sys.argv[2] if len(sys.argv)>2 else 'scout-sul-site/dist')
base=src/'base.csv';market_file=src/'player_valuations.csv.gz';injury_file=src/'salimt_injuries.csv'
def num(x):
    try:
        n=float(str(x).replace(' days','').strip());return int(n) if n>=0 else None
    except (TypeError,ValueError):return None
def dt(x):
    try:return date.fromisoformat(x[:10]).isoformat()
    except (TypeError,ValueError):return None
def clean(s):return s.strip() if s and s.strip().lower() not in ('unknown','n/a','none','-','nan') else None
def sha(f):
    h=hashlib.sha256()
    with f.open('rb') as s:
        while t:=s.read(1024*1024):h.update(t)
    return h.hexdigest()
with base.open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
ids={r['transfermarkt_id'] for r in rows}
players={i:{'market':[],'latestObserved':None,'injuries':[],'injuryCoverage':'unknown'} for i in ids}
points=collections.defaultdict(dict)
def add_market(i,d,v,source,club_id=None):
    if not d or d<'2020-01-01' or v is None or v<=0:return
    k=(d,v)
    m=points[i].get(k)
    if m:
        if source not in m['sources']:m['sources'].append(source)
        if source=='dcaribou':m.update(source=source,clubId=club_id)
    else:points[i][k]={'date':d,'value':v,'source':source,'clubId':club_id,'sources':[source]}
for r in rows:
    add_market(r['transfermarkt_id'],dt(r['data_avaliacao']),num(r['valor_mercado_eur']),'base')
dcaribou_ids=set();latest_provider=None
with gzip.open(market_file,'rt',encoding='utf-8') as f:
    for r in csv.DictReader(f):
        i=r['player_id']
        if i not in ids:continue
        d=dt(r['date']);v=num(r['market_value_in_eur'])
        if d and d>='2020-01-01' and v and v>0:
            dcaribou_ids.add(i);latest_provider=max(latest_provider or d,d)
            add_market(i,d,v,'dcaribou',clean(r['current_club_id']))
same_day_conflicts=0
for i,m in points.items():
    days=collections.defaultdict(list)
    for p in m.values():days[p['date']].append(p)
    for d,ps in days.items():
        if len(ps)>1:
            same_day_conflicts+=1
            for p in ps:p['conflict']=True
    ps=sorted(m.values(),key=lambda p:(p['date'],p['source']=='dcaribou',p['value']))
    players[i]['market']=ps
    players[i]['latestObserved']=dict(ps[-1])
    if ps[-1].get('conflict'):
        players[i]['latestObserved']['alternatives']=days[ps[-1]['date']]
injury_keys=set();discard=0
with injury_file.open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        i=r['player_id']
        if i not in ids:continue
        start,end=dt(r['from_date']),dt(r['end_date'])
        if not start or start>'2025-10-18':discard+=1;continue
        a={'season':clean(r['season_name']), 'reason':r['injury_reason'].strip() or 'Not specified',
           'from':start,'to':end,'daysMissed':num(r['days_missed']),'gamesMissed':num(r['games_missed']),'source':'salimt'}
        if end and end<start:a['dateConflict']=True
        k=(i,a['season'],a['reason'],start,end,a['daysMissed'],a['gamesMissed'])
        if k in injury_keys:continue
        injury_keys.add(k)
        players[i]['injuries'].append(a)
        players[i]['injuryCoverage']='reported'
for p in players.values():p['injuries'].sort(key=lambda r:r['from'],reverse=True)
market_count=sum(len(x['market']) for x in players.values()); inj_count=sum(len(x['injuries']) for x in players.values())
latest_inj=max((x['from'] for p in players.values() for x in p['injuries']),default=None)
manifest={
 'totalPlayers':len(players),'marketPlayers':sum(bool(p['market']) for p in players.values()),'marketObservations':market_count,
 'dcaribouMarketPlayers':len(dcaribou_ids),'latestMarketDate':max(p['latestObserved']['date'] for p in players.values() if p['latestObserved']),
 'latestDcaribouMarketDate':latest_provider,'playersWith2026Market':sum(bool(p['latestObserved'] and p['latestObserved']['date']>='2026-01-01') for p in players.values()),
 'sameDayValueConflicts':same_day_conflicts,'playersWithInjuryReports':sum(p['injuryCoverage']=='reported' for p in players.values()),'injuryReports':inj_count,'latestInjuryStartDate':latest_inj,'invalidInjuryStartDiscarded':discard,
 'sources':{'base':{'url':'https://github.com/Thomazrlima/tcc','scope':'2020–2025 base research valuation dates','sha256':sha(base)},
   'dcaribou':{'url':'https://github.com/dcaribou/transfermarkt-datasets','snapshot':'2026-07-06 frozen; actual date per observation','sha256':sha(market_file)},
   'salimt':{'url':'https://github.com/salimt/football-datasets/blob/62ca05786a63f65ebf1220eaa8de6a4ef29abf69/datalake/transfermarkt/player_injuries/player_injuries.csv','snapshot':'2025-10-18 publication; collection date not established','sha256':sha(injury_file)}},
 'notes':['Observações financeiras desde 2020; maior data existente por atleta é apenas última observação disponível, não valor atual de mercado nem preço de transferência.',
          'Fontes combinadas somente por ID Transfermarkt. Datas conflitantes permanecem sinalizadas; fonte Dcaribou priorizada na mesma data apenas para apresentação.',
          'Dados de lesão/afastamento são registros esportivos públicos reportados; categorias incluem repouso, forma física e doença. Não são dados clínicos nem prognóstico, nem alimentam ranking.',
          'Ausência de registros significa cobertura desconhecida, não histórico sem lesões. Datas finais ausentes e jogos não reportados permanecem null.',
          'Estimativa de modelo 2025 não é previsão de valor futuro; não comparar diretamente com observação posterior sem explicitar as datas e natureza descritiva.']
}
data={'manifest':manifest,'players':players}
dest=out/'market_injury.json'
tmp=out/'market_injury.json.tmp'
tmp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
tmp.replace(dest)
print(json.dumps(manifest,ensure_ascii=False,indent=2))
