"""Fórmula do score 2026, reescrita a partir do artigo e conferida contra o motor (erro < 1e-9)."""
import collections, glob, json, math, os, re, subprocess, tempfile
from pathlib import Path

OPTA = dict(BRA1=84.6, ARG=83.4, MEX1=80.8, COL1=80.4, ECU1=80.3, CLPD=79, URU1=77.9, PER1=76.4, BOL1=75.7, BRA2=72.4)
GRUPOS = {
    'CF': {'finish': (3, ['goals', 'xg']), 'presence': (2, ['shotsOn', 'boxTouches']), 'create': (1.4, ['assists', 'xa', 'chances']), 'progress': (1, ['dribble', 'lineBreak']), 'link': (1.2, ['passes'])},
    'W': {'finish': (1.8, ['goals', 'xg']), 'create': (2.2, ['assists', 'xa', 'chances']), 'progress': (2.2, ['dribble', 'lineBreak', 'boxTouches']), 'link': (1.1, ['passes']), 'press': (1.2, ['recoveries', 'finalThirdRecoveries'])},
    'AM': {'create': (3, ['assists', 'xa', 'chances', 'bigChances']), 'progress': (2, ['dribble', 'lineBreak']), 'link': (1.8, ['passes']), 'finish': (1.6, ['goals', 'xg']), 'press': (1.1, ['recoveries', 'finalThirdRecoveries'])},
    'CM': {'link': (2.5, ['passes']), 'create': (2, ['assists', 'xa', 'chances']), 'switch': (1.4, ['longPasses']), 'progress': (1.6, ['lineBreak', 'dribble']), 'press': (2, ['recoveries', 'interceptions', 'tackles'])},
    'DM': {'press': (3, ['recoveries', 'interceptions', 'tackles']), 'link': (2.2, ['passes']), 'switch': (2, ['longPasses']), 'progress': (1.2, ['lineBreak']), 'boxDefense': (1.6, ['clearances'])},
    'CB': {'boxDefense': (3, ['interceptions', 'clearances']), 'press': (2.4, ['tackles', 'recoveries']), 'switch': (1.8, ['longPasses']), 'link': (1.8, ['passes', 'lineBreak'])},
    'FB': {'press': (2.4, ['tackles', 'recoveries', 'interceptions']), 'create': (2.2, ['chances', 'xa']), 'progress': (1.9, ['lineBreak', 'dribble']), 'link': (1.7, ['passes']), 'switch': (.8, ['longPasses'])},
    'GK': {'prevent': (6, ['goalsPrevented']), 'keepBuild': (2.5, ['passes', 'longPasses']), 'keepActivity': (1.5, ['claims', 'sweeper'])}}
FUNCAO = dict(CF='Centroavante', W='Ponta', AM='Meia ofensivo', CM='Meia central', DM='Volante', CB='Zagueiro', FB='Lateral', GK='Goleiro')
CADASTRO = {'Centre-Forward': 'CF', 'Right Winger': 'W', 'Left Winger': 'W', 'Right Midfield': 'W', 'Left Midfield': 'W', 'Attacking Midfield': 'AM', 'Central Midfield': 'CM', 'Defensive Midfield': 'DM', 'Centre-Back': 'CB', 'Left-Back': 'FB', 'Right-Back': 'FB', 'Goalkeeper': 'GK'}


