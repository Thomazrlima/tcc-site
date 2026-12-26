#!/usr/bin/env python3
"""Extract the most recent complete, sourced 2025 starting XI per club from Dcaribou."""
from pathlib import Path
import collections,csv,gzip,json,sys,hashlib
src=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/tcc-scouting-data')
out=Path(sys.argv[2] if len(sys.argv)>2 else 'scout-sul-site/dist')
games_file=src/'games.csv.gz'; lineups_file=src/'game_lineups.csv.gz'
mapping={'BRA1':'BRA1','BRA2':'BRA2','ARG1':'ARG','AR1N':'ARG','ARGC':'ARG','CDLP':'ARG','CLPD':'CLPD','TDeA':'PER1','TDeC':'PER1'}
games={}
matches=collections.defaultdict(list)
coverage=collections.defaultdict(list)
with gzip.open(games_file,'rt',encoding='utf-8') as f:
    for row in csv.DictReader(f):
        if not row['date'].startswith('2025-') or row['competition_id'] not in mapping: continue
        if not row['home_club_goals'].isdigit() or not row['away_club_goals'].isdigit(): continue
        games[row['game_id']]=row
        coverage[mapping[row['competition_id']]].append(row['date'])
        for side,other in [('home','away'),('away','home')]:
            club=row[side+'_club_id']
            matches[club].append({'gameId':row['game_id'],'date':row['date'],'league':mapping[row['competition_id']],
              'competitionId':row['competition_id'],'providerSeason':row['season'],'clubId':club,'club':row[side+'_club_name'],
              'opponentId':row[other+'_club_id'],'opponent':row[other+'_club_name'],'home':side=='home',
              'score':[int(row[side+'_club_goals']),int(row[other+'_club_goals'])],
              'formation':row[side+'_club_formation'] or None,'url':row['url']})
lineups=collections.defaultdict(dict); duplicate_rows=0
with gzip.open(lineups_file,'rt',encoding='utf-8') as f:
    for row in csv.DictReader(f):
        if row['game_id'] not in games or row['type']!='starting_lineup':continue
        key=(row['game_id'],row['club_id'])
        if row['player_id'] in lineups[key]:
            duplicate_rows+=1; continue
        lineups[key][row['player_id']]={'id':row['player_id'],'name':row['player_name'],
          'position':row['position'] if row['position'] not in ('','Unknown') else None,
          'number':int(row['number']) if row['number'].isdigit() else None,
          'captain':row['team_captain']=='1'}
result={}
for club, ms in matches.items():
    ms.sort(key=lambda m:(m['date'],int(m['gameId'])),reverse=True)
    for m in ms:
        players=list(lineups[(m['gameId'],club)].values())
        if len(players)!=11: continue
        # Do not derive formation coordinates or positions. Only source explicit formation and position.
        m['players']=players
        m['latestObservedMatchDate']=ms[0]['date']
        m['latestObservedMatchIsComplete']=m['gameId']==ms[0]['gameId']
        m['completeXI']=True
        m['actualGoalkeeperCount']=sum(p['position']=='Goalkeeper' for p in players)
        result[club]=m
        break
manifest={'snapshot':'Dcaribou congelado 2026-07-06; jogos com data civil 2025 (campo season não usado como filtro)',
          'source':'https://github.com/dcaribou/transfermarkt-datasets',
          'gameCountByLeague':{k:{'games':len(v),'firstDate':min(v),'lastDate':max(v)} for k,v in coverage.items()},
          'clubCount':len(result),'clubsWithCompleteLatestObserved':sum(x['latestObservedMatchIsComplete'] for x in result.values()),
          'clubCountWithRecordedGK':sum(x['actualGoalkeeperCount']==1 for x in result.values()),
          'clubCountWithFormation':sum(x['formation'] is not None for x in result.values()),
          'duplicateRowsDeduplicated':duplicate_rows,
          'sha256':{'games.csv.gz':hashlib.sha256(games_file.read_bytes()).hexdigest(),'game_lineups.csv.gz':hashlib.sha256(lineups_file.read_bytes()).hexdigest()},
          'notes':['Somente última escalação inicial completa disponível na fonte, não necessariamente última partida do campeonato.', 'Argentina 2025 termina em maio nesta fonte, não representa temporada completa.', 'As 11 posições e números vêm da fonte; null não deve virar coordenada/posição inferida.', 'Goleiros são mantidos mesmo ausentes do TCC.']}
(out/'lineups.json').write_text(json.dumps({'manifest':manifest,'clubs':result},ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print(json.dumps(manifest,ensure_ascii=False,indent=2))
