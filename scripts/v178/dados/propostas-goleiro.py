#!/usr/bin/env python3
"""Compara, sem aplicar, formas de limitar o peso de "gols evitados" no goleiro.  propostas-goleiro.py INDICE_DEPOIS.json FONTES"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from corrigir import *
from scipy.stats import spearmanr
B = json.loads(Path(sys.argv[1]).read_text()); tmp = abrir_fontes(sys.argv[2]); pa, ce = ler_censo(tmp); L = alvos_do_laboratorio(tmp); shutil.rmtree(tmp)
nome = {r['key']: r for r in B['rows'] if r['key']}; C = {k: c for k, c in B['candidates'].items() if 'GK' in c['roles']}
sport = next(t for t in B['destinations'].values() if str(t['clubId']) == '8718')
for (f, j, t), e in ce.items():
    if '_save_percentage' in e['s']: e['pd'] = e['s']['_save_percentage'][0]
ref = collections.defaultdict(list)
for k, e in ce.items():
    if e['min'] >= 900 and 'GK' in e['funcoes'] and 'pd' in e: ref[k[0]].append(e['pd'])
for v in ref.values(): v.sort()
sem = 0
for k, c in C.items():
    e = ce[c['phase'], str(c['player']), str(c['team'])]; c['pd'] = percentil(ref[c['phase']], e['pd']) if 'pd' in e else None; sem += c['pd'] is None
print('goleiros', len(C), 'sem % de defesas na fonte', sem)


def valor(c, t, modo):
    p = c['detail']['roles']['GK']; w = {m: v for m, v in pesos(c, 'GK', t).items() if m != 'longPasses'}; n = t['needs']; p = dict(p)
    if modo == 'passes herdam':   # a dimensão "jogo com os pés" mantém o peso inteiro, só com passes
        w['passes'] *= 2
    s = sum(w.values()); w = {m: v / s for m, v in w.items()}
    if modo.startswith('teto'):
        lim = int(modo.split()[1]) / 100
        if w['goalsPrevented'] > lim: r = (1 - lim) / (1 - w['goalsPrevented']); w = {m: lim if m == 'goalsPrevented' else v * r for m, v in w.items()}
    if modo.startswith('% defesas') and c['pd'] is not None: w['pd'] = w['goalsPrevented'] / 2; w['goalsPrevented'] /= 2; p['pd'] = c['pd']
    cob = sum(v for m, v in w.items() if num(p.get(m))); x = sum(v * p[m] for m, v in w.items() if num(p.get(m))) / cob
    f = min(1, OPTA[c['phase'].split('-')[0]] / OPTA[t['league']]); e = c['minutes'] / (c['minutes'] + 1200) if 'minutos' in modo else 1
    return 50 * f + (x * f - 50 * f) * e, w


def g(c, modo):
    lig = collections.defaultdict(lambda: collections.defaultdict(list))
    for t in L: lig[t['league']][t['id']].append(valor(c, t, modo)[0])
    return media([media([media(v) for v in d.values()]) for d in lig.values()])


modos = ['aplicada', 'passes herdam', 'teto 50', 'teto 40', '% defesas divide', 'minutos', 'teto 50 + minutos']
R = {m: {k: g(c, m) for k, c in C.items()} for m in modos}
assert all(abs(R['aplicada'][k] - C[k]['general']) < 1e-9 for k in C)
for m in modos:
    o = sorted(C, key=lambda k: -R[m][k]); d = [abs(R[m][k] - R['aplicada'][k]) for k in C]; w = valor(next(iter(C.values())), sport, m)[1]
    print(f"\n{m}: peso no Sport {({a: round(100 * b, 1) for a, b in w.items()})}; mudança média {media(d):.1f}, máxima {max(d):.1f}; ordem parecida {spearmanr([R[m][k] for k in C], [R['aplicada'][k] for k in C]).statistic:.3f}; média {media(list(R[m].values())):.1f}")
    print('  top 10:', '; '.join(f"{nome[k]['name']} {R[m][k]:.1f}" for k in o[:10] if k in nome))
    for q in ('Rossi', 'Everson', 'Gabriel Delfim'):
        for k in o:
            if q in nome[k]['name']: print(f"  {nome[k]['name']} ({nome[k]['league']}, {C[k]['minutes']} min): {R[m][k]:.1f}, {o.index(k) + 1}º; Série A {[x for x in o if x.startswith('BRA1')].index(k) + 1 if k.startswith('BRA1') else '-'}")
for k, c in C.items():
    if any(q in nome[k]['name'] for q in ('Rossi', 'Everson', 'Gabriel Delfim')): print(nome[k]['name'], c['detail']['roles']['GK'], '% defesas', c['pd'], {m: round(c['detail']['values'].get(m) or 0, 2) for m in ('goalsPrevented', 'passes', 'claims', 'sweeper')})
# Estabilidade: o mesmo goleiro no primeiro e no segundo torneio de 2026.
par = []
for a, b in (('ARG-A', 'ARG-C'), ('MEX1-C', 'MEX1-A'), ('COL1-A', 'COL1-C')):
    for (f, j, t), e in ce.items():
        h = ce.get((b, j, t))
        if f == a and h and 'GK' in e['funcoes'] and min(e['min'], h['min']) >= 900: par.append((e, h))
print('\nmesmo goleiro em dois torneios seguidos, pares:', len(par))
for m in ('goalsPrevented', 'passes', 'claims', 'sweeper', 'pd'):
    x = [((e if m == 'pd' else e['antes']).get(m), (h if m == 'pd' else h['antes']).get(m)) for e, h in par]; x = [v for v in x if None not in v]
    r = spearmanr(*zip(*x)); print(m, len(x), f'correlação {r.statistic:.2f} (p={r.pvalue:.2f})')
# Quanto cada nota do 1º torneio antecipa gols evitados e % de defesas do 2º.
for m in modos:
    x, y, z = [], [], []
    for e, h in par:
        def pct(q, fase):
            R0 = {n: sorted(v['antes'][n] for k, v in ce.items() if k[0] == fase and v['min'] >= 900 and 'GK' in v['funcoes'] and n in v['antes']) for n in ('goalsPrevented', 'passes', 'claims', 'sweeper')}
            return {n: percentil(R0[n], q['antes'][n]) for n in R0 if n in q['antes']}
        fa = next(k[0] for k, v in ce.items() if v is e); fb = next(k[0] for k, v in ce.items() if v is h)
        if 'goalsPrevented' not in e['antes'] or 'goalsPrevented' not in h['antes']: continue
        def nt(q, fase): return valor(dict(phase=fase, minutes=q['min'], detail=dict(roles=dict(GK=pct(q, fase))), pd=percentil(ref[fase], q['pd']) if 'pd' in q else None), sport, m)[0]
        x.append(nt(e, fa)); y.append(nt(h, fb)); z.append(h['antes']['goalsPrevented'])
    print(f"{m}: nota do 1º x nota do 2º torneio {spearmanr(x, y).statistic:.2f}; diferença média {media([abs(a - b) for a, b in zip(x, y)]):.1f} (n={len(x)})")