def media(a): return sum(a) / len(a)
def num(x): return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def pesos(c, funcao, alvo):
    n, pct, g = alvo['needs'], c['detail']['roles'][funcao], GRUPOS[funcao]
    b = {d: w * (1 + 2 * n.get(d, 0)) for d, (w, _) in g.items()}; s = sum(b.values())
    w = {m: b[d] / s / len(ms) for d, (_, ms) in g.items() for m in ms}
    pol = (c.get('rolePolicies') or {}).get(funcao)
    if pol == 'CB80':
        dw = {k: 1 + 2 * n['press' if k in ('tackles', 'recoveries') else 'boxDefense'] for k in ('tackles', 'interceptions', 'recoveries', 'clearances')}
        aw = {k: 1 + 2 * n['switch' if k == 'longPasses' else 'link'] for k in ('passes', 'longPasses', 'lineBreak')}
        return {**{k: .8 * v / sum(dw.values()) for k, v in dw.items()}, **{k: .2 * v / sum(aw.values()) for k, v in aw.items()}}
    if pol in ('FB2', 'AM1', 'WMasked'):
        p = alvo['percentiles']; o = media([p['shotsOnTarget'], p['bigChances']]); k = media([p['possession'], p['passAccuracy']])
        dr = media([p['crosses'], p['longBalls']]); df = media([1 - p['possession'], p['tackles'], p['clearances']])
        eixos = {'FB2': [(['tackles', 'interceptions', 'recoveries'], (.2 + df) ** 2), (['xa', 'chances', 'dribble'], (.2 + k + .3 * dr) ** 2)],
                 'AM1': [(['passes', 'lineBreak'], .2 + k), (['chances', 'xa', 'assists'], 1.2 - o)],
                 'WMasked': [(['goals', 'xg'], 1 - .6 * o), (['dribble'], .9 - .6 * k), (['chances', 'xa', 'assists'], .4 + .6 * o)]}[pol]
        den = sum(v for _, v in eixos); mx = {m: .5 * v for m, v in w.items()}
        for ms, v in eixos:
            for m in ms: mx[m] = mx.get(m, 0) + .5 * v / den / len(ms)
        if sum(v for m, v in mx.items() if num(pct.get(m))) >= .7: return mx
        if pol == 'WMasked': return None
    return w


def nota(c, funcao, alvo, neutro=None, encolher=None, ajustar_pesos=None, goleiro_v177=False):
    """Encaixe em um destino. goleiro_v177 refaz a regra antiga; os outros opcionais só servem às simulações."""
    if funcao not in c['roles'] or funcao not in c['detail']['roles']: return None
    minimo = (300 if c.get('lowerExposure') else 450) if c.get('shortExposure') else 600 if c.get('provisional') else 900
    if c['minutes'] < minimo: return None
    pct = c['detail']['roles'][funcao]; w = pesos(c, funcao, alvo)
    if w is None: return None
    novo_gk = funcao == 'GK' and not goleiro_v177
    if novo_gk: w = {m: v for m, v in w.items() if m != 'longPasses'}; t = sum(w.values()); w = {m: v / t for m, v in w.items()}
    # Metade do peso de gols evitados vai para % de defesas; sem esse dado, gols evitados fica com o peso todo.
    if novo_gk and num(pct.get('savePct')): w['savePct'] = w['goalsPrevented'] = w['goalsPrevented'] / 2
    if ajustar_pesos: w = ajustar_pesos(w, funcao)
    cob = sum(v for m, v in w.items() if num(pct.get(m)))
    if cob < .7: return None
    linha = sum(v * pct[m] for m, v in w.items() if num(pct.get(m)))
    f = min(1, OPTA[c['phase'].split('-')[0]] / OPTA[alvo['league']])
    if novo_gk: medida = f * linha / cob
    else: medida = f * (linha + (50 * max(0, 1 - cob) if (c.get('neutralMissing') and funcao != 'GK' if neutro is None else neutro) else 0))
    enc = (c['minutes'] / (c['minutes'] + 1200) if c.get('shortExposure') else 1) if encolher is None else encolher(c['minutes'])
    return 50 * f + (medida - 50 * f) * enc


def por_funcao(c, alvos, **k):
    r = {}
    for funcao in c['roles']:
        ligas = collections.defaultdict(lambda: collections.defaultdict(list))
        for t in alvos:
            s = nota(c, funcao, t, **k)
            if s is not None: ligas[t['league']][t['id']].append(s)
        if len(ligas) >= 2: r[funcao] = media([media([media(x) for x in v.values()]) for v in ligas.values()])
    return r


def geral(c, alvos, **k):
    r = por_funcao(c, alvos, **k); return (media(list(r.values())) if r else None), r


