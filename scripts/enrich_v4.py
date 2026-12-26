#!/usr/bin/env python3
"""Build independent biography/history index from the original base and two documented snapshots."""
from pathlib import Path
from datetime import date
import csv, gzip, hashlib, json, collections, sys

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/tcc-scouting-data')
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else 'scout-sul-site/dist')
BASE, SAL, DC = [SRC / n for n in ('base.csv','salimt_profiles.csv','players.csv.gz')]
SOURCES = {
    'base': {'url':'https://github.com/Thomazrlima/tcc', 'snapshot':'2020–2025', 'sha256': hashlib.sha256(BASE.read_bytes()).hexdigest()},
    'salimt': {'url':'https://github.com/salimt/football-datasets/blob/62ca05786a63f65ebf1220eaa8de6a4ef29abf69/datalake/transfermarkt/player_profiles/player_profiles.csv','snapshot':'Publicado em 2025-10-18; data de coleta não demonstrada', 'sha256':hashlib.sha256(SAL.read_bytes()).hexdigest()},
    'dcaribou': {'url':'https://github.com/dcaribou/transfermarkt-datasets','snapshot':'Congelado em 2026-07-06', 'sha256':hashlib.sha256(DC.read_bytes()).hexdigest()}
}
def number(x):
    try:
        return int(float(x)) if x not in ('',None) else None
    except (ValueError, TypeError): return None
def dob(x):
    try:
        d=date.fromisoformat(x[:10]); return d.isoformat() if date(1920,1,1) <= d <= date(2026,12,26) else None
    except (ValueError, TypeError): return None
def height(x):
    try:
        v=float(x)
        if 1.2 <= v <= 2.4: v*=100
        return round(v) if 120 <= v <= 240 else None
    except (ValueError, TypeError): return None
def cleaned(x):
    if not x or str(x).strip().lower() in ('n/a','-','none','nan','null'): return None
    return str(x).strip()
def foot(x):
    x=cleaned(x)
    return x.lower() if x and x.lower() in ('right','left','both') else None

with BASE.open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
ids={r['transfermarkt_id'] for r in rows}
with SAL.open(encoding='utf-8-sig') as f:
    sal={r['player_id']:r for r in csv.DictReader(f) if r['player_id'] in ids}
with gzip.open(DC,'rt',encoding='utf-8') as f:
    dc={r['player_id']:r for r in csv.DictReader(f) if r['player_id'] in ids}

weight_file=OUT/'weights_wikidata.json'
weight_data=json.loads(weight_file.read_text(encoding='utf-8')) if weight_file.exists() else None
if weight_data:
    SOURCES['wikidata']={'url':'https://query.wikidata.org/','snapshot':weight_data['manifest']['retrievedAt'],'license':'CC0 structured data','sha256':hashlib.sha256(weight_file.read_bytes()).hexdigest(),'properties':weight_data['manifest']['properties']}
bio={}
conflicts=collections.Counter()
for r in sorted(rows,key=lambda r:(r['temporada'],r['liga_codigo'])):
    ident=r['transfermarkt_id']; b=bio.setdefault(ident,{'id':ident,'name':r['jogador'],'history':[]})
    b['name']=r['jogador']
    b['history'].append({
        'season':number(r['temporada']), 'league':r['liga_codigo'], 'leagueName':r['liga'],
        'clubs':r['clubes_ids'].split('|') if r['clubes_ids'] else [], 'club':r['clubes'],
        'macro':r['posicao'], 'age':number(r['idade_na_data_referencia']),
        'games':number(r['jogos']), 'starts':number(r['titularidades']), 'minutes':number(r['minutos']),
        'goals':number(r['gols']), 'assists':number(r['assistencias']), 'yellows':number(r['amarelos']),
        'secondYellows':number(r['segundos_amarelos']), 'reds':number(r['vermelhos_diretos']),
        'value':number(r['valor_mercado_eur']), 'valuationDate':r['data_avaliacao'] or None,
        'referenceDate':r['data_referencia'] or None, 'days':number(r['defasagem_avaliacao_dias']),
        'valid':number(r['desvio_minutos_clube'])==0, 'valuationSource':r['fonte_avaliacao'],
        'scope':'Liga–temporada; totais de clubes combinados quando múltiplos'
    })
