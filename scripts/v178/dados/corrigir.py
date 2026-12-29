#!/usr/bin/env python3
"""Correções da V178: zero observado tratado como ausente, bolas longas do goleiro e % de defesas na nota do goleiro.

  node scripts/v178/dados/extrair.mjs /tmp/antes.json --sem-correcoes
  python3 scripts/v178/dados/corrigir.py --indice /tmp/antes.json --fontes ../tcc/reproducao/halftime-v104

Regra: os painéis de gols, assistências, chances e grandes chances do FotMob só listam quem tem 1 ou mais.
Vira zero apenas quando (a) o painel da medida existe na fase, (b) o atleta está no painel de minutos da mesma
fase e clube e (c) nenhuma outra fonte do mesmo recorte traz valor. Sem painel ou sem cobertura, continua ausente.
Goleiro: a fonte não traz bolas longas certas para goleiros em nenhuma fase; a medida valia zero e agora sai, com o
peso redistribuído entre as medidas que têm dado (mesma regra de dist/fotmob-ranking-v178.mjs).
Por decisão do autor, o peso de gols evitados é dividido ao meio com a % de defesas, sempre do FotMob e do mesmo recorte
da nota: do painel da fase ou, na falta, do perfil individual já guardado. Contagens da ESPN não entram.
Antes de gravar, o programa refaz os percentis e as notas publicados e para se algo não bater.
Só escreve no tcc-dados: dist/correcoes-v178-data.mjs e docs/v178/.
"""
import argparse, bisect, collections, copy, csv, json, os, re, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nota import *

RAIZ = Path(__file__).resolve().parents[3]; DADOS = Path(os.environ.get('HALFTIME_DADOS_DIR', RAIZ.parent / 'tcc-dados')).resolve()
PAINEL = {'goals': 'goals', 'assists': 'goal_assist', 'chances': 'total_att_assist', 'bigChances': 'big_chance_created'}
PERFIL = {'goals': 'goals_p90', 'assists': 'assists_p90', 'chances': 'chances_created_p90', 'bigChances': 'big_chances_created_p90'}
MEDIDAS = {'goals': ('goals', 1), 'assists': ('goal_assist', 1), 'xg': ('expected_goals', 1), 'xa': ('expected_assists', 1), 'shotsOn': ('ontarget_scoring_att', 0), 'passes': ('accurate_pass', 0), 'longPasses': ('accurate_long_balls', 0), 'lineBreak': ('lbp_total', 0), 'chances': ('total_att_assist', 1), 'bigChances': ('big_chance_created', 1), 'dribble': ('won_contest', 0), 'boxTouches': ('touches_in_opp_box', 0), 'tackles': ('total_tackle', 0), 'interceptions': ('interception', 0), 'recoveries': ('ball_recovery', 0), 'clearances': ('effective_clearance', 0), 'finalThirdRecoveries': ('poss_won_att_3rd', 0), 'saves': ('saves', 0), 'goalsPrevented': ('_goals_prevented', 1), 'claims': ('total_high_claim', 0), 'sweeper': ('total_keeper_sweeper', 0)}
PERFIL_TODOS = dict(goals_p90='goals', assists_p90='assists', xg_p90='xg', xa_p90='xa', shots_on_target_p90='shotsOn', accurate_passes_p90='passes', accurate_long_balls_p90='longPasses', line_breaking_passes_p90='lineBreak', chances_created_p90='chances', big_chances_created_p90='bigChances', dribbles_won_p90='dribble', opposition_box_touches_p90='boxTouches', tackles_p90='tackles', interceptions_p90='interceptions', recoveries_p90='recoveries', clearances_p90='clearances', final_third_recoveries_p90='finalThirdRecoveries', saves_p90='saves', goals_prevented_p90='goalsPrevented', high_claims_p90='claims', sweeper_actions_p90='sweeper')
POSICAO = {11: 'GK', **{i: 'FB' for i in (32, 38, 51, 62, 59, 68)}, **{i: 'W' for i in (71, 72, 78, 79, 82, 83, 103, 87, 88, 107)}, **{i: 'AM' for i in (84, 85, 86, 95)}, **{i: 'CB' for i in (33, 34, 35, 36, 37, 55)}, **{i: 'DM' for i in (63, 64, 65, 66, 67)}, **{i: 'CM' for i in (73, 74, 75, 76, 77)}, **{i: 'CF' for i in (104, 105, 106, 114, 115)}}
ESSENCIAIS = {'CF': ['goals', 'xg', 'shotsOn'], 'W': ['chances', 'dribble'], 'AM': ['chances', 'passes'], 'CM': ['passes', 'recoveries'], 'DM': ['recoveries', 'interceptions'], 'CB': ['clearances', 'interceptions'], 'FB': ['recoveries', 'passes'], 'GK': ['goalsPrevented', 'passes']}


