#!/usr/bin/env python3
"""Abre o site montado num navegador e percorre o caminho principal. Exige playwright."""
import functools
import http.server
import sys
import threading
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
    page.goto(base)
    page.wait_for_function("!document.querySelector('main').hidden", timeout=30000)
    page.click("[data-nav=players]")
    page.wait_for_function(VISIBLE, arg="#players [data-profile]", timeout=60000)
    name = page.locator("#players [data-profile]:visible").first
    expected = name.inner_text().strip()
    name.click()
    page.wait_for_function("n => { const p = document.querySelector('#profile');"
                           " return p && p.offsetParent && p.innerText.includes(n) }", arg=expected, timeout=60000)
    for view in ("clubs", "compare", "sources", "board"):
        page.click(f"[data-nav={view}]")
        page.wait_for_function(VISIBLE, arg=f"#{view}", timeout=60000)
    defeitos.conferir(page)
    browser.close()

assert not problems, "\n".join(problems)
print(f"Site ok: abertura, jogadores, ficha de {expected}, clubes, comparação, dados e defeitos da auditoria")
