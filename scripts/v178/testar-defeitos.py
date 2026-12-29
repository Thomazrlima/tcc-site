#!/usr/bin/env python3
"""Defeitos da auditoria V178 que não podem voltar. Chamado por scripts/test-site.py; sozinho usa o site montado."""
import csv
import io
import re

FICHA = "() => { const p = document.querySelector('#profileContent'); return p.offsetParent && p.getAttribute('aria-busy') === 'false' && p.querySelector('.profile-tabs select') }"


def numero(texto):
    return re.search(r"\d+,\d\d", texto)[0]


def ano(p, valor):
    p.eval_on_selector("#boardYear", "(e, v) => { e.value = v; e.dispatchEvent(new Event('change', {bubbles: true})) }", valor)


def conferir(p):
    contagem = lambda: int(p.inner_text("#marketCount").split()[0])
    pronto = lambda: p.wait_for_function("/^\\d/.test(document.querySelector('#marketCount').textContent) && document.querySelector('#marketResults tbody tr')", timeout=60000)

    # Nota da ficha: sempre da temporada aberta.
    p.click("[data-nav=players]"); pronto(); inicial = contagem()
    p.click("#marketFilter"); p.fill("#budget", "3 milhões"); p.fill("#maxAge", "45"); p.click("#applyFilters")
    # Sem nomes no teste: abre as linhas em ordem até achar uma ficha que tenha também 2025.
    for n in range(40):
        lista = p.evaluate("""n => { const r = [...document.querySelectorAll('#marketResults tbody tr')].filter(r => r.querySelector('.score-trigger'))[n];
          const nota = r.querySelector('.score-trigger').innerText; r.querySelector('[data-profile]').click(); return nota }""", n)
        p.wait_for_function(FICHA, timeout=60000)
        assert numero(p.inner_text(".hero-value")) == numero(lista), "ficha de 2026 diverge da lista"
        if p.evaluate("[...document.querySelectorAll('#profileSeason option')].some(o => o.text.startsWith('2025'))"):
            break
        p.click("[data-nav=players]"); pronto()
    else:
        raise AssertionError("nenhuma ficha com 2025 para conferir")
    for temporada in ("2025", "2024"):
        i = p.evaluate("t => [...document.querySelectorAll('#profileSeason option')].find(o => o.text.startsWith(t))?.value", temporada)
        if i is None:
            continue
        p.eval_on_selector("#profileSeason", "(e, v) => { e.value = v; e.dispatchEvent(new Event('change', {bubbles: true})) }", i)
        p.wait_for_function("t => document.querySelector('.hero-value b').textContent === t", arg=temporada)
        topo = p.inner_text(".hero-value")
        assert numero(lista) not in topo and (re.search("OFENSIVO|Sem nota", topo)), f"ficha de {temporada} mostra: {topo}"

    # Simulação: completar preserva quem já estava; limpar pode ser desfeito.
    p.click("[data-nav=board]"); p.click("#clearBoard"); assert p.inner_text("#boardCount") == "0 / 11"
    p.click(".ui-undo"); assert p.inner_text("#boardCount") == "11 / 11", "desfazer não recuperou a prancheta"
    p.click("#clearBoard"); p.click("[data-slot=LE]"); p.click("#boardResults [data-assign]"); p.click("[data-incumbent-assign]")
    simulado = p.inner_text("#slotHint"); p.click("#autoFill")
    assert p.inner_text("#boardCount") == "11 / 11" and p.inner_text("#slotHint") == simulado, "preencher elenco apagou a simulação"
    p.click("#clearBoard"); p.click("#autoFill")

    # Ligas: consultar 2020 e voltar mantém a escolha.
    p.click("[data-nav=players]"); p.fill("#playerSearch", ""); p.click("#marketFilter"); p.fill("#budget", "300 mil"); p.fill("#maxAge", "29"); p.click("#applyFilters")
    ano(p, "2020"); pronto(); p.click("#marketFilter"); p.click("#closeFilter"); ano(p, "2026"); pronto()
    p.wait_for_function("n => parseInt(document.querySelector('#marketCount').textContent) === n", arg=inicial, timeout=20000)

    # Exportação de 2025: a mesma nota da tela, e a busca ignora acento.
    ano(p, "2025"); p.wait_for_function("document.querySelector('#marketYearLabel').textContent === '2025' && document.querySelector('#marketResults .adjusted-score')", timeout=60000)
    tela = p.evaluate("(() => { const r = [...document.querySelectorAll('#marketResults tbody tr')].find(r => r.querySelector('.adjusted-score')); return [r.querySelector('[data-profile]').textContent, r.querySelector('.adjusted-score').textContent] })()")
    with p.expect_download() as d:
        p.click("#export")
    linhas = list(csv.DictReader(io.StringIO(open(d.value.path(), encoding="utf-8-sig").read()), delimiter=";"))
    assert next(x for x in linhas if x["jogador"] == tela[0])["nota"] == numero(tela[1]), "CSV de 2025 diverge da tela"
    p.fill("#playerSearch", "José"); p.wait_for_timeout(800); com = p.inner_text("#marketCount")
    p.fill("#playerSearch", "jose"); p.wait_for_timeout(800); assert p.inner_text("#marketCount") == com, "busca de 2025 depende de acento"
    p.fill("#playerSearch", ""); ano(p, "2026"); pronto()

    # Faixa etária volta atrás; filtro recusa valor inválido e não guarda o erro.
    muda = lambda v: p.eval_on_selector("#marketAge", "(e, v) => { e.value = v; e.dispatchEvent(new Event('change', {bubbles: true})) }", v)
    antes = p.input_value("#maxAge"); muda("u23"); assert p.input_value("#maxAge") == "22"; muda("all"); assert p.input_value("#maxAge") == antes, "faixa etária não voltou"
    p.click("#marketFilter"); p.fill("#minutes", "-5"); p.click("#applyFilters"); assert p.inner_text("#filterError")
    p.click("#closeFilter"); p.click("#marketFilter"); assert not p.inner_text("#filterError"); p.click("#closeFilter")
