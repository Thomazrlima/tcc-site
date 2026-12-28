#!/usr/bin/env python3
"""Voltar e avançar do navegador, em 390 px, com o motor pronto e ainda carregando. Monta o site antes: python3 scripts/build.py"""
import functools, http.server, sys, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright
SITE = Path(__file__).resolve().parents[2] / '.halftime-build/site'
class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
H.extensions_map.update({'.mjs': 'text/javascript'})
http.server.ThreadingHTTPServer.handle_error = lambda *a: None
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(SITE))); threading.Thread(target=s.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{s.server_port}/'; erros = []; falhas = []
VER = "()=>({v:[...document.querySelectorAll('main:not([data-cortina])>section')].filter(e=>e.offsetParent).map(e=>e.id).join(),nome:document.querySelector('#profileContent h1')?.textContent,aba:document.querySelector('[data-profile-tab].on')?.dataset.profileTab,rec:document.querySelector('#profileSeason')?.selectedOptions[0]?.textContent,y:Math.round(scrollY),n:history.state?.n,L:history.length,q:location.search,d:document.querySelectorAll('dialog[open]').length,vazio:document.querySelector('#profileContent').innerText.length<200})"
VIVO = "performance.getEntriesByName('live:ready').length"; PRONTA = "document.querySelector('#profileContent').getAttribute('aria-busy')==='false'&&performance.getEntriesByName('ficha:completa').length"
def caso(nome, ok, e=''):
    print(('ok    ' if ok else 'FALHA ') + nome, '' if ok else e, flush=True); falhas.append(nome) if not ok else None
def abrir(b, url='', lento=0, espera="!document.querySelector('main').hidden"):
    c = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True); p = c.new_page(); p.set_default_timeout(40000); p.on('pageerror', lambda e: erros.append(str(e)))
    p.route(lambda u: not u.startswith(base), lambda r: r.abort())
    if lento: p.route('**/startup-v178-1.json.gz', lambda r: (time.sleep(lento), r.continue_()))
    p.goto('about:blank'); p.goto(base + url); p.wait_for_function(espera); return p
ver = lambda p: p.evaluate(VER)
def aba(p, v): p.evaluate("v=>document.querySelector(`header [data-nav=${v}]`).click()", v); p.wait_for_timeout(250)
def jog(p, i): e = p.locator('#players [data-profile]:visible').nth(i); n = e.inner_text(); e.evaluate('e=>e.click()'); p.wait_for_timeout(250); return n
def ir(p, d): p.evaluate(f'history.go({d})'); p.wait_for_timeout(700)
def rolar(p, y): p.evaluate('y=>scrollTo(0,y)', y); p.wait_for_timeout(450); return p.evaluate('Math.round(scrollY)')
def percurso(p, r):
    n0 = ver(p)['n']; aba(p, 'players'); p.wait_for_selector('#players [data-profile]:visible'); y = rolar(p, 700)
    aba(p, 'players'); caso(r + 'mesma aba não cria entrada', ver(p)['n'] == n0 + 1, ver(p)); y = rolar(p, 700)
    a = jog(p, 4); v = ver(p); caso(r + 'ficha cria entrada com id e liga', v['n'] == n0 + 2 and 'view=profile' in v['q'] and '&id=' in v['q'] and v['nome'] == a, v)
    ir(p, -1); v = ver(p); caso(r + 'voltar da ficha: lista e rolagem', v['v'] == 'players' and abs(v['y'] - y) < 5, (v, y))
    ir(p, 1); v = ver(p); caso(r + 'avançar reabre a ficha', v['v'] == 'profile' and v['nome'] == a and v['n'] == n0 + 2, v)
    L = v['L']; p.locator('#backProfile').evaluate('e=>e.click()'); p.wait_for_timeout(700); v = ver(p); caso(r + 'botão Voltar usa o histórico', v['v'] == 'players' and v['n'] == n0 + 1 and v['L'] == L and abs(v['y'] - y) < 5, v)
    c = jog(p, 1); aba(p, 'clubs'); ir(p, -1); v = ver(p); caso(r + 'aba depois da ficha e voltar', v['v'] == 'profile' and v['nome'] == c, v)
    ir(p, -2); v = ver(p); caso(r + 'voltar até o início', v['v'] == 'board' and not v['q'].count('id='), v); return n0
