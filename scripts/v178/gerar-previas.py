#!/usr/bin/env python3
"""Refaz as prévias que o shell mostra antes do motor: telas prontas, diálogo de filtros e índice de busca.

Quem escreve é o próprio motor, sem prévia anterior, nos filtros de fábrica. Rode quando mudar o HTML ou o texto:
  node scripts/build-motor.mjs && python3 scripts/v178/gerar-previas.py && node scripts/build-motor.mjs --fichas
Grava tcc-dados/src/shell-telas-v178.json e shell-busca-v178.json (privados) e falha se os totais mudarem.
"""
import functools, http.server, json, os, re, shutil, subprocess, tempfile, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[2]
DADOS = Path(os.environ.get('HALFTIME_DADOS_DIR', RAIZ.parent / 'tcc-dados')).resolve()
TOTAIS = [3552, 3140, 3013, 2511, 2309]
COPIA = """v=>{const node=document.getElementById(v),copy=node.cloneNode(true),live=node.querySelectorAll('input,select');
for(const [i,c] of [...copy.querySelectorAll('input,select')].entries()){const src=live[i],val=src.value;
 if(c.tagName==='SELECT')for(const o of c.options)o.toggleAttribute('selected',o.value===val);
 else{c.setAttribute('value',val);if(c.type==='checkbox'||c.type==='radio')c.toggleAttribute('checked',src.checked);c.toggleAttribute('disabled',src.disabled)}}
return copy.innerHTML}"""


def motor_da_busca(tmp):
    """O mesmo motor, sem limite de linhas e com as chaves de busca expostas, numa cópia descartável."""
    (tmp / 'scripts').mkdir(); shutil.copytree(RAIZ / 'src', tmp / 'src'); shutil.copy2(RAIZ / 'scripts/build-motor.mjs', tmp / 'scripts'); (tmp / 'dist').symlink_to(RAIZ / 'dist')
    d = tmp / 'dados'; (d / 'dist').mkdir(parents=True); (d / 'src').symlink_to(DADOS / 'src')
    for p in (DADOS / 'dist').iterdir():
        if not re.match(r'(engine|shell|startup|fichas|sob-demanda)-', p.name) or 'v178' not in p.name: (d / 'dist' / p.name).symlink_to(p)
    m = tmp / 'src/motor/motor.mjs'; s = m.read_text()
    for de, para in (('let res=distinctClubCandidates([...f.ranked,...f.unscored])', 'let res=([...f.ranked,...f.unscored])'),
                     ('state.marketResults=rs;', 'state.marketResults=rs;window.chavesDaBusca=rs.map(r=>[String(r.id),[r.name,...(r.identityAliases||[])].map(normName)]);'),
                     ('rs.slice(0,state.marketLimit)', 'rs')):
        assert de in s, de
        s = s.replace(de, para)
    m.write_text(s)
    subprocess.run(['node', tmp / 'scripts/build-motor.mjs'], check=True, capture_output=True, env={**os.environ, 'HALFTIME_DADOS_DIR': str(d)})
    return (d / 'dist/engine-v178.mjs').read_text()


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def translate_path(self, p):
        rel = p.split('?')[0].lstrip('/') or 'index.html'
        return next((str(b / rel) for b in (DADOS / 'dist', RAIZ / 'dist') if (b / rel).is_file()), str(RAIZ / 'dist' / rel))


H.extensions_map.update({'.mjs': 'text/javascript', '.webp': 'image/webp'})
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{s.server_port}/'
with tempfile.TemporaryDirectory() as t, sync_playwright() as pw:
    b = pw.chromium.launch(); erros = []

    def abrir(motor=None):
        p = b.new_context(viewport={'width': 1366, 'height': 900}).new_page(); p.on('pageerror', lambda e: erros.append(str(e))); p.set_default_timeout(60000)
        # Foto que falha vira iniciais; aqui toda foto externa "carrega", para a prévia guardar o endereço.
        p.route(lambda u: not u.startswith(base) and u.startswith('http'), lambda r: r.fulfill(content_type='image/svg+xml', body='<svg xmlns="http://www.w3.org/2000/svg"/>'))
        if motor: p.route('**/engine-v178.mjs', lambda r: r.fulfill(content_type='text/javascript', body=motor))
        # Em Comparar o shell não tem prévia e entrega direto ao motor.
        p.goto(base + '?view=compare'); p.wait_for_function("performance.getEntriesByName('live:ready').length&&document.querySelector('#boardCount').textContent==='11 / 11'&&document.querySelector('#boardResults [data-profile]')"); p.click('[data-nav=board]')
        return p

    p = abrir(); vistas = {'board': p.evaluate(COPIA, 'board')}; salvo = p.evaluate('({...localStorage})')
    for v, sel in (('players', '#marketResults tbody tr'), ('clubs', '#clubPanel [data-official-roster-profile]'), ('sources', '.coverage135-kpis strong')):
        p.click(f'[data-nav={v}]'); p.wait_for_selector(sel); vistas[v] = p.evaluate(COPIA, v)
        if v == 'players': total = int(p.inner_text('#marketCount').split()[0])
    kpis = [int(x.replace('.', '')) for x in p.locator('.coverage135-kpis strong').all_inner_texts()[:5]]; assert kpis == TOTAIS, kpis
    p.click('[data-nav=board]'); p.click('#openFilter'); vistas['filterDialog'] = p.evaluate(COPIA, 'filterDialog')
    p = abrir(motor_da_busca(Path(t))); p.click('[data-nav=players]'); p.wait_for_selector('#marketResults tbody tr')
    linhas = p.evaluate("""()=>{const alvo=document.querySelector('#marketResults'),tr=alvo.querySelectorAll('tbody tr'),cards=alvo.querySelector('.market-cards').children;
      return window.chavesDaBusca.map(([id,nomes],i)=>[id,nomes,tr[i].outerHTML,cards[i].outerHTML])}""")
    b.close()
assert not erros, erros[:3]
assert len({x[0] for x in linhas}) == total, (len({x[0] for x in linhas}), total)
grava = lambda nome, v: (DADOS / 'src' / nome).write_text(json.dumps(v, ensure_ascii=False, separators=(',', ':')))
grava('shell-telas-v178.json', {'views': vistas, 'saved': salvo}); grava('shell-busca-v178.json', linhas)
print(f'prévias refeitas: {", ".join(vistas)}; busca com {len(linhas)} recortes de {total} jogadores')
