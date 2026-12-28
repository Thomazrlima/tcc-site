#!/usr/bin/env python3
"""Fichas prontas x ficha do motor V177 publicado, corrida entre cliques, falha de rede e tempo de resposta.
Uso: python3 scripts/v178/testar-ficha.py [quantas fichas comparar]   (monta o site antes: python3 scripts/build.py)"""
import functools, gzip, http.server, json, os, re, sys, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright
RAIZ = Path(__file__).resolve().parents[2]; SITE = RAIZ / '.halftime-build/site'
DADOS = Path(os.environ.get('HALFTIME_DADOS_DIR', RAIZ.parent / 'tcc-dados')); QUANTAS = int(sys.argv[1]) if len(sys.argv) > 1 else 120
PIXEL = __import__('base64').b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==')
class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
H.extensions_map.update({'.mjs': 'text/javascript'})
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(SITE))); threading.Thread(target=s.serve_forever, daemon=True).start()
http.server.ThreadingHTTPServer.handle_error = lambda *a: None  # páginas fechadas no meio da carga
base = f'http://127.0.0.1:{s.server_port}/'; erros = []
def abrir(b, versao='v178', atraso=0):
    p = b.new_page(viewport={'width': 390, 'height': 844}); p.set_default_timeout(60000); p.on('pageerror', lambda e: erros.append(str(e)))
    p.route(lambda u: not u.startswith(base), lambda r: r.fulfill(content_type='image/png', body=PIXEL))
    p.route(base, lambda r: r.fulfill(content_type='text/html', body=re.sub(r'shell-v\d+\.mjs', f'shell-{versao}.mjs', (SITE / 'index.html').read_text())))
    if atraso: p.route('**/startup-v178-1.json.gz', lambda r: (time.sleep(atraso), r.continue_()))
    p.goto(base); p.wait_for_function("!document.querySelector('main').hidden"); p.click('[data-nav=players]'); return p
VIVO = "performance.getEntriesByName('live:ready').length"; PRONTA = "document.querySelector('#profileContent').getAttribute('aria-busy')==='false'"
ver = lambda p: p.evaluate("()=>({vista:[...document.querySelectorAll('main .view')].filter(e=>e.offsetParent).map(e=>e.id).join(),nome:document.querySelector('#profileContent h1')?.textContent,aba:document.querySelector('[data-profile-tab].on')?.dataset.profileTab})")
nomes = lambda p: p.locator('#players [data-profile]:visible').all_inner_texts()
clicar = lambda p, i: p.locator('#players [data-profile]:visible').nth(i).evaluate('e=>e.click()')
def caso(nome, ok, extra=''):
    print(('ok    ' if ok else 'FALHA ') + nome, extra, flush=True); falhas.append(nome) if not ok else None
