#!/usr/bin/env python3
"""Scouting coverage for on-field goalkeepers from Dcaribou match appearances.
Downloads only public compressed datasets, streaming and retaining filtered records.
No model estimate or saves fabricated.
"""
import csv,gzip,json,urllib.request,io,hashlib,collections,sys
from pathlib import Path
from datetime import date
SRC=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/tcc-scouting-data')
OUT=Path(sys.argv[2] if len(sys.argv)>2 else '/tmp/scout-goalkeepers.json')
URL='https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/'
mapping={'BRA1':'BRA1','BRA2':'BRA2','ARG1':'ARG','AR1N':'ARG','ARGC':'ARG','CDLP':'ARG','CLPD':'CLPD','TDeA':'PER1','TDeC':'PER1'}
hashes={}
class HashReader:
    def __init__(self, f): self.f=f;self.h=hashlib.sha256()
    def read(self,n=-1):
        data=self.f.read(n);self.h.update(data);return data
def records(filename):
    local=SRC/filename
    if local.exists(): raw=local.open('rb')
    else:
        req=urllib.request.Request(URL+filename,headers={'User-Agent':'ScoutSulAcademicResearch/1.0'})
        raw=urllib.request.urlopen(req,timeout=90)
    reader=HashReader(raw)
    try:
        with gzip.GzipFile(fileobj=reader) as z:
            with io.TextIOWrapper(z,encoding='utf-8') as f:
                yield from csv.DictReader(f)
        hashes[filename]=reader.h.hexdigest()
    finally:raw.close()
def int_or_none(v):
    try:return int(float(v))
    except (ValueError,TypeError):return None
def clean(v):return v.strip() if v and v.strip().lower() not in ('n/a','unknown','none','-') else None

games={}; by_league=collections.defaultdict(list)
for r in records('games.csv.gz'):
    if not r['date'].startswith('2025-') or r['competition_id'] not in mapping:continue
    hg,ag=int_or_none(r['home_club_goals']),int_or_none(r['away_club_goals'])
    if hg is None or ag is None: continue
    league=mapping[r['competition_id']]
    games[r['game_id']]={'date':r['date'],'league':league,'competition':r['competition_id'],'home':r['home_club_id'],'away':r['away_club_id'],'homeName':r['home_club_name'],'awayName':r['away_club_name'],'homeGoals':hg,'awayGoals':ag,'url':r['url']}
    by_league[league].append(r['date'])
print('games',len(games),{k:(len(v),min(v),max(v)) for k,v in by_league.items()},flush=True)
profiles={}
for r in records('players.csv.gz'):
    if r.get('position')=='Goalkeeper' or r.get('sub_position')=='Goalkeeper':profiles[r['player_id']]=r
print('registered goalkeeper profiles',len(profiles),flush=True)
# Actual position from recorded game lineups; store all known lineup roles to identify conflicts with a profile.
lineups={}
lineup_names={}
lineup_match_count=collections.defaultdict(set)
for r in records('game_lineups.csv.gz'):
    if r['game_id'] not in games:continue
    key=(r['game_id'],r['club_id'],r['player_id'])
    role=clean(r['position'])
    lineup_names[key]=r['player_name']
    if key in lineups:
        old=lineups[key]
        if old!=(role,r['type']):lineups[key]=(None,None)
    else:lineups[key]=(role,r['type'])
    if role=='Goalkeeper':lineup_match_count[games[r['game_id']]['league']].add(r['game_id'])
print('lineups filtered',len(lineups),'keeper positions observed',sum(v[0]=='Goalkeeper' for v in lineups.values()),flush=True)
# Appearances table was tested and contains no matching goalkeeper appearances for these 2025 match IDs.
# Expose only observed starting XIs; games is therefore observed starts, not all appearances.
players={}; seen=set()
for (match_id,club,ident),(role,kind) in lineups.items():
    if role!='Goalkeeper' or kind!='starting_lineup':continue
    g=games[match_id]; key=(match_id,club,ident)
    if club not in (g['home'],g['away']) or key in seen:continue
    seen.add(key)
    k=(ident,g['league'])
    p=players.setdefault(k,{'id':ident,'name':clean(lineup_names.get(key)) or clean(profiles.get(ident,{}).get('name')) or 'Jogador '+ident,'league':g['league'],'clubIds':set(),'clubNames':{},'games':0,'minutes':None,'starts':0,'startKnownGames':0,'fullGames':0,'goalsConceded':None,'cleanSheets':None,'matchConfirmedGames':0,'registeredOnlyGames':0,'matchDates':[]})
    p['clubIds'].add(club);p['clubNames'][club]=g['homeName'] if club==g['home'] else g['awayName']
    p['games']+=1;p['starts']+=1;p['startKnownGames']+=1;p['matchConfirmedGames']+=1;p['matchDates'].append(g['date'])
print('confirmed GK starts',sum(p['starts'] for p in players.values()),'keeper league rows',len(players),flush=True)
# preserve the small observed subset for replay (full downloaded datasets not retained)
Path('/tmp/scout-gk-observed-starts.json').write_text(json.dumps({'hashes':hashes,'players':[dict(x,clubIds=sorted(x['clubIds'])) for x in players.values()],'coverage':{k:len(v) for k,v in lineup_match_count.items()}},ensure_ascii=False),encoding='utf-8')

