#!/usr/bin/env python3
"""Quem tem registro em duas ligas em 2026: a ficha abre o registro da liga e do clube clicados.

Cobre todos, sem nomes no teste (a lista vem do próprio motor): clique na lista, voltar/avançar, link
direto (recarga), comparação e elenco de Clubes. Com --nomes, abre também as fichas de todos os recortes
e confere que o nome é o da lista. Monte o site antes: python3 scripts/build.py
"""
import collections, functools, http.server, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[2] / '.halftime-build/site'
LIGAS = {'BRA1': 'Brasileirão Série A', 'BRA2': 'Brasileirão Série B',
         'URU1': 'Primera División · Uruguai', 'ECU1': 'LigaPro · Equador'}


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


H.extensions_map.update({'.mjs': 'text/javascript', '.webp': 'image/webp'})
http.server.ThreadingHTTPServer.handle_error = lambda *a: None
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(SITE)))
threading.Thread(target=s.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{s.server_port}/'

PRONTO = "window.motor?.recortes && performance.getEntriesByName('live:ready').length"
# A ficha inteira do motor: nada pendente e o topo desenhado.
FICHA = """() => { const p = document.querySelector('#profileContent');
  return p.offsetParent && p.getAttribute('aria-busy') === 'false' && p.querySelector('.profile-tabs select') && !p.querySelector('.skeleton') }"""
LER = """() => { const p = document.querySelector('#profileContent'), h = p.querySelector('.hero-value');
  return {nome: p.querySelector('h1').textContent, ano: h.querySelector('b').textContent, liga: h.children[2].textContent,
    nota: (h.innerText.match(/nota geral · 2026\\s+(\\d+,\\d\\d)/i) || [])[1] ?? null} }"""
NAV = "v => document.querySelector(`header [data-nav=${v}]`).click()"
falhas = collections.defaultdict(list); feitos = collections.Counter(); erros = []


def conferir(via, p, r):
    ident, liga, nome, clubes, nota = r
    p.wait_for_function(FICHA)
    f = p.evaluate(LER); feitos[via] += 1
    ok = f['ano'] == '2026' and f['liga'] == LIGAS.get(liga, f['liga']) and f['nome'] == nome
    ok = ok and (f['nota'] is None if nota is None else f['nota'] is not None and abs(float(f['nota'].replace(',', '.')) - nota) < .0051)
    if not ok: falhas[via].append((ident, liga, nota, f['liga'], f['nota'], f['nome'] != nome))


def pagina(b, url='?view=compare'):
    c = b.new_context(viewport={'width': 1440, 'height': 900}); p = c.new_page(); p.set_default_timeout(45000)
    p.on('pageerror', lambda e: erros.append(str(e))); p.route(lambda u: not u.startswith(base), lambda r: r.abort())
    p.goto(base + url); p.wait_for_function(PRONTO); return p


def filtros_abertos(p):
    p.evaluate(NAV, 'players'); p.click('#marketFilter'); p.fill('#budget', '500 milhões'); p.fill('#minAge', '15')
    p.fill('#maxAge', '45'); p.fill('#minutes', '0'); p.click('#applyFilters')
    p.wait_for_function("/^\\d/.test(document.querySelector('#marketCount').textContent)")


with sync_playwright() as pw:
    b = pw.chromium.launch(); p = pagina(b)
    todos = p.evaluate('window.motor.recortes()')
    por_id = collections.defaultdict(list)
    for r in todos: por_id[r[0]].append(r)
    duplos = [r for v in por_id.values() if len({x[1] for x in v}) > 1 for r in v]
    print(f'{len(todos)} recortes; {len(duplos) and len({r[0] for r in duplos})} atletas em duas ligas ({len(duplos)} recortes)', flush=True)
    assert duplos
    filtros_abertos(p)
    fora = []
    for r in duplos:
        ident, liga, nome = r[:3]
        p.evaluate(NAV, 'players'); p.fill('#playerSearch', nome)
        botao = f'#marketResults tbody [data-profile="{ident}"][data-league="{liga}"]'
        try: p.wait_for_selector(botao, timeout=2500)
        except Exception:
            # Fora dos filtros (sem preço, por exemplo): abre como a busca abriria.
            fora.append(r); p.evaluate('([i,l]) => window.motor.abrirFicha(i,l)', [ident, liga]); conferir('motor', p, r); continue
        comparar = p.locator(botao).locator('xpath=ancestor::tr').locator('[data-compare]')
        p.eval_on_selector(botao, 'e => e.click()'); conferir('lista', p, r)
        p.go_back(); p.wait_for_selector('#players', state='visible'); p.go_forward(); conferir('voltar/avançar', p, r)
        p.evaluate(NAV, 'players'); p.fill('#playerSearch', nome); p.wait_for_selector(botao)
        if comparar.count():
            comparar.first.evaluate('e => e.click()'); p.evaluate(NAV, 'compare')
            alvo = f'#compare [data-profile="{ident}"][data-league="{liga}"]'
            p.wait_for_timeout(1200)
            if p.locator(alvo).count():
                p.eval_on_selector(alvo, 'e => e.click()'); conferir('comparação', p, r); p.evaluate(NAV, 'compare')
            else:
                falhas['comparação'].append((ident, liga, 'sem cabeçalho da liga clicada'))
            p.locator('#compare [data-remove-compare], #compare [data-compare]').first.evaluate('e => e.click()')
    # Link direto e recarga, numa página só.
    for r in duplos:
        p.goto(f'{base}?view=profile&id={r[0]}&liga={r[1]}'); p.wait_for_function(PRONTO); conferir('link direto', p, r)
        p.reload(); p.wait_for_function(PRONTO); conferir('recarga', p, r)
    # Elenco de Clubes: em cada clube de cada registro, nas visões de 2026 que existirem.
    p.goto(base + '?view=compare'); p.wait_for_function(PRONTO)
    for r in duplos:
        ident, liga, nome, clubes, _ = r
        for clube in clubes:
            p.evaluate(NAV, 'clubs')
            if not p.evaluate("c => [...document.querySelector('#clubSelect').options].some(o => o.value === c)", clube): continue
            p.eval_on_selector('#clubSelect', "(e, v) => { e.value = v; e.dispatchEvent(new Event('change', {bubbles: true})) }", clube)
            p.evaluate('window.clubReady')
            anos = p.eval_on_selector('#clubSeason', "e => [...e.options].map(o => o.value).filter(v => ['official','snapshot','2026'].includes(v))")
            for ano in anos:
                p.evaluate(NAV, 'clubs')
                p.eval_on_selector('#clubSeason', "(e, v) => { e.value = v; e.dispatchEvent(new Event('change', {bubbles: true})) }", ano)
                p.evaluate('window.clubReady'); p.wait_for_timeout(100)
                achou = p.evaluate("""([i, n]) => { const x = document.querySelector('#clubPanel'),
                  e = x.querySelector(`[data-profile="${i}"]`) || [...x.querySelectorAll('.club-row-name button')].find(b => b.textContent === n);
                  if (!e) return false; e.click(); return true }""", [ident, nome])
                if achou: conferir('clubes', p, r)
    if '--nomes' in sys.argv:
        p.goto(base + '?view=compare'); p.wait_for_function(PRONTO); p.evaluate(NAV, 'players')
        errados = []
        for i in range(0, len(todos), 250):
            errados += p.evaluate("""async l => { const x = [], c = document.querySelector('#profileContent');
              for (const [id, liga, nome] of l) { await window.motor.abrirFicha(id, liga);
                const h = c.querySelector('h1')?.textContent; if (h !== nome) x.push([id, liga, h === undefined]) }
              return x }""", todos[i:i + 250])
            print(f'  nomes: {min(i + 250, len(todos))}/{len(todos)}, divergentes {len(errados)}', flush=True)
        feitos['nomes'] = len(todos)
        if errados: falhas['nomes'] = errados
    b.close()

print('conferidos', dict(feitos), '· fora da lista mesmo sem filtros', len(fora))
for via, lista in falhas.items(): print('FALHA', via, len(lista), lista[:6])
assert not erros, erros[:3]
if falhas: sys.exit(1)
print('Transferidos ok')