def ler_censo(tmp):
    paineis = {}
    for pasta in ('fotmob_agent/cache', 'fotmob'):
        for f in sorted((tmp / 'atletas' / pasta).glob('*.json')):
            m = re.match(r'([A-Z]+\d?(?:-[AC])?)-(.+)\.json$', f.name)
            if not m or m[2] == 'index' or m[1][:4] in ('BRA3', 'BRA4', 'URU1'): continue
            try: paineis.setdefault((m[1], m[2]), json.loads(f.read_text())['TopLists'][0]['StatList'])
            except (KeyError, IndexError): pass
    perfis = collections.defaultdict(dict)
    with open(next((tmp / 'codigo').rglob('normalized-crosswalk-long.csv'))) as fh:
        for q in csv.DictReader(fh):
            if q['source'] == 'verifiedProfile' and q['metric'] in PERFIL_TODOS:
                perfis[q['league'], q['providerId'], q['providerTeamId'], int(float(q['providerMinutes'])), int(float(q['providerGames']))][PERFIL_TODOS[q['metric']]] = float(q['value'])
    censo = {}
    for (fase, campo), linhas in paineis.items():
        for r in linhas:
            e = censo.setdefault((fase, str(r['ParticiantId']), str(r['TeamId'])), dict(pos=set(), s={}, minutos=None))
            e['pos'] |= set(r.get('Positions') or []); e['s'][campo] = (r['StatValue'], r.get('SubStatValue')); e['ult'] = (int(r['MinutesPlayed']), int(r['MatchesPlayed'])); e['nome'] = r['ParticipantName']
            if campo == 'mins_played': e['minutos'] = e['ult']
    for (fase, jogador, time), e in censo.items():
        mn, jogos = e['minutos'] or e['ult']; v = {}
        for m, (campo, total) in MEDIDAS.items():
            x = e['s'].get(campo, (None,))[0]
            if x is None and m in ('goals', 'assists'):
                y = e['s'].get('expected_goals' if m == 'goals' else 'expected_assists'); x = y[1] if y else None
            if x is not None: v[m] = x * 90 / mn if total else x
        for m, x in perfis.get((fase, jogador, time, mn, jogos), {}).items(): v.setdefault(m, x)
        e.update(min=mn, jogos=jogos, antes=v, funcoes={POSICAO[p] for p in e['pos'] if p in POSICAO})
        e['pd'] = e['s'].get('_save_percentage', (None,))[0]; e['gc'] = e['s'].get('_save_percentage', (None, None))[1]
        e['zeros'] = [m for m, campo in PAINEL.items() if e['minutos'] and m not in v and (fase, campo) in paineis]
        e['depois'] = {**v, **{m: 0.0 for m in e['zeros']}}
    return paineis, censo


def evidencia(paineis, censo):
    """Prova de que ausente no painel significa zero. Qualquer contraexemplo interrompe a correção."""
    r = collections.Counter(); contra = []
    for (fase, campo), l in paineis.items():
        if campo in PAINEL.values(): r['menor valor listado', campo] = min(x['StatValue'] for x in l) if ('menor valor listado', campo) not in r else min(r['menor valor listado', campo], min(x['StatValue'] for x in l))
    for k, e in censo.items():
        for campo, esperado in (('goals', 'expected_goals'), ('goal_assist', 'expected_assists')):
            if esperado in e['s'] and (k[0], campo) in paineis and num(e['s'][esperado][1]):
                fora = campo not in e['s']; r[campo, 'fora do painel com contagem' if fora else 'no painel com contagem'] += 1
                if e['s'][esperado][1] != (0 if fora else e['s'][campo][0]): contra.append((k, campo))
        if (k[0], 'total_att_assist') in paineis:
            for campo in ('goal_assist', 'big_chance_created'):
                if campo in e['s']:
                    r['chances', 'quem tem ' + campo + ' aparece em chances'] += 1
                    if 'total_att_assist' not in e['s']: contra.append((k, campo))
    if contra: raise SystemExit(f'A fonte contradiz a regra do zero: {contra[:5]}')
    return {' · '.join(map(str, k)): v for k, v in r.items()}


