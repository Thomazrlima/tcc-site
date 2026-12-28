#!/usr/bin/env python3
"""Gera fichas prontas dos atletas que o shell lista antes do motor. Chamado por build-motor.mjs --fichas.

Quem escreve cada ficha é o próprio motor V178, no contexto padrão (temporada 2026, filtros de fábrica): os
números são os mesmos que ele mostraria. A lista fica presa à versão do motor e dos dados; se algo mudar, o
build descarta as fichas e o shell volta aos skeletons. Tudo é gravado no tcc-dados, que é privado.
"""
import base64, functools, gzip, http.server, json, os, re, shutil, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[1]
DADOS = Path(os.environ.get('HALFTIME_DADOS_DIR', RAIZ.parent / 'tcc-dados')).resolve()
versao = sys.argv[1]
PIXEL = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==')


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def translate_path(self, p):
        rel = p.split('?')[0].lstrip('/') or 'index.html'
        for base in (DADOS / 'dist', RAIZ / 'dist'):
            if (base / rel).is_file(): return str(base / rel)
        return str(RAIZ / 'dist' / rel)


H.extensions_map.update({'.mjs': 'text/javascript', '.webp': 'image/webp'})
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=s.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{s.server_port}/'
telas = json.loads((DADOS / 'src/shell-telas-v178.json').read_text())['views']; busca = json.loads((DADOS / 'src/shell-busca-v178.json').read_text())
chaves = lambda html: list(dict.fromkeys(f'{a}|{b}' for a, b in re.findall(r'data-profile="([^"]+)" data-league="([^"]+)"', html)))
prancheta = chaves(telas['board']); todas = list(dict.fromkeys(prancheta + chaves(telas['players']) + chaves(''.join(r[2] + r[3] for r in busca))))

CAPTURA = """async ([chave,vista])=>{
 const [id,liga]=chave.split('|'),alvo=document.getElementById('profileContent');
 document.querySelector('[data-nav='+vista+']').click();
 await window.motor.abrirFicha(id,liga);
 if(alvo.getAttribute('aria-busy')!=='false'||alvo.querySelector('.skeleton,.ficha-aviso'))return null;
 const abas={};let antes,temporada;
 for(const aba of ['stats','history','market','injury','method','overview']){
  alvo.querySelector('[data-profile-tab="'+aba+'"]').click();
  const c=alvo.cloneNode(true),t=c.querySelector('.profile-tabs');
  abas[aba]=c.querySelector('.profile-grid').innerHTML;t.querySelector('.profile-tab-list').remove();temporada=t.innerHTML;
  while(t.nextSibling)t.nextSibling.remove();t.remove();antes=c.innerHTML;
 }
 return {chave,antes,temporada,abas};
}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport={'width': 390, 'height': 844}); erros = []; p.on('pageerror', lambda e: erros.append(str(e)))
    p.route(lambda u: not u.startswith(base), lambda r: r.fulfill(content_type='image/png', body=PIXEL))
    p.route(base, lambda r: r.fulfill(content_type='text/html', body=re.sub(r'shell-v\d+\.mjs', 'shell-v178.mjs', (RAIZ / 'dist/index.html').read_text())))
    p.goto(base); p.wait_for_function("!document.querySelector('main').hidden"); p.click('[data-nav=players]')
    p.locator('#marketResults [data-profile]:visible').first.click()
    p.wait_for_function("performance.getEntriesByName('ficha:completa').length", timeout=120000)
    destino = DADOS / 'dist/fichas-v178'; shutil.rmtree(destino, ignore_errors=True); destino.mkdir(); aceitas = []; fora = []; total = 0
    for k in todas:
        f = p.evaluate(CAPTURA, [k, 'players'])
        # A ficha não pode depender da tela de onde foi aberta.
        if not f or (k in prancheta and p.evaluate(CAPTURA, [k, 'board']) != f): fora.append(k); continue
        z = gzip.compress(json.dumps(f, ensure_ascii=False, separators=(',', ':')).encode(), 9, mtime=0); total += len(z)
        (destino / (re.sub(r'[^\w-]', '_', k, flags=re.A) + '.json.gz')).write_bytes(z); aceitas.append(k)
    b.close()
assert not erros, erros[:3]
assert len(list(destino.iterdir())) == len(aceitas), 'Colisão de nome de arquivo'
(DADOS / 'src/fichas-v178.json').write_text(json.dumps({'versao': versao, 'chaves': aceitas}, ensure_ascii=False, indent=1) + '\n')
print(f'{len(aceitas)} fichas prontas, {total / 1024:.0f} KB; {len(fora)} ficam com skeleton: {fora[:5]}')