def abrir_fontes(pasta):
    """Extrai, em pasta temporária, os arquivos da reprodução V104 guardados no repositório do TCC."""
    pasta = Path(pasta); tmp = Path(tempfile.mkdtemp(prefix='fontes-'))
    for nome, padrao in (('atletas', 'fontes-fotmob/current-ranking-snapshots.tar.gz.part*'), ('times', 'fontes-fotmob/fotmob-team-current-snapshots.tar.gz.part*'), ('codigo', 'reproducao-fotmob.tar.gz')):
        partes = sorted(glob.glob(str(pasta / padrao)))
        if not partes: raise SystemExit(f'Fonte ausente: {pasta / padrao}')
        (tmp / nome).mkdir(); dados = b''.join(Path(p).read_bytes() for p in partes)
        subprocess.run(['tar', 'xz', '-C', str(tmp / nome)], input=dados, check=True)
    return tmp


def alvos_do_laboratorio(tmp):
    """Os 242 recortes clube-fase usados na nota geral publicada (o site mostra 174 deles)."""
    campos = {'possession': ('possession_percentage_team', 'StatValue', 0), 'shotsOnTarget': ('ontarget_scoring_att_team', 'StatValue', 0), 'finishing': ('ontarget_scoring_att_team', 'SubStatValue', 0), 'passAccuracy': ('accurate_pass_team', 'SubStatValue', 0), 'bigChances': ('big_chance_team', 'StatValue', 1), 'longBalls': ('accurate_long_balls_team', 'StatValue', 0), 'crosses': ('accurate_cross_team', 'StatValue', 0), 'tackles': ('total_tackle_team', 'StatValue', 0), 'interceptions': ('interception_team', 'StatValue', 0), 'clearances': ('effective_clearance_team', 'StatValue', 0), 'highPress': ('poss_won_att_3rd_team', 'StatValue', 0), 'against': ('goals_conceded_team_match', 'StatValue', 0), 'xga': ('expected_goals_conceded_team', 'StatValue', 1)}
    arq = collections.defaultdict(dict)
    for f in (tmp / 'times').rglob('*.json'):
        if f.name == 'index.json': continue
        l = json.loads(f.read_text())['TopLists'][0]; arq[f.stem[:-len(l['StatName']) - 1]][l['StatName']] = {str(r['TeamId']): r for r in l['StatList']}
    fora = []
    for fase, st in sorted(arq.items()):
        base = st.get('goals_team_match', {}); linhas = []
        if len(base) < 8: continue
        for tid, b in base.items():
            n = b['MatchesPlayed']; raw = {}
            if n < 8: continue
            for m, (campo, v, total) in campos.items():
                a = st.get(campo, {}).get(tid)
                if a and a['MatchesPlayed'] == n and num(a.get(v)): raw[m] = a[v] / n if total else a[v]
            linhas.append(dict(phase=fase, league=fase.split('-')[0], id=tid, raw=raw))
        ks = [k for k in campos if k != 'xga']; sofrido = 'xga' if all('xga' in r['raw'] for r in linhas) else 'against'
        if sofrido == 'xga': ks.append('xga')
        ok = [r for r in linhas if all(k in r['raw'] for k in ks)]
        if len(ok) != len(base): continue
        for r in ok:
            p = {}
            for k in ks:
                v = [a['raw'][k] for a in ok]; x = r['raw'][k]; p[k] = (sum(s < x for s in v) + .5 * sum(s == x for s in v)) / len(v)
            o = media([p['shotsOnTarget'], p['bigChances']]); c = media([p['possession'], p['passAccuracy']]); e = p[sofrido]
            r['needs'] = dict(finish=media([1 - o, 1 - p['finishing']]), presence=o, create=1 - o, link=c, progress=1 - c, switch=p['longBalls'], press=media([1 - p['possession'], e, p['tackles'], p['interceptions']]), boxDefense=media([e, 1 - p['possession']]), prevent=e, keepBuild=media([c, p['longBalls']]), keepActivity=media([p['crosses'], p['longBalls']]))
            r['percentiles'] = p; fora.append(r)
    return fora