def referencias(censo, qual):
    grupos = collections.defaultdict(list)
    for (fase, *_), e in censo.items():
        if e['min'] >= 900:
            for f in e['funcoes']: grupos[fase, f].append(e[qual])
    r = {}
    for (fase, f), pares in grupos.items():
        for m in {m for _, ms in GRUPOS[f].values() for m in ms}:
            v = sorted(x[m] for x in pares if m in x)
            # Regra original: ao menos 70% dos pares com a medida, 15 pares (8 goleiros) e valores diferentes.
            if len(v) >= max(8 if f == 'GK' else 15, math.ceil(.7 * len(pares))) and len(set(v)) > 1: r[fase, f, m] = v
    return r


def referencia_defesas(censo):
    grupos = collections.defaultdict(list)
    for (fase, *_), e in censo.items():
        if e['min'] >= 900 and 'GK' in e['funcoes']: grupos[fase].append(e['pd'])
    r = {}
    for fase, l in grupos.items():
        v = sorted(x for x in l if num(x))
        if len(v) >= max(8, math.ceil(.7 * len(l))) and len(set(v)) > 1: r[fase] = v
    return r


def perfis_defesas():
    """% de defesas e gols sofridos em perfis do FotMob já guardados, por jogador da fonte, minutos e jogos."""
    r = {}
    for base in (DADOS / 'dist', RAIZ / 'dist'):
        for f in sorted([*base.glob('*.json'), *base.glob('*-data.mjs')]):
            t = f.read_text()
            if '"save_pct"' not in t: continue
            try: pilha = [json.loads(t if f.suffix == '.json' else t[t.index('{'):t.rindex('}') + 1])]
            except ValueError: continue
            while pilha:
                x = pilha.pop()
                if isinstance(x, dict):
                    m = x.get('metrics')
                    if isinstance(m, dict) and x.get('providerId') and x.get('minutes') and 'fotmob.com' in str(x.get('link')) and num((m.get('save_pct') or {}).get('v')) and num((m.get('goals_conceded_p90') or {}).get('v')):
                        k = (str(x['providerId']), x['minutes'], x.get('games')); v = (m['save_pct']['v'], m['goals_conceded_p90']['v'] * x['minutes'] / 90)
                        if k in r and abs(r[k][0] - v[0]) > .051: raise SystemExit(f'Perfis divergentes de % de defesas: {k}')
                        r[k] = v
                    pilha += [v for v in x.values() if isinstance(v, (dict, list))]
                elif isinstance(x, list): pilha += [v for v in x if isinstance(v, (dict, list))]
    return r


def fecha_defesas(pd, gols, taxa, minutos, folga=.051):
    """A medida é defesas ÷ (defesas + gols sofridos), com a taxa de defesas da própria fonte."""
    s = round(pd * gols / (100 - pd)); return abs(100 * s / (s + gols) - pd) <= folga and abs(s * 90 / minutos - taxa) <= folga


def percentil(v, x): return 100 * (bisect.bisect_left(v, x) + bisect.bisect_right(v, x)) / 2 / len(v)


