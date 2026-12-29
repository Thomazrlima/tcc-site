#!/usr/bin/env python3
"""Compara duas extrações do motor (antes e depois) e grava a lista por atleta no tcc-dados (privado)."""
import csv, json, os, statistics as st, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nota import *
DADOS = Path(os.environ.get('HALFTIME_DADOS_DIR', Path(__file__).resolve().parents[3].parent / 'tcc-dados')).resolve()
A, B = (json.loads(Path(f).read_text()) for f in sys.argv[1:3])
conta = lambda x: dict(recortes=len(x['rows']), precos=sum(bool(r['market'] and r['market']['value']) for r in x['rows']), projecoes=sum(bool(r['projection']) for r in x['rows']), notas=sum(bool(r['score']) for r in x['rows']), completos=sum(bool(r['score'] and r['projection'] and r['market']) for r in x['rows']))
assert conta(A) == conta(B), (conta(A), conta(B))
assert [(r['market'], r['projection']) for r in A['rows']] == [(r['market'], r['projection']) for r in B['rows']], 'Preço ou projeção mudou'
print('contagens iguais', conta(B))
linhas = []; cartao = 0
for a, b in zip(A['rows'], B['rows']):
    assert a['id'] == b['id']; cartao += a['display'] != b['display']
    if not a['score'] or abs(a['score']['score'] - b['score']['score']) < 1e-9: continue
    ca, cb = A['candidates'].get(a['key']), B['candidates'].get(b['key'])
    if not ca: linhas.append([a['id'], a['name'], a['league'], 'geral', a['score']['score'], b['score']['score'], b['score']['score'] - a['score']['score'], '']); continue
    z = '; '.join(m for m in ('goals', 'assists', 'chances', 'bigChances') if num(cb['detail']['values'].get(m)) and not num(ca['detail']['values'].get(m)))
    linhas.append([a['id'], a['name'], a['league'], 'geral', a['score']['score'], b['score']['score'], b['score']['score'] - a['score']['score'], z])
    for f in ca['roles']:
        x, y = ca['roles'][f]['general'], cb['roles'][f]['general']
        if abs(x - y) > 1e-9: linhas.append([a['id'], a['name'], a['league'], FUNCAO[f], x, y, y - x, z])
g = [l for l in linhas if l[3] == 'geral']; d = [l[6] for l in g]; com = [l for l in g if l[7]]
res = lambda v: dict(n=len(v), media=round(st.mean(v), 3), mediaAbs=round(st.mean(map(abs, v)), 3), menor=round(min(v), 2), maior=round(max(v), 2), acimaDe1=sum(abs(x) > 1 for x in v), acimaDe3=sum(abs(x) > 3 for x in v))
def linha(l): return f'{l[1]} ({l[2]}) {l[4]:.2f} -> {l[5]:.2f}'
queda, alta = min(g, key=lambda l: l[6]), max((l for l in g if l[2:] and l[0] not in {r['id'] for r in B['rows'] if r['role'] == 'Goalkeeper'}), key=lambda l: l[6])
enc = []; T = B['destinations']; conferidos = 0
for k, c in A['candidates'].items():
    n = B['candidates'][k]
    if c == n and 'GK' not in c['roles']: continue
    for f in c['roles']:
        for t, x, y in zip(T.values(), A['encaixes'][f'{k}|{f}'], B['encaixes'][f'{k}|{f}']):
            conferidos += 1; r = nota(n, f, t); assert (r is None) == (y is None) and (y is None or abs(r - y) < 1e-9), (k, f, t['name'], r, y)
            if x is None and y is None: continue
            if x is None or y is None: enc.append((None, k, f, t['name'])); continue
            if abs(x - y) > 1e-9: enc.append((y - x, k, f, t['name']))
novos = [e for e in enc if e[0] is None]; v = [e[0] for e in enc if e[0] is not None]
isport = next(i for i, t in enumerate(T.values()) if str(t['clubId']) == '8718')
tops = {}
for teto in (300000, 3000000, None):
    for f in FUNCAO:
        l = {}
        for nome, X in (('antes', A), ('depois', B)):
            rs = []
            for r in X['rows']:
                if not r['key'] or CADASTRO.get(r['role']) != f or not (r['market'] or {}).get('value') or teto and r['market']['value'] > teto or '8718' in map(str, r['clubIds'] or []): continue
                s = X['encaixes'].get(f"{r['key']}|{f}", [None] * len(T))[isport]
                if s is not None and r['minutes'] >= 450: rs.append((round(s, 2), r['name'], r['league']))
            l[nome] = sorted(rs, key=lambda x: (-x[0], x[1]))[:10]
        na, nb = [x[1] for x in l['antes']], [x[1] for x in l['depois']]
        tops[f"{FUNCAO[f]} · {'até €' + format(teto, ',').replace(',', '.') if teto else 'sem teto'}"] = dict(entram=[n for n in nb if n not in na], saem=[n for n in na if n not in nb], mudouOrdem=na != nb, antes=l['antes'], depois=l['depois'])