falhas = []
with sync_playwright() as pw:
    b = pw.chromium.launch()
    # 1. Fichas prontas contra o motor V177, HTML inteiro das seis abas.
    chaves = json.loads((DADOS / 'src/fichas-v178.json').read_text())['chaves']; passo = max(1, len(chaves) / QUANTAS); amostra = [chaves[int(i * passo)] for i in range(min(QUANTAS, len(chaves)))]
    p = abrir(b, 'v177'); p.locator('#marketResults [data-compare]:visible').first.click(); p.wait_for_function(VIVO); dif = []
    nome = {}
    for r in json.loads((DADOS / 'src/shell-busca-v177.json').read_text()):
        for a, l, n in re.findall(r'data-profile="([^"]+)" data-league="([^"]+)"[^>]*>([^<]+)<', r[2]): nome[f'{a}|{l}'] = n
    comparadas = 0
    for k in amostra:
        if k not in nome: continue
        i, l = k.split('|'); sel = f'#marketResults [data-profile="{i}"][data-league="{l}"]'
        p.click('[data-nav=players]'); p.fill('#playerSearch', nome[k].replace('&#39;', "'").replace('&amp;', '&'))
        if not p.locator(sel).count(): dif.append((k, 'não listado')); continue
        p.evaluate("document.querySelector('#profileContent').innerHTML=''"); p.locator(sel).first.evaluate('e=>e.click()'); p.wait_for_selector('#profileContent .profile-tabs', state='attached')
        f = json.loads(gzip.decompress((SITE / 'fichas-v178' / (re.sub(r'[^\w-]', '_', k, flags=re.A) + '.json.gz')).read_bytes()))
        for aba, esperado in f['abas'].items():
            r = p.evaluate("""a=>{const c=document.getElementById('profileContent');c.querySelector('[data-profile-tab="'+a+'"]').click();const x=c.cloneNode(true),t=x.querySelector('.profile-tabs'),g=x.querySelector('.profile-grid').innerHTML;t.querySelector('.profile-tab-list').remove();const s=t.innerHTML;while(t.nextSibling)t.nextSibling.remove();t.remove();return [g,x.innerHTML,s]}""", aba)
            if r != [esperado, f['antes'], f['temporada']]: dif.append((k, aba))
        comparadas += 1
    caso('fichas prontas = ficha do motor V177', not dif and comparadas > 0, f'{comparadas} atletas x 6 abas; diferenças {len(dif)} {dif[:6]}'); p.close()

    # 2. Corridas antes do motor.
    # Os pacotes demoram 2,5 s: as ações acontecem com a carga do motor já em curso. Desistir antes dela não a inicia.
    CARREGANDO = "performance.getEntriesByName('live:start').length"
    def frio(nome, acoes, espera):
        p = abrir(b, atraso=2.5); ns = nomes(p); acoes(p); p.wait_for_function(VIVO); p.wait_for_timeout(2500); v = ver(p); caso('frio: ' + nome, espera(v, ns), v); p.close()
    frio('A e volta e B', lambda p: (clicar(p, 0), p.wait_for_function(CARREGANDO), p.evaluate("document.querySelector('#backProfile').click()"), clicar(p, 3)), lambda v, n: v['vista'] == 'profile' and v['nome'] == n[3])
    frio('A e Voltar', lambda p: (clicar(p, 0), p.wait_for_function(CARREGANDO), p.evaluate("document.querySelector('#backProfile').click()")), lambda v, n: v['vista'] == 'players')
    frio('A e aba Clubes', lambda p: (clicar(p, 0), p.wait_for_function(CARREGANDO), p.evaluate("document.querySelector('[data-nav=clubs]').click()")), lambda v, n: v['vista'] == 'clubs')
    frio('A e seção Carreira', lambda p: (clicar(p, 0), p.wait_for_function(CARREGANDO), p.evaluate("document.querySelector('[data-profile-tab=history]').click()")), lambda v, n: v['nome'] == n[0] and v['aba'] == 'history')

    # 3. Corridas com o motor vivo e rede lenta e fora de ordem: A demora mais que B.
    p = abrir(b); clicar(p, 0); p.wait_for_function(VIVO); p.wait_for_function(PRONTA); p.click('#backProfile'); ns = nomes(p); vez = [0]
    def lento(r):
        vez[0] += 1; t = 1.5 if vez[0] <= 2 else .2
        time.sleep(t); r.continue_()
    p.route('**/sob-demanda-v178/**', lento)
    clicar(p, 5); p.evaluate("document.querySelector('#backProfile').click()"); clicar(p, 9); p.wait_for_timeout(300); p.wait_for_function(PRONTA); p.wait_for_timeout(2500); v = ver(p)
    caso('vivo: A lento, depois B', v['nome'] == ns[9] and v['vista'] == 'profile', v)
    p.click('#backProfile'); clicar(p, 12); p.evaluate("document.querySelector('[data-nav=sources]').click()"); p.wait_for_timeout(5000); v = ver(p); caso('vivo: sair durante a carga', v['vista'] == 'sources', v)
    # 4. Rede cai e volta.
    p.unroute('**/sob-demanda-v178/**'); p.click('[data-nav=players]'); alvo = '**/athlete-details-v133/**'; p.route(alvo, lambda r: r.abort()); idx = 17; clicar(p, idx)
    try: p.wait_for_selector('[data-ficha-tentar]', timeout=15000); caiu = True
    except Exception: caiu = False
    p.unroute(alvo)
    if caiu: p.locator('[data-ficha-tentar]').first.click(); p.wait_for_function(PRONTA + "&&!document.querySelector('.ficha-aviso')")
    v = ver(p); caso('falha de rede: aviso e nova tentativa', caiu and v['nome'] == ns[idx], v); p.close()

    # 5. Do toque à pintura, medido dentro da página: CPU 4x, 4 Mbit/s, 150 ms.
    for quente in (False, True):
        ts = []
        for _ in range(3):
            p = abrir(b); c = p.context.new_cdp_session(p); c.send('Network.enable'); c.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 150, 'downloadThroughput': 500000, 'uploadThroughput': 190000}); c.send('Emulation.setCPUThrottlingRate', {'rate': 4})
            if quente: clicar(p, 0); p.wait_for_function(VIVO); p.wait_for_function(PRONTA); p.wait_for_timeout(1500); p.click('#backProfile'); p.wait_for_timeout(500)
            p.evaluate("addEventListener('click',e=>{const t=e.timeStamp;requestAnimationFrame(()=>setTimeout(()=>window.__t=performance.now()-t))},{capture:true,once:true})")
            p.locator('#players [data-profile]:visible').nth(3).click(no_wait_after=True); p.wait_for_function('window.__t'); ts.append(round(p.evaluate('window.__t'))); p.close()
        caso('toque -> ficha pintada, ' + ('motor vivo' if quente else 'antes do motor'), sorted(ts)[1] < 200, f'{ts} ms')
    b.close()
caso('nenhum erro de página', not erros, erros[:3]); sys.exit(bool(falhas))