def montar(indice, paineis, censo, alvos):
    antes, depois = referencias(censo, 'antes'), referencias(censo, 'depois'); C = indice['candidates']; novos, corr = {}, {}
    percentis = 0; meio = {}; rd, perfil_pd = referencia_defesas(censo), perfis_defesas(); origem = {}
    for k, e in censo.items():
        if num(e['pd']) and 'saves' in e['antes'] and not fecha_defesas(e['pd'], e['gc'], e['antes']['saves'], e['min']): raise SystemExit(f'% de defesas com outra definição: {k}')
    for k, c in C.items():
        chave = (c['phase'], str(c['player']), str(c['team'])); e = censo.get(chave)
        if not e: raise SystemExit(f'{k} não está no censo da fonte')
        for f, pp in c['detail']['roles'].items():
            for m in GR_MEDIDAS[f]:
                if (c['phase'], f, m) in antes and m in e['antes']:
                    if abs(percentil(antes[c['phase'], f, m], e['antes'][m]) - (pp.get(m) if num(pp.get(m)) else 1e9)) > 1e-9: raise SystemExit(f'Percentil publicado não reproduzido: {k} {f} {m}')
                    percentis += 1
        g, r = geral(c, alvos, goleiro_v177=True); goleiro = 'GK' in c['roles']
        if abs(g - c['general']) > 1e-9 or any(abs(r[f] - c['roles'][f]['general']) > 1e-9 for f in r): raise SystemExit(f'Nota publicada não reproduzida: {k}')
        n = copy.deepcopy(c); valores = {m: 0 for m in e['zeros'] if not num(c['detail']['values'].get(m))}; n['detail']['values'].update(valores); pct = {}
        for f, pp in n['detail']['roles'].items():
            for m in PAINEL:
                if m not in GR_MEDIDAS[f] or (c['phase'], f, m) not in depois or not num(n['detail']['values'].get(m)): continue
                q = percentil(depois[c['phase'], f, m], n['detail']['values'][m])
                if not num(pp.get(m)) or abs(q - pp[m]) > 1e-9: pp[m] = q; pct.setdefault(f, {})[m] = q
        if goleiro:
            pd = e['pd']; origem[k] = 'painel'
            if not num(pd):
                p = perfil_pd.get((str(c['player']), c['minutes'], e['jogos']))
                if p and fecha_defesas(p[0], p[1], c['detail']['values']['saves'], c['minutes']): pd = p[0]; origem[k] = 'perfil'
                else: pd = None; origem[k] = 'falta'
            if num(pd) and c['phase'] in rd: valores['savePct'] = n['detail']['values']['savePct'] = pd; pct['GK'] = dict(savePct=percentil(rd[c['phase']], round(pd, 1))); n['detail']['roles']['GK'].update(pct['GK'])
            else: origem[k] = 'falta'
        novos[k] = n
        if not valores and not pct and not goleiro: continue
        item = dict(antes=c['general'], valores=valores)
        if pct or goleiro:
            g2, r2 = geral(n, alvos); g0, r0 = geral(n, alvos, neutro=False)
            if set(r2) != set(r): raise SystemExit(f'Função mudou de elegibilidade: {k}')
            n['general'] = g2
            if goleiro:
                m = copy.deepcopy(n); m['detail']['roles']['GK'].pop('savePct', None); meio[k] = geral(m, alvos)[0]
            for f in r2: n['roles'][f]['general'] = r2[f]
            item.update(depois=g2, pct=pct, funcoes={f: [c['roles'][f]['general'], r2[f], (r2[f] - r0[f]) if c.get('neutralMissing') and f != 'GK' else 0] for f in r2})
        corr[k] = item
    return dict(corr=corr, novos=novos, antes=antes, depois=depois, percentis=percentis, defesas=origem, rd=rd, meio=meio)


GR_MEDIDAS = {f: {m for _, ms in g.values() for m in ms} for f, g in GRUPOS.items()}


def elegivel(pct, f):
    den = sum(w for w, _ in GRUPOS[f].values())
    return sum(w / den / len(ms) for w, ms in GRUPOS[f].values() for m in ms if m in pct) >= .7 and all(m in pct for m in ESSENCIAIS[f])


def perfis_do_site():
    """Medidas de perfis individuais já guardadas no site, por jogador da fonte e minutos."""
    r = collections.defaultdict(dict)
    for base in (DADOS / 'dist', RAIZ / 'dist'):
        for f in sorted([*base.glob('*.json'), *base.glob('*-data.mjs')]):
            t = f.read_text()
            if '"providerId"' not in t: continue
            try: pilha = [json.loads(t if f.suffix == '.json' else t[t.index('{'):t.rindex('}') + 1])]
            except ValueError: continue
            while pilha:
                x = pilha.pop()
                if isinstance(x, dict):
                    if 'providerId' in x and isinstance(x.get('metrics'), dict):
                        for a, m in PERFIL_TODOS.items():
                            if a in x['metrics'] and num(x['metrics'][a].get('v')): r[str(x['providerId']), x.get('minutes')].setdefault(m, x['metrics'][a]['v'])
                    pilha += [v for v in x.values() if isinstance(v, (dict, list))]
                elif isinstance(x, list): pilha += [v for v in x if isinstance(v, (dict, list))]
    return r


