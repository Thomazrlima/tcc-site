#!/usr/bin/env python3
"""Abre o site montado num navegador e percorre o caminho principal. Exige playwright."""
import functools
import http.server
import sys
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent / "v178"))
from importlib import import_module

defeitos = import_module("testar-defeitos")

SITE = Path(__file__).resolve().parents[1] / ".halftime-build" / "site"
VISIBLE = "s => [...document.querySelectorAll(s)].some(e => e.offsetParent)"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


Handler.extensions_map.update({".mjs": "text/javascript", ".webp": "image/webp"})
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(SITE)))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 390, "height": 844})
    problems = []
    page.on("pageerror", lambda e: problems.append(f"erro: {e}"))
    page.on("response", lambda r: problems.append(f"{r.status} {r.url}")
            if r.status >= 400 and r.url.startswith(base) else None)
    # A deliberately slower on-demand response makes the real pending state testable.
    # The route is only intercepted inside Playwright; the published app never delays it.
    delayed = []
    def delay_profile(route):
        delayed.append(route.request.url)
        time.sleep(0.55)
        route.continue_()
    page.route("**/fichas-v178/*.json.gz", delay_profile)
    page.add_init_script("""window.__contentMotion = [];
    const nativeAnimate = Element.prototype.animate;
    Element.prototype.animate = function(...args) {
      if (this.closest('main, dialog') && !this.closest('.ht-goal-loader, .skeleton, [data-carregando]')) window.__contentMotion.push(this.tagName + '.' + this.className);
      return nativeAnimate.apply(this, args);
    };
    document.addEventListener('DOMContentLoaded', () => {
      window.__motionTest = { goal: false, opening: !!document.querySelector('#ht-motion-intro'), docked: false, layoutStable: true };
      new MutationObserver(() => {
        if (document.querySelector('#profileContent .ht-goal-loader')) window.__motionTest.goal = true;
        const logo = document.querySelector('#ht-motion-intro.ht-docking #ht-motion-logo');
        if (logo) {
          window.__motionTest.docked = true;
          // The transform uses a stable layout box, not animated dimensions or positions.
          window.__motionTest.layoutStable &&= !logo.style.left && !logo.style.top && !logo.style.width;
        }
      }).observe(document.body, {subtree: true, childList: true, attributes: true, attributeFilter: ['class']});
    })""")
    page.goto(base)
    page.wait_for_function("!document.querySelector('main').hidden", timeout=30000)
    page.wait_for_function("!document.querySelector('#ht-motion-intro') && !document.documentElement.classList.contains('ht-motion-opening')", timeout=30000)
    assert page.locator(".halftime-lockup").first.is_visible(), "logo não encaixou no cabeçalho"
    assert page.evaluate("window.__motionTest.opening"), "abertura não foi montada"
    assert page.evaluate("window.__motionTest.docked && window.__motionTest.layoutStable"), "encaixe da logo mudou a caixa de layout"
    assert page.evaluate("performance.getEntriesByName('motion:intro:docking').length===1"), "encaixe não executou exatamente uma vez"
    assert page.evaluate("performance.getEntriesByName('motion:elastic:started').length===1"), "sequência de quadros aprovada não foi reproduzida"
    assert not page.locator('#boardChips').is_visible(), "chips do campo voltaram"
    assert not page.locator('#board #fillNote p.fora-lista').is_visible(), "aviso do elenco voltou ao campo tático"
    assert not page.locator('#board #clubRankBrief>.rank-coverage').is_visible(), "aviso de cobertura voltou"
    page.click("[data-nav=players]")
    page.wait_for_function(VISIBLE, arg="#players [data-profile]", timeout=60000)
    assert not page.locator('#marketChips').is_visible(), "microfiltros da lista voltaram"
    name = page.locator("#players [data-profile]:visible").first
    expected = name.inner_text().strip()
    name.click()
    page.wait_for_function("n => { const p = document.querySelector('#profile');"
                           " return p && p.offsetParent && p.innerText.includes(n) }", arg=expected, timeout=60000)
    page.wait_for_function("document.querySelector('#profileContent').getAttribute('aria-busy') === 'false'", timeout=60000)
    page.wait_for_function("!document.querySelector('#profileContent .ht-goal-loader')", timeout=10000)
    assert not page.locator('#profile .panel.confirmar').is_visible(), "confirmar antes da proposta voltou"
    if delayed:
        assert page.evaluate("window.__motionTest.goal"), "ficha assíncrona ficou sem mini-gols"
    for view in ("clubs", "compare", "sources", "board"):
        page.click(f"[data-nav={view}]")
        page.wait_for_function(VISIBLE, arg=f"#{view}", timeout=60000)
    # Compare real players, not only the empty comparison view.
    page.click("[data-nav=players]")
    page.wait_for_function("document.querySelectorAll('#players tbody [data-compare]').length >= 2", timeout=60000)
    page.locator("#players tbody [data-compare]").nth(0).click()
    page.locator("#players tbody [data-compare]").nth(1).click()
    page.click("[data-nav=compare]")
    page.wait_for_function("!!document.querySelector('#comparison table thead') && !!document.querySelector('#comparison table tbody tr')", timeout=60000)
    assert page.evaluate("window.__contentMotion.length === 0"), "títulos ou elementos analíticos ainda foram animados"
    assert page.evaluate("Array.from(document.querySelectorAll('#compare h1,#comparison table,#comparison table thead,#comparison tbody tr')).every(e=>getComputedStyle(e).animationName==='none')"), "tabela de comparação recebeu animação CSS"
    page.click("[data-nav=players]")
    page.wait_for_function("document.querySelectorAll('#players tbody [data-compare][aria-pressed=true]').length >= 2", timeout=60000)
    page.locator("#players tbody [data-compare][aria-pressed=true]").first.click()
    page.locator("#players tbody [data-compare][aria-pressed=true]").first.click()
    defeitos.conferir(page)
    # Desktop and reduced-motion: same real layout, no stranded intro.
    desk = browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
    desk.on("pageerror", lambda e: problems.append(f"desktop erro: {e}"))
    desk.goto(base)
    desk.wait_for_function("!document.querySelector('#ht-motion-intro') && !document.querySelector('main').hidden", timeout=60000)
    for view in ("players", "clubs", "compare", "sources", "board"):
        desk.click(f"[data-nav={view}]")
        desk.wait_for_function(VISIBLE, arg=f"#{view}", timeout=60000)
    assert desk.locator(".halftime-lockup").first.is_visible()
    desk.goto(base + "latam-v100.html")
    desk.wait_for_function("document.querySelector('#results').children.length > 0 && !document.querySelector('#results .ht-goal-loader') && !document.querySelector('#results').textContent.includes('Carregando registros')", timeout=60000)
    browser.close()

assert not problems, "\n".join(problems)
print(f"Site ok: abertura, jogadores, ficha de {expected}, clubes, comparação, dados e defeitos da auditoria")
