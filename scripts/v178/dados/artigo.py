#!/usr/bin/env python3
"""Refaz os números do artigo que dependem da nota, antes e depois.  artigo.py ANTES.json DEPOIS.json"""
import itertools, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nota import *
A, B = (json.loads(Path(f).read_text()) for f in sys.argv[1:3])
CL = dict(Sport='8718', Flamengo='614', Boca='189')


def cenarios(X):
    """Mesma regra do script original (calibracao-v150/targeted-diversity.mjs)."""
    T = list(X['destinations'].values()); alvo = {n: next(i for i, t in enumerate(T) if str(t['clubId']) == c) for n, c in CL.items()}; r = []
    for teto in (300000, 3000000):
        rows = [x for x in X['rows'] if x['key'] and num(x['age']) and 18 <= x['age'] <= 35 and x['minutes'] >= 450 and 0 < ((x['market'] or {}).get('value') or 0) <= teto and not set(CL.values()) & set(map(str, x['clubIds'] or []))]
        for f in FUNCAO:
            ordem = {}
            for n, i in alvo.items():
                s = [(X['encaixes'][f"{x['key']}|{f}"][i], str(x['id'])) for x in rows if f in X['candidates'][x['key']]['roles']]; ordem[n] = list(dict.fromkeys(k for _, k in sorted([z for z in s if z[0] is not None], key=lambda z: (-z[0], z[1]))))
            for a, b in itertools.combinations(CL, 2):
                comum = set(ordem[a]) & set(ordem[b]); u, v = ([k for k in ordem[c] if k in comum][:10] for c in (a, b))
                if len(comum) >= 10: r.append((a, b, f, teto, len(set(u) & set(v)), u[0] == v[0], len(comum)))
    return r


saida = {}
for n, X in (('antes', A), ('depois', B)):
    r = cenarios(X); saida[n] = r
    print(n, 'cenários', len(r), 'interseção média', round(media([x[4] for x in r]), 4), 'mesmo primeiro', sum(x[5] for x in r), 'mesmos dez', sum(x[4] == 10 for x in r))
print('cenários que mudam', [(x[:5], y[4], x[5], y[5]) for x, y in zip(saida['antes'], saida['depois']) if x[4:6] != y[4:6]])
print('Sport x Flamengo, centroavante', [x for x in saida['depois'] if x[:3] == ('Sport', 'Flamengo', 'CF')])
for n, X in (('antes', A), ('depois', B)):
    v = [y for l in X['encaixes'].values() for y in l]; print(n, 'combinações', len(v), 'válidas', sum(y is not None for y in v), 'rejeitadas', sum(y is None for y in v))
    for nome in ('Agustín Módica', 'Khellven', 'Vinicius Peixoto', 'Perotti'):
        for x in X['rows']:
            if x['name'] == nome and x['key']:
                c = X['candidates'][x['key']]; i = next(i for i, t in enumerate(X['destinations'].values()) if str(t['clubId']) == '8718'); print('  ', nome, x['league'], c['phase'], 'geral', round(c['general'], 2), {f: (round(z['general'], 2), X['encaixes'][f"{x['key']}|{f}"][i] and round(X['encaixes'][f"{x['key']}|{f}"][i], 2)) for f, z in c['roles'].items()}, {m: round(p, 1) for f, d in c['detail']['roles'].items() for m, p in d.items() if m in ('goals', 'xg', 'xa', 'interceptions')})