with sync_playwright() as pw:
    b = pw.chromium.launch()
    p = abrir(b, lento=9); n0 = percurso(p, 'carregando: ')
    ir(p, 2); a = ver(p); p.wait_for_function(VIVO); p.wait_for_function(PRONTA); v = ver(p); caso('troca shell -> motor mantém ficha e entradas', v['v'] == 'profile' and v['nome'] == a['nome'] and (v['n'], v['L'], v['q']) == (a['n'], a['L'], a['q']), (a, v))
    ir(p, -1); v = ver(p); caso('voltar depois da troca', v['v'] == 'players' and (v['n'], v['L']) == (a['n'] - 1, a['L']), v); p.context.close()
    p = abrir(b, lento=3); aba(p, 'players'); jog(p, 0); p.wait_for_function("performance.getEntriesByName('live:start').length"); ir(p, -1); p.wait_for_function(VIVO); p.wait_for_timeout(2500); v = ver(p); caso('voltar durante a carga cancela a ficha', v['v'] == 'players' and 'id=' not in v['q'], v)
    ir(p, -1); caso('nada recarrega: segue na prancheta', ver(p)['v'] == 'board' and p.evaluate(VIVO) == 1, ver(p))
    percurso(p, 'motor pronto: ')
    # aba, temporada e rolagem da ficha
    aba(p, 'players'); nome = None
    for i in range(12):
        nome = jog(p, i); p.wait_for_function(PRONTA); p.wait_for_timeout(400)
        if p.locator('#profileSeason option').count() > 1: break
        ir(p, -1)
    n = ver(p)['n']; p.locator('#profileSeasonPick').click(); p.wait_for_selector('dialog[open]'); caso('seletor aberto vira entrada', p.evaluate('!!history.state.dialogo'), ver(p))
    p.evaluate('history.back()'); p.wait_for_timeout(500); v = ver(p); caso('voltar fecha o seletor e fica na ficha', v['d'] == 0 and v['v'] == 'profile' and v['nome'] == nome, v)
    p.locator('#profileSeason').evaluate("e=>{e.value='1';e.dispatchEvent(new Event('change'))}"); p.wait_for_timeout(700); p.locator('[data-profile-tab=history]').evaluate('e=>e.click()'); p.wait_for_timeout(300); y = rolar(p, 300); a = ver(p)
    aba(p, 'sources'); ir(p, -1); p.wait_for_function(PRONTA); p.wait_for_timeout(1200); v = ver(p); caso('voltar restaura seção, temporada e rolagem', (v['nome'], v['aba'], v['rec'], v['y']) == (a['nome'], 'history', a['rec'], a['y']), (a, v))
    p.reload(); p.wait_for_function(VIVO); p.wait_for_function(PRONTA); p.wait_for_timeout(1200); v = ver(p); caso('recarregar reabre a mesma ficha', (v['v'], v['nome'], v['aba'], v['rec'], v['y'], v['L']) == ('profile', a['nome'], 'history', a['rec'], a['y'], a['L']), (a, v)); link = v['q']
    ir(p, -1); caso('voltar depois de recarregar', ver(p)['v'] == 'players', ver(p))
    # escolher no seletor: a escolha sobrevive ao fechamento
    jog(p, i); p.wait_for_function(PRONTA); p.wait_for_timeout(900); p.locator('#profileSeasonPick').click(); p.wait_for_selector('dialog[open]'); o = p.locator('dialog[open] button:not(.icon-button)').nth(1); o.click(); p.wait_for_timeout(900); v = ver(p); caso('escolha no seletor fica na entrada da ficha', v['d'] == 0 and v['v'] == 'profile' and 'recorte=' in v['q'], v)
    ir(p, -1); caso('um voltar sai da ficha após o seletor', ver(p)['v'] == 'players', ver(p))
    p.locator('#marketFilter').evaluate('e=>e.click()'); p.wait_for_timeout(200); p.locator('#closeFilter').click(); p.wait_for_timeout(500); v = ver(p); caso('fechar filtro pelo botão', v['d'] == 0 and v['v'] == 'players', v)
    ir(p, -1); caso('sem entrada sobrando do filtro', ver(p)['v'] != 'players', ver(p))
    # ficha aberta pelo elenco de um clube
    aba(p, 'clubs'); p.wait_for_selector('#clubPanel button:visible'); clube = p.evaluate("()=>{const s=clubSeason;s.value='2026';s.dispatchEvent(new Event('change'));return clubSelect.value}"); p.wait_for_selector('[data-roster-detail]:visible'); p.wait_for_timeout(500); e = p.locator('[data-roster-detail]:visible').nth(3); e.evaluate('e=>e.click()'); p.wait_for_function(PRONTA); p.wait_for_timeout(800); a = ver(p); elenco = a['q']
    ir(p, -1); p.wait_for_timeout(800); caso('voltar do elenco ao clube e temporada', ver(p)['v'] == 'clubs' and p.evaluate('clubSeason.value') == '2026', ver(p)); ir(p, 1); p.wait_for_timeout(1000); caso('avançar reabre ficha do elenco', ver(p)['nome'] == a['nome'], ver(p)); p.context.close()
    for r, q, alvo in (('ficha', link, None), ('ficha do elenco', elenco, a)):
        p = abrir(b, q); p.wait_for_function(VIVO); p.wait_for_function(PRONTA, timeout=20000) if r == 'ficha' else p.wait_for_timeout(3500); v = ver(p); caso(f'link direto: {r}', v['v'] == 'profile' and v['nome'] == (alvo or {'nome': nome})['nome'] and (r != 'ficha' or v['aba'] == 'history'), (q, v))
        p.locator('#backProfile').evaluate('e=>e.click()'); p.wait_for_timeout(500); caso(f'link direto: Voltar fica no site ({r})', ver(p)['v'] in ('players', 'clubs'), ver(p)); p.context.close()
    for v0 in ('players', 'clubs', 'compare', 'sources'):
        p = abrir(b, '?view=' + v0); p.wait_for_timeout(2500); caso('link direto: ' + v0, ver(p)['v'] == v0, ver(p)); p.context.close()
    b.close()
caso('nenhum erro de página', not erros, erros[:3]); sys.exit(bool(falhas))
