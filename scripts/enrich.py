"""Enrich the frozen 2025 scouting snapshot, 2020–2025 team memberships and player history."""
import csv,gzip,sys,json,collections,hashlib,re
from pathlib import Path
src=Path(sys.argv[1]);dist=Path(sys.argv[2])
base=list(csv.DictReader(open(src/'base.csv',encoding='utf-8-sig')))
ids={r['transfermarkt_id'] for r in base};clubs={}
for r in base:
 for id,name in zip(r['clubes_ids'].split('|'),map(str.strip,r['clubes'].split('|'))):
  if id.isdigit():clubs[id]=name
def safeimg(s):return s if s and s.startswith('https://img.a.transfermarkt.technology/portrait/') else None
def role(s):return s.split(' - ',1)[-1] if ' - ' in s else ''
sals={};profiles={};snap=collections.defaultdict(list)
for r in csv.DictReader(open(src/'salimt_profiles.csv',encoding='utf-8-sig')):
 if r['player_id'] in ids:sals[r['player_id']]=r
with gzip.open(src/'players.csv.gz','rt') as f:
 for r in csv.DictReader(f):
  if r['player_id'] in ids:profiles[r['player_id']]=r
  if r['current_club_id'] in clubs and r['last_season'] in ('2025','2026'):
   snap[r['current_club_id']].append({'id':r['player_id'],'name':r['name'],'role':r['sub_position'],'photo':safeimg(r['image_url']),'value':int(r['market_value_in_eur']) if r['market_value_in_eur'].isdigit() else None,'lastSeason':r['last_season']})
data=json.loads((dist/'data.json').read_text());hist=collections.defaultdict(list);roster=collections.defaultdict(list)
def integer(s):
 try:return int(float(s))
 except:return None
for r in base:
 id=r['transfermarkt_id'];cids=r['clubes_ids'].split('|');h={'season':int(r['temporada']),'league':r['liga_codigo'],'clubs':cids,'club':r['clubes'],'goals':integer(r['gols']),'assists':integer(r['assistencias']),'games':integer(r['jogos']),'minutes':integer(r['minutos']),'value':integer(r['valor_mercado_eur']),'macro':r['posicao'],'age':integer(r['idade_na_data_referencia']),'valuationDate':r['data_avaliacao'],'valid':r['desvio_minutos_clube']=='0'}
 hist[id].append(h)
 for c in cids:
  if c in clubs:roster[c].append({'id':id,'season':h['season'],'league':h['league'],'name':r['jogador'],'macro':h['macro'],'goals':h['goals'],'assists':h['assists'],'minutes':h['minutes'],'value':h['value'],'multipleClubs':len(cids)>1,'valid':h['valid']})
bykey={(r['transfermarkt_id'],r['liga_codigo']):r for r in base if r['temporada']=='2025'}
for r in data['players']:
 id=r['id'];b=bykey[id,r['league']];s=sals.get(id,{});d=profiles.get(id,{})
 r['clubIds']=b['clubes_ids'].split('|');r['photo']=safeimg(s.get('player_image_url')) or safeimg(d.get('image_url'))
 r['foot']=s.get('foot') if s.get('foot') not in ('','N/A',None) else d.get('foot')
 r['height']=integer(d.get('height_in_cm','')) or (round(float(s['height'])*100) if s.get('height') and 0<float(s['height'])<3 else None)
 r['profile2025']=role(s.get('position','')) or None;r['profile2026']=d.get('sub_position') or None
 r['profileConflict']=bool(r['profile2025'] and r['profile2026'] and r['profile2025']!=r['profile2026'])
 # Keep historical evidence first. October 2025 published profile is closer to reference than July 2026 but NOT match evidence.
 if r['source']!='historical' and r['profile2025']:
  r['role']=r['profile2025'];r['source']='snapshot2025'
 elif r['source']=='snapshot':r['source']='snapshot2026'
 r['snapshotClub']=d.get('current_club_name') or None;r['snapshotClubId']=d.get('current_club_id') or None
 r['history']=sorted(hist[id],key=lambda x:(x['season'],x['league']))
# source records with photos available across club archive.
people={}
for id in ids:
 s=sals.get(id,{});d=profiles.get(id,{})
 people[id]={'photo':safeimg(s.get('player_image_url')) or safeimg(d.get('image_url')),'role2025':role(s.get('position','')) or None,'role2026':d.get('sub_position') or None}
coverage={}
for league in sorted({r['league'] for r in data['players']}):
 rs=[r for r in data['players'] if r['league']==league]
 coverage[league]={'records':len(rs),'historical':sum(r['source']=='historical' for r in rs),'snapshot2025':sum(r['source']=='snapshot2025' for r in rs),'snapshot2026':sum(r['source']=='snapshot2026' for r in rs),'unknown':sum(r['source']=='unknown' for r in rs),'photos':sum(bool(r['photo']) for r in rs),'conflict':sum(r['profileConflict'] for r in rs),'games':data['manifest']['coverage'][league]['games']}
m=data['manifest'];m['previousCoverage']=m['coverage'];m['coverage']=coverage;m['sources']['profiles2025']='https://github.com/salimt/football-datasets/blob/62ca05786a63f65ebf1220eaa8de6a4ef29abf69/datalake/transfermarkt/player_profiles/player_profiles.csv';m['profile2025Published']='2025-10-18 (commit publication; actual observation date not documented)';m['sha256']['salimt_profiles.csv']=hashlib.file_digest((src/'salimt_profiles.csv').open('rb'),'sha256').hexdigest();m['clubs']=len(clubs);m['memberships']=sum(len(x) for x in roster.values());m['latestSquadNote']='Dcaribou frozen 2026-07-06, membership snapshot may be incomplete and stale. Not a current roster.';m['images']='Public Transfermarkt image URLs keyed by player and club IDs; unavailable images use placeholders.'
data['manifest']=m
(dist/'data.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
(dist/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2))
sport={'date':'2026-12-15','source':'https://sportrecife.com.br/futebol/sport-se-reapresenta-e-inicia-trabalhos-visando-a-temporada-2027/','note':'Lista oficial de reapresentação e retornos previstos, não registro definitivo de elenco. Categorias tal como publicadas.','groups':{'Goleiros':['Thiago Couto','Brenno','Davi','Erick'],'Zagueiros':['Baraka','Patrick','Marcelo Ajul','Habraão'],'Laterais':['Augusto Pucci','Ítalo','Belmonte','Guilherme'],'Volantes':['Luciano','Fernando Sobral','Adriel'],'Meias':['Diego Hernández','Juan Alano'],'Extremos':['Jefinho','Fernandinho','Felype Gabriel'],'Centroavantes':['Arthur Maron','Neto Pessoa','Micael'],'Retorno previsto':['Chrystian Barletta','Felipinho','Kervin','Willian Oliveira','Gustavo Coutinho','Matheus Alexandre','Rodrigo Atencio']}}
(dist/'clubs.json').write_text(json.dumps({'clubs':clubs,'memberships':roster,'people':people,'snapshot':snap,'sportOfficial':sport},ensure_ascii=False,separators=(',',':')))
print('coverage',json.dumps(coverage,ensure_ascii=False));print('clubs',len(clubs),'memberships',m['memberships'],'photos',sum(bool(r['photo']) for r in data['players']),'snapshotclubs',len(snap),'snapshotplayers',sum(len(x) for x in snap.values()))