def temporada(indice, censo, R, alvos):
    """Notas gerais de quem trocou de clube na mesma liga: a fonte traz um recorte único da competição."""
    corr, sem, perfis, goleiros = {}, [], perfis_do_site(), {}
    pdf = perfis_defesas()
    for k, s in indice['season'].items():
        (fase, *_), e = next((q, e) for q, e in censo.items() if q[0] == s['league'] and q[1] == s['providerId'] and e['min'] == s['minutes'])
        # Sem goleiro e sem função cujo percentil mude, a nota publicada já está certa.
        muda = 'GK' in e['funcoes'] or any(R['antes'].get((fase, f, m)) != R['depois'].get((fase, f, m)) or m in e['zeros'] for f in e['funcoes'] for m in PAINEL if m in GR_MEDIDAS[f] and (fase, f, m) in R['depois'])
        if not muda: continue
        extra = perfis.get((s['providerId'], s['minutes']), {})
        # % de defesas do goleiro: a mesma regra dos demais (classificação; senão o perfil no mesmo recorte).
        pd, origem = e['pd'] if fase in R['rd'] else None, 'painel'
        if 'GK' in e['funcoes'] and not num(pd):
            x, p = {**extra, **e['depois']}, pdf.get((s['providerId'], s['minutes'], e['jogos']))
            if fase in R['rd'] and p and 'saves' in x and fecha_defesas(p[0], p[1], x['saves'], s['minutes']): pd, origem = p[0], 'perfil'
            else: pd, origem = None, 'falta'
        for neutro in (True, False):
            r = {}
            for lado in ('antes', 'depois'):
                v = {**extra, **e[lado]}; pcts = {f: {m: percentil(R[lado][fase, f, m], v[m]) for m in GR_MEDIDAS[f] if (fase, f, m) in R[lado] and m in v} for f in e['funcoes']}
                if lado == 'depois' and num(pd) and 'GK' in pcts: pcts['GK']['savePct'] = percentil(R['rd'][fase], round(pd, 1))
                if lado == 'antes': ok = [f for f in e['funcoes'] if elegivel(pcts[f], f)]
                c = dict(phase=fase, minutes=s['minutes'], provisional=s['minutes'] < 900, roles=dict.fromkeys(ok, 1), detail=dict(roles=pcts), neutralMissing=neutro); r[lado] = geral(c, alvos, goleiro_v177=lado == 'antes')[0]
            if r['antes'] is not None and abs(r['antes'] - s['general']) < 1e-9:
                if abs(r['depois'] - r['antes']) > 1e-9: corr[k] = [s['general'], r['depois']]
                if 'GK' in e['funcoes']:
                    q = pcts['GK'].pop('savePct', None)
                    goleiros[k] = dict(savePct=pd, percentil=q, origem=origem, semDefesas=geral(c, alvos)[0])
                break
        else:
            sem.append([k, sorted(FUNCAO[f] for f in e['funcoes']), s['general']])
            # Nota que a fórmula não reproduz fica como publicada; sem % de defesas, a janela avisa do mesmo jeito.
            if 'GK' in e['funcoes']:
                assert not num(pd), f'% de defesas existe, mas a nota não se reproduz: {k}'
                goleiros[k] = dict(savePct=None, percentil=None, origem='falta', semDefesas=None)
    return corr, sem, goleiros


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--indice', required=True); a.add_argument('--fontes', required=True); a.add_argument('--conferir', action='store_true', help='não grava; falha se o arquivo atual for diferente'); o = a.parse_args()
    indice = json.loads(Path(o.indice).read_text()); tmp = abrir_fontes(o.fontes)
    try: paineis, censo = ler_censo(tmp); alvos = alvos_do_laboratorio(tmp)
    finally: shutil.rmtree(tmp, ignore_errors=True)
    prova = evidencia(paineis, censo); R = montar(indice, paineis, censo, alvos); season, season_sem, season_gk = temporada(indice, censo, R, alvos)
    C, rows = indice['candidates'], indice['rows']
    # Zeros para o painel técnico: só atletas que o site conhece, por fase + jogador + minutos.
    ids = {str(c['player']) for c in C.values()} | {s['providerId'] for s in indice['season'].values()}
    for base in (DADOS / 'dist', RAIZ / 'dist'):
        for f in base.glob('*.json'):
            if re.search(r'fotmob-profile|score-identity|score-recovery|technical', f.name): ids |= set(re.findall(r'"(?:providerId|player)":\s*"(\d+)"', f.read_text()))
    cod = dict(goals='g', assists='a', chances='c', bigChances='b')
    perfil = {f'{k[0]}|{k[1]}|{e["min"]}': ''.join(cod[m] for m in e['zeros'] + [m for m in ('goals', 'assists') if e['antes'].get(m) == 0]) for k, e in sorted(censo.items()) if k[1] in ids}
    perfil = {k: v for k, v in perfil.items() if v}
    # Gols e assistências do cartão: zero só se a fonte cobre todos os minutos do recorte mostrado, em todas as fases.
    fases = collections.defaultdict(list)
    for k, e in censo.items(): fases[k[0].split('-')[0], k[1]].append((k, e))
    cartao, conflito = {}, []
    for r in rows:
        if not r['key']: continue
        c = C[r['key']]; es = fases[r['league'], str(c['player'])]; d = r['display']; z = []
        for m in ('goals', 'assists'):
            zero = all(e['depois'].get(m) == 0 for _, e in es)
            if d[m] is None and zero and num(d['minutes']) and sum(e['min'] for _, e in es) >= d['minutes']: z.append(m)
            if d[m] and zero: conflito.append((r['key'], r['name'], m, d[m]))
        if z: cartao[f"{r['league']}|{r['id']}"] = z
    dados = dict(versao='V178', candidatos=R['corr'], temporada=season, temporadaGoleiro=season_gk, perfil=perfil, cartao=cartao)
    texto = 'export const correcoes178=' + json.dumps(dados, ensure_ascii=False, separators=(',', ':')) + ';\n'; alvo = DADOS / 'dist/correcoes-v178-data.mjs'
    if o.conferir:
        if not alvo.exists() or alvo.read_text() != texto: raise SystemExit('dist/correcoes-v178-data.mjs não corresponde às fontes')
        print('correcoes-v178-data.mjs confere com as fontes'); return
    alvo.write_text(texto)
    # Funções que passariam a ter cobertura com o zero certo: listadas, não aplicadas.
    ganho = []; porchave = {(c['phase'], str(c['player']), str(c['team'])): k for k, c in C.items()}
    for q, e in censo.items():
        if e['min'] < 600: continue
        k = porchave.get(q); extra = {m: x for m, x in C[k]['detail']['values'].items() if num(x)} if k else {}
        for f in sorted(e['funcoes']):
            el = [elegivel({m for m in GR_MEDIDAS[f] if (q[0], f, m) in R[lado] and m in {**e[lado], **extra}}, f) for lado in ('antes', 'depois')]
            if el == [False, True] and not (k and f in C[k]['roles']): ganho.append(dict(fase=q[0], nome=e['nome'], minutos=e['min'], funcao=FUNCAO[f], chave=k))
    relatorio = dict(evidencia=prova, percentisReproduzidos=R['percentis'], notasReproduzidas=len(C), atletasComZeroNovo=sum(bool(set(v['valores']) & set(PAINEL)) for v in R['corr'].values()), zerosPorMedida=dict(collections.Counter(m for v in R['corr'].values() for m in v['valores'] if m in PAINEL)), origemDaPorcentagemDeDefesas=dict(collections.Counter(R['defesas'].values())), goleirosSemPorcentagemDeDefesas=[[k, C[k]['name'], C[k]['minutes']] for k, v in R['defesas'].items() if v == 'falta'], goleirosComPorcentagemDoPerfil=[[k, C[k]['name'], C[k]['minutes']] for k, v in R['defesas'].items() if v == 'perfil'], fasesSemReferenciaDeDefesas=sorted({k[0] for k in censo} - set(R['rd'])), medidasQueVoltaram=sorted('|'.join(k) for k in set(R['depois']) - set(R['antes'])), temporadaCorrigida=season, temporadaNaoReproduzida=season_sem, goleirosDeTotalDaCompeticao=season_gk, conflitosComOTotalDoSite=conflito, funcoesQuePassariamATerNota=ganho, goleiroSoSemBolasLongas=R['meio'], origemDefesasPorGoleiro=R['defesas'], goleiros=sum('GK' in c['roles'] for c in C.values()), goleirosComPercentilDeBolasLongas=sum(num(c['detail']['roles'].get('GK', {}).get('longPasses')) for c in C.values()), cartao=len(cartao), perfil=len(perfil))
    (DADOS / 'docs/v178').mkdir(parents=True, exist_ok=True); (DADOS / 'docs/v178/correcoes-relatorio.json').write_text(json.dumps(relatorio, ensure_ascii=False, indent=1) + '\n')
    print(json.dumps({k: (len(v) if k in ('temporadaCorrigida', 'funcoesQuePassariamATerNota', 'goleiroSoSemBolasLongas', 'origemDefesasPorGoleiro') else v) for k, v in relatorio.items()}, ensure_ascii=False, indent=1)); print('arquivo', alvo.stat().st_size)


if __name__ == '__main__': main()