for ident, b in bio.items():
    s, d = sal.get(ident,{}), dc.get(ident,{})
    provenance={}; alternatives={}
    def choose(key,sourcevals):
        values=[(src,val) for src,val in sourcevals if val is not None]
        b[key]=values[0][1] if values else None
        provenance[key]=values[0][0] if values else None
        if len(values)>1 and values[0][1]!=values[1][1]:
            alternatives[key]={src:val for src,val in values}
            conflicts[key]+=1
    choose('dateOfBirth',[('dcaribou',dob(d.get('date_of_birth'))),('salimt',dob(s.get('date_of_birth')))])
    choose('height',[('dcaribou',height(d.get('height_in_cm'))),('salimt',height(s.get('height')))])
    choose('foot',[('dcaribou',foot(d.get('foot'))),('salimt',foot(s.get('foot')))])
    choose('countryOfBirth',[('dcaribou',cleaned(d.get('country_of_birth'))),('salimt',cleaned(s.get('country_of_birth')))])
    choose('nationality',[('salimt',cleaned(s.get('citizenship'))),('dcaribou',cleaned(d.get('country_of_citizenship')))])
    choose('photo',[('salimt',cleaned(s.get('player_image_url'))),('dcaribou',cleaned(d.get('image_url')))])
    weight=(weight_data['players'].get(ident) if weight_data else None)
    b['weight']=weight['kg'] if weight else None
    b['weightDate']=weight['date'] if weight else None
    b['weightSourceUrl']=weight['url'] if weight else None
    provenance['weight']='wikidata' if weight else None
    b['fieldsSource']=provenance
    b['conflicts']=alternatives
    b['profile2025']=cleaned(s.get('position'))
    b['profile2026']=cleaned(d.get('sub_position'))
    b['snapshot2025']={'club':cleaned(s.get('current_club_name')), 'clubId':cleaned(s.get('current_club_id')), 'joined':cleaned(s.get('joined')), 'contractExpires':cleaned(s.get('contract_expires'))}
    b['snapshot2026']={'club':cleaned(d.get('current_club_name')), 'clubId':cleaned(d.get('current_club_id')), 'contractExpires':cleaned(d.get('contract_expiration_date'))}
    b['url']='https://www.transfermarkt.com/spieler/profil/spieler/'+ident
    b['history'].sort(key=lambda r:(-r['season'],r['league']))
coverage={k:sum(b.get(k) is not None for b in bio.values()) for k in ['dateOfBirth','height','weight','foot','countryOfBirth','nationality','photo']}
result={'manifest':{'count':len(bio),'historyRows':len(rows),'coverage':coverage,
    'matched':{'salimt':len(sal),'dcaribou':len(dc)},'conflicts':dict(conflicts),'sources':SOURCES,
    'notes':['Campos biográficos são metadados de identidade e não novas variáveis de ranking.', 'Dcaribou preferido para DOB/altura/pé, Salimt para cidadania e foto. Divergências preservadas.', 'Peso ausente nas duas fontes primárias. Declarações Wikidata reconciliadas por ID exato e unidade kg quando disponíveis; data pode ser desconhecida. null não significa zero.', 'Histórico inclui participações elegíveis observadas (não carreira completa). Totais jogador–liga–temporada, nunca atribuir a um clube se múltiplos.', 'Clube e contrato são de suas respectivas fotografias cadastrais; não afirmar atualidade.', 'Perfil, DOB e nacionalidade sem evidência são apresentados como não disponíveis.']},'players':bio}
temp=OUT/'biographies.json.tmp'
temp.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
temp.replace(OUT/'biographies.json')
print(json.dumps(result['manifest'],ensure_ascii=False,indent=2))