gk = [l for l in g if l[0] in {r['id'] for r in B['rows'] if r['role'] == 'Goalkeeper'}]; so = [l for l in g if l not in gk]
resumo = dict(contagens=conta(B), geral=res(d), goleiros=res([l[6] for l in gk]), linha=res([l[6] for l in so]), comZeroPreenchido=res([l[6] for l in com]), semZeroProprio=res([l[6] for l in g if not l[7]]), maiorQueda=linha(queda), maiorAlta=linha(alta), encaixes=dict(**res(v), combinacoesNovas=len(novos), conferidosComOMotor=conferidos), cartoesComGolsOuAssistenciasPreenchidos=cartao, sport=tops)
destino = DADOS / 'docs/v178'; destino.mkdir(parents=True, exist_ok=True)
lg = [[r['id'], r['name'], r['league'], r['minutes'], A['candidates'][r['key']]['general'], B['candidates'][r['key']]['general'], A['encaixes'][r['key'] + '|GK'][isport], B['encaixes'][r['key'] + '|GK'][isport]] for r in B['rows'] if r['key'] and 'GK' in B['candidates'][r['key']]['roles']]
rel = json.loads((destino / 'correcoes-relatorio.json').read_text())
# Goleiros com dois clubes na mesma liga: só há o total da competição, sem encaixe por clube.
so_total = {'|'.join((r['league'], '2026', r['id'])): r for r in B['rows'] if not r['key'] and r['score'] and r['role'] == 'Goalkeeper'}
assert set(so_total) == set(rel['goleirosDeTotalDaCompeticao']), 'Goleiros sem candidato diferem do relatório'
antes = {r['id'] + r['league']: r['score']['score'] for r in A['rows'] if r['score']}
lg += [[r['id'], r['name'], r['league'], r['minutes'], antes[r['id'] + r['league']], r['score']['score'], None, None] for r in so_total.values()]
chave = {r['id'] + r['league']: r['key'] for r in B['rows'] if r['key']}
pos = lambda i: {l[0] + l[2]: n for n, l in enumerate(sorted(lg, key=lambda l: -l[i]), 1)}
pa, pd = pos(4), pos(5)
with open(destino / 'goleiros-antes-depois.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow('id nome liga minutos geral_antes geral_depois encaixe_sport_antes encaixe_sport_depois ordem_antes ordem_depois geral_so_sem_bolas_longas defesas_pct percentil_defesas origem_defesas'.split())
    for l in sorted(lg, key=lambda l: -l[5]):
        k = chave.get(l[0] + l[2])
        if k is None:
            g = rel['goleirosDeTotalDaCompeticao'][f'{l[2]}|2026|{l[0]}']
            w.writerow([*l[:4], f'{l[4]:.2f}', f'{l[5]:.2f}', '', '', pa[l[0] + l[2]], pd[l[0] + l[2]], f"{g['semDefesas']:.2f}" if num(g['semDefesas']) else '', *((f"{g['savePct']:.1f}", f"{g['percentil']:.1f}") if num(g['percentil']) else ('', '')), g['origem']]); continue
        v, q = B['candidates'][k]['detail']['values'], B['candidates'][k]['detail']['roles']['GK']
        w.writerow([*l[:4], *(f'{x:.2f}' for x in l[4:]), pa[l[0] + l[2]], pd[l[0] + l[2]], f"{rel['goleiroSoSemBolasLongas'][k]:.2f}", *((f"{v['savePct']:.1f}", f"{q['savePct']:.1f}") if num(q.get('savePct')) else ('', '')), rel['origemDefesasPorGoleiro'][k]])
print('goleiros', len(lg))
with open(destino / 'mudancas-por-atleta.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow('id nome liga funcao antes depois diferenca zeros_preenchidos'.split())
    for l in sorted(linhas, key=lambda l: (l[2], l[1], l[0], l[3] != 'geral', l[3])): w.writerow([*l[:4], *(f'{x:.4f}' for x in l[4:7]), l[7]])
(destino / 'correcoes-resumo.json').write_text(json.dumps(resumo, ensure_ascii=False, indent=1) + '\n')
print(json.dumps({k: x for k, x in resumo.items() if k != 'sport'}, ensure_ascii=False, indent=1))
for k, x in tops.items(): print(k, '| entram', x['entram'], '| saem', x['saem'], '| ordem mudou' if x['mudouOrdem'] else '| igual')