# Market as of original reference date and separate latest dated value.
ids={ident for ident,league in players}
market=collections.defaultdict(list)
for r in records('player_valuations.csv.gz'):
    if r['player_id'] not in ids:continue
    v=int_or_none(r['market_value_in_eur'])
    if v and v>0 and r['date'][:10]>='2020-01-01':
        market[r['player_id']].append({'value':v,'date':r['date'][:10],'clubId':clean(r['current_club_id'])})
result=[]
refdate=date(2025,12,31)
for (ident,league), p in players.items():
    profile=profiles.get(ident,{})
    dob=clean(profile.get('date_of_birth'));age=None
    if dob:
        dob=dob[:10]
        try:
            d=date.fromisoformat(dob);age=refdate.year-d.year-((refdate.month,refdate.day)<(d.month,d.day))
        except ValueError:dob=None
    vals=sorted(market.get(ident,[]),key=lambda x:x['date'])
    historical=[x for x in vals if x['date']<='2025-12-31']
    observed=historical[-1] if historical else None
    latest=vals[-1] if vals else None
    p['season']=2025
    p['clubIds']=sorted(p['clubIds'])
    p['club']=' | '.join(p['clubNames'][i] for i in p['clubIds'])
    p['position']='Goalkeeper';p['role']='Goalkeeper';p['macro']='goleiro'
    p['source']='historical' if p['matchConfirmedGames']>0 else 'snapshot2026'
    p['roleCount']=p['matchConfirmedGames']
    p['startsRole']={'Goalkeeper':p['starts']} if p['startKnownGames'] else {}
    p['age']=age;p['dateOfBirth']=dob
    p['height']=int_or_none(profile.get('height_in_cm'))
    p['foot']=clean(profile.get('foot'));p['nationality']=clean(profile.get('country_of_citizenship'))
    p['photo']=clean(profile.get('image_url'))
    if not p['fullGames']:p['goalsConceded']=None;p['cleanSheets']=None
    p['goalsConcededPerFullGame']=round(p['goalsConceded']/p['fullGames'],3) if p['fullGames'] else None
    p['cleanSheetRate']=round(p['cleanSheets']/p['fullGames'],3) if p['fullGames'] else None
    p['starts']=p['starts'] if p['startKnownGames']==p['games'] else None
    p['saves']=None;p['savePct']=None
    p['goals']=None;p['assists']=None
    p['estimate']=None;p['scores']=None
    p['value']=observed['value'] if observed else None;p['valuationDate']=observed['date'] if observed else None
    p['referenceDate']='2025-12-31'
    p['days']=(refdate-date.fromisoformat(observed['date'])).days if observed else None
    p['latestObserved']=latest
    p['valid']=True;p['gamesAreObservedStarts']=True;p['firstDate']=min(p['matchDates']);p['lastDate']=max(p['matchDates'])
    p['url']='https://www.transfermarkt.com/spieler/profil/spieler/'+ident
    del p['matchDates'];del p['clubNames']
    result.append(p)
result.sort(key=lambda p:(p['league'],-(p['minutes'] or 0),-p['starts'],p['id']))
coverage={k:{'providerGames':len(by_league.get(k,[])), 'firstDate':min(by_league[k]) if by_league.get(k) else None,'lastDate':max(by_league[k]) if by_league.get(k) else None,'gamesWithRecordedKeeperPosition':len(lineup_match_count[k]),'keeperRecords':sum(p['league']==k for p in result),'confirmedFullKeeperGames':sum(p['fullGames'] for p in result if p['league']==k)} for k in ('ARG','BRA1','BRA2','CLPD','PER1')}
manifest={'sources':{'dcaribou':'https://github.com/dcaribou/transfermarkt-datasets','snapshot':'2026-07-06 (frozen)'},
'sha256':hashes,'season':2025,'calendarDateFilter':'2025-01-01 to 2025-12-31','coverage':coverage,'playerRecords':len(result),'uniquePlayers':len(ids),'valueAsOfPlayers':sum(p['value'] is not None for p in result),
'metricNotes':['Jogos exibidos são somente aparições como titular documentadas por escalação; total de jogos e minutos em campo não disponíveis. gamesAreObservedStarts=true. Não usar em ranking de minutos ou confundir com total de jogos.','Somente posição Goalkeeper em escalação inicial observada, não cadastro. Ausência de registro não significa que não jogou.','Titularidades contam os starting_lineup de posição Goalkeeper; sem afirmar total de temporada se houver partidas sem escalação.','Gols sofridos/clean sheets nulos: appearances não trouxe minutos associados aos IDs dos jogos 2025; não atribuir placar do time ao goleiro sem confirmar permanência integral.','Defesas, percentual de defesas e métricas de gols esperados não estão nas fontes, mantidos null.','Valor 2025 última observação até 31/12, e latestObserved separado; não é valor atual nem preço efetivo.','Sem índice ofensivo ou modelo financeiro de jogadores de linha.','Argentina termina em maio de 2025 na fonte, comparações são de recortes não uniformes. Outras ligas sem dados.']}
OUT.write_text(json.dumps({'manifest':manifest,'players':result},ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print(json.dumps(manifest,ensure_ascii=False,indent=2),flush=True)
