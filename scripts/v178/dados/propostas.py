#!/usr/bin/env python3
"""Mede o efeito das mudanças de método propostas, sem aplicar nenhuma.  propostas.py INDICE.json FONTES"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nota import *
import shutil
B = json.loads(Path(sys.argv[1]).read_text()); tmp = abrir_fontes(sys.argv[2]); L = alvos_do_laboratorio(tmp); shutil.rmtree(tmp)
C, T = B['candidates'], list(B['destinations'].values()); linha = {r['key']: r for r in B['rows'] if r['key']}
clubes = {n: next(t for t in T if str(t['clubId']) == i) for n, i in (('Sport', '8718'), ('Flamengo', '614'))}


def teto_peso(limite):
    def f(w, funcao):
        if funcao == 'GK': return w   # com uma medida essencial só, o limite não faz sentido para goleiro
        w = dict(w)
        for _ in range(30):
            alto = {m for m, v in w.items() if v >= limite - 1e-12}; sobra = sum(w[m] - limite for m in alto); livre = sum(v for m, v in w.items() if m not in alto)
            if sobra < 1e-12 or not livre: break
            w = {m: limite if m in alto else v * (1 + sobra / livre) for m, v in w.items()}
        return w
    return f


def nota_comum(c, f, t):
    # Troca apenas o denominador: força da origem ÷ força da Série A, qualquer que seja o destino.
    return nota(c, f, {**t, 'league': 'BRA1'})


def ranque(fn, f, t, teto=None):
    r = []
    for k, c in C.items():
        x = linha.get(k)
        if not x or CADASTRO.get(x['role']) != f or not (x['market'] or {}).get('value') or teto and x['market']['value'] > teto or str(t['clubId']) in map(str, x['clubIds'] or []) or x['minutes'] < 450: continue
        s = fn(c, f, t)
        if s is not None: r.append((s, x['name'], x['league'], k))
    return sorted(r, key=lambda z: (-z[0], z[1]))


def medir(titulo, fn, geral_fn, filtro=lambda c: True):
    d = []
    for k, c in C.items():
        if not filtro(c) or k not in linha: continue
        g = geral_fn(c)
        if g is not None: d.append((g - c['general'], c['name'], c['phase'].split('-')[0], c['minutes'], c['general'], g))
    m = [x for x in d if abs(x[0]) > .005]; v = [x[0] for x in m]
    print(f"\n## {titulo}\natletas que mudam {len(m)} de {len(C)}; mais de 1 ponto {sum(abs(x) > 1 for x in v)}; mais de 5 {sum(abs(x) > 5 for x in v)}; média {media(v) if v else 0:.2f}; média sem sinal {media(list(map(abs, v))) if v else 0:.2f}")
    for x in sorted(m)[:3] + sorted(m)[-3:]: print(f'   {x[1]} ({x[2]}, {x[3]} min) {x[4]:.2f} -> {x[5]:.2f}')
    iguais, prim, n = 0, 0, 0
    for nome, t in clubes.items():
        for teto in (300000, 3000000):
            for f in FUNCAO:
                a, b = ranque(nota, f, t, teto), ranque(fn, f, t, teto)
                if len(a) < 10: continue
                n += 1; iguais += len({x[3] for x in a[:10]} & {x[3] for x in b[:10]}); prim += a[0][3] == b[0][3]
    print(f'   top 10 mantido em média {iguais / n:.1f}; mesmo primeiro {prim}/{n} (Sport e Flamengo, 8 funções, 2 orçamentos)')
    for f, teto in (('CF', 300000), ('AM', 3000000)):
        a, b = ranque(nota, f, clubes['Sport'], teto)[:10], ranque(fn, f, clubes['Sport'], teto)[:10]
        lig = lambda l: dict(collections.Counter(x[2] for x in l)); print(f"   Sport {FUNCAO[f]} até {teto}: {[(x[1], round(x[0], 1)) for x in a[:4]]} {lig(a)} -> {[(x[1], round(x[0], 1)) for x in b[:4]]} {lig(b)}")


G = lambda **k: (lambda c: geral(c, L, **k)[0])
def geral_comum(c):
    r = []
    for f in c['roles']:
        lig = collections.defaultdict(lambda: collections.defaultdict(list))
        for t in L:
            s = nota_comum(c, f, t)
            if s is not None: lig[t['league']][t['id']].append(s)
        if len(lig) >= 2: r.append(media([media([media(x) for x in v.values()]) for v in lig.values()]))
    return media(r) if r else None
medir('1. Escala comum (origem ÷ Série A para qualquer destino)', nota_comum, geral_comum)
for lim in (.15, .12):
    k = dict(ajustar_pesos=teto_peso(lim)); medir(f'2. Peso máximo de {lim:.0%} por medida (linha)', lambda c, f, t, k=k: nota(c, f, t, **k), G(**k), lambda c: 'GK' not in c['roles'])
for nome, e in (('3a. mesmo fator min/(min+1200) até 899', lambda m: m / (m + 1200) if m < 900 else 1), ('3b. crescimento linear até 900', lambda m: min(1, m / 900)), ('3c. min/(min+1200) para todos', lambda m: m / (m + 1200))):
    medir(nome, lambda c, f, t, e=e: nota(c, f, t, encolher=e), G(encolher=e))
s = clubes['Sport']
def peso(f, t):
    w = {m: v for m, v in pesos(dict(detail=dict(roles={f: {}})), f, t).items() if not (f == 'GK' and m == 'longPasses')}; x = sum(w.values()); return {m: v / x for m, v in w.items()}
for f in FUNCAO:
    n = 0; q = collections.Counter()
    for t in T:
        w = peso(f, t); m = max(w, key=w.get); q[m] += 1; n += w[m] > .15
    print(FUNCAO[f], 'clubes com alguma medida acima de 15%:', n, 'de', len(T), dict(q.most_common(2)), 'Sport:', {m: round(100 * v, 1) for m, v in sorted(peso(f, s).items(), key=lambda x: -x[1])[:3]})
fx = [c for k, c in C.items() if 600 <= c['minutes'] < 900 and k in linha]; print('atletas de 600 a 899 min', len(fx), 'de 300 a 599', sum(c['minutes'] < 600 for c in C.values()))
z = lambda a: (sum((x - media(a)) ** 2 for x in a) / len(a)) ** .5
print('desvio 500-599', z([c['general'] for c in C.values() if 500 <= c['minutes'] < 600]), '600-699', z([c['general'] for c in C.values() if 600 <= c['minutes'] < 700]))
