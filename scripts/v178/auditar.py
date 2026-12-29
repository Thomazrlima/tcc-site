#!/usr/bin/env python3
"""Compara, registro a registro, os motores V177 e V178 rodando no navegador. Nada é gravado no repositório.

Os dois motores são refeitos das fontes com o mesmo código de extração anexado ao fim; antes disso, o
motor V177 refeito sem extração precisa ser idêntico, byte a byte, ao engine-v177.mjs publicado.
Uso: python3 scripts/v178/auditar.py   (monta o site antes: python3 scripts/build.py)
"""
import functools, hashlib, http.server, json, os, re, shutil, subprocess, tempfile, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[2]
DADOS = Path(os.environ.get('HALFTIME_DADOS_DIR', RAIZ.parent / 'tcc-dados')).resolve()
SITE = RAIZ / '.halftime-build/site'
ESBUILD = Path(os.environ.get('ESBUILD_DIR', '/opt/npm-tools/node_modules')) / 'esbuild/bin/esbuild'
LITERAIS = ['role-repair-v144', 'neutral-score-v145', 'short-score-v148', 'role-calibration-v150', 'residual-v151',
            'finance-recovery-v152', 'espn-role-bridge-v153']
EXTRACAO = r"""
;(()=>{const plano=x=>JSON.stringify(x,(k,v)=>v instanceof Map?{$map:[...v]}:v instanceof Set?{$set:[...v]}:Number.isNaN(v)?'NaN':v??null);
const rank=rankFotmobV105(fotmobRanking,currentPlayers,{mode:'general'}),rec=[...rank.ranked,...rank.unscored];
const linhas=rec.map(r=>{const c=fotmobCandidate(fotmobRanking,r),ref=marketRecord(r,2026,currentMarket.players,asOfHistory),proj=researchForecast(r,2026,ref);return {registro:r,candidato:c||null,preco:ref||null,projecao:proj||null,exibicao:statDisplay(r),goleiro:r.role==='Goalkeeper'?keeperCardSummary(r,statDisplay(r),espn2026,c):null}});
const clubes=[...new Set(currentPlayers.flatMap(r=>r.clubIds||[]))].sort().filter((_,i)=>i%9===0),funcoes=[...new Set(currentPlayers.map(r=>r.role).filter(Boolean))].sort();
const encaixe=clubes.flatMap(id=>{const league=currentClubCatalog.clubs[id]?.league||histMeta(id,2026)?.league;return funcoes.map(role=>{const x=rankFotmobV105(fotmobRanking,currentPlayers.filter(r=>r.role===role),{destination:{clubId:id,league},role,mode:'club'});return [id,role,x.ranked.map(r=>[r.id,r.league,r.fotmobScore])]})});
renderDataCoverage();
window.__auditoria=plano({linhas,encaixe,calibracao2025:leagueCalIndex,calibracao2026:currentCalIndex,tatica:tactical2026,historico2025:data.players,goleiros2025:keepers,estilos:teamStyle,mercado:asOfHistory,clubes:archive,cobertura:document.getElementById('sourceCoverage').innerText})})();
"""


def servir(pasta):
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    H.extensions_map.update({'.mjs': 'text/javascript'})
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(pasta)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{s.server_port}/'


def v177(tmp, extracao):
    w = tmp / 'fonte177'; w.mkdir(exist_ok=True)
    for d in (RAIZ / 'dist', DADOS / 'dist'):
        for p in d.glob('*.mjs'):
            if not re.match(r'(engine-v|shell-|engine-fallback-v)', p.name): shutil.copy2(p, w / p.name)
    for k in LITERAIS:
        p = w / f'{k}-data.mjs'; n = re.match(r'export const (\w+)=', p.read_text())[1]
        p.write_text(f'export const {n}=(await window.loadEngineData()).{n};\n')
    p = w / 'return-pack.mjs'; s = p.read_text().replace('startup-v136-', 'startup-v154-')
    a = "if(typeof p[file]==='string'){const raw=p[file];delete p[file];const item=JSON.parse(raw);"; assert a in s
    p.write_text(s.replace(a, 'if(Object.hasOwn(p,file)){const item=p[file];delete p[file];'))
    p = w / 'engine-fallback-src-v177.mjs'; p.write_text(p.read_text() + extracao)
    out = tmp / 'engine-v177.mjs'
    subprocess.run([ESBUILD, p, '--bundle', '--format=esm', '--minify', f'--outfile={out}'], check=True, capture_output=True)
    return out.read_text()


def v178(tmp, reserva=False):
    # Mesmo build do site, com a extração anexada à fonte numa cópia descartável.
    r = tmp / ('r178r' if reserva else 'r178'); (r / 'scripts').mkdir(parents=True)
    shutil.copytree(RAIZ / 'src', r / 'src'); shutil.copy2(RAIZ / 'scripts/build-motor.mjs', r / 'scripts'); (r / 'dist').symlink_to(RAIZ / 'dist')
    d = r / 'dados'; (d / 'dist').mkdir(parents=True); (d / 'src').symlink_to(DADOS / 'src')
    for p in (DADOS / 'dist').iterdir():
        if not re.match(r'(engine|shell|startup|fichas|sob-demanda)-', p.name) or 'v178' not in p.name: (d / 'dist' / p.name).symlink_to(p)
    with open(r / 'src/motor/motor.mjs', 'a') as f: f.write(EXTRACAO)
    subprocess.run(['node', r / 'scripts/build-motor.mjs'], check=True, capture_output=True, env={**os.environ, 'HALFTIME_DADOS_DIR': str(d)})
    return (d / 'dist' / ('engine-fallback-v178.mjs' if reserva else 'engine-v178.mjs')).read_text()


def rodar(b, base, versao, rotas):
    p = b.new_page(); erros = []; p.on('pageerror', lambda e: erros.append(str(e)))
    html = (SITE / 'index.html').read_text()
    p.route(base, lambda r: r.fulfill(content_type='text/html', body=re.sub(r'shell-v\d+\.mjs', f'shell-{versao}.mjs', html)))
    p.route(lambda u: not u.startswith(base) and u.startswith('http'), lambda r: r.abort())
    for nome, corpo in rotas.items():
        p.route('**/' + nome, (lambda c: lambda r: r.fulfill(content_type='text/javascript', body=c) if c else r.abort())(corpo))
    p.goto(base); p.wait_for_function("!document.querySelector('main').hidden", timeout=60000); p.click('[data-nav=players]')
    p.locator('#marketResults [data-compare]:visible').first.click()
    p.wait_for_function('window.__auditoria', timeout=180000)
    n, passo = p.evaluate('window.__auditoria.length'), 4_000_000
    d = json.loads(''.join(p.evaluate('([i,n])=>window.__auditoria.slice(i,i+n)', [i, passo]) for i in range(0, n, passo))); p.close()
    print(f'  {versao}: {n / 1e6:.0f} MB comparados'); assert not erros, erros
    return d


def diferencas(a, b, onde='', saida=None):
    saida = [] if saida is None else saida
    if type(a) is not type(b) and not (isinstance(a, (int, float)) and isinstance(b, (int, float))): saida.append((onde, a, b))
    elif isinstance(a, dict):
        if list(a) != list(b): saida.append((onde + ':chaves', list(a)[:5], list(b)[:5]))
        for k in a:
            if k in b: diferencas(a[k], b[k], f'{onde}.{k}', saida)
    elif isinstance(a, list):
        if len(a) != len(b): saida.append((onde + ':n', len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)): diferencas(x, y, f'{onde}[{i}]', saida)
    elif a != b: saida.append((onde, a, b))
    return saida


with tempfile.TemporaryDirectory() as t, sync_playwright() as pw:
    t = Path(t)
    assert v177(t, '') == (DADOS / 'dist/engine-v177.mjs').read_text(), 'V177 refeita difere da publicada'
    print('V177 refeita das fontes: idêntica byte a byte à publicada')
    base = servir(SITE); b = pw.chromium.launch()
    ref = rodar(b, base, 'v177', {'engine-v177.mjs': v177(t, EXTRACAO)})
    for rotulo, rotas in (('V178', {'engine-v178.mjs': v178(t)}),
                          ('V178 reserva', {'engine-v178.mjs': None, 'engine-fallback-v178.mjs': v178(t, True)})):
        novo = rodar(b, base, 'v178', rotas); d = diferencas(ref, novo); L = novo['linhas']
        n = dict(recortes=len(L), scores=sum(x['registro']['fotmobScore'] is not None and x['registro'].get('fotmobScore', {}).get('score') is not None for x in L),
                 precos=sum(bool(x['preco'] and (x['preco'].get('value') or 0) > 0) for x in L), projecoes=sum(bool(x['preco'] and x['projecao']) for x in L))
        n['completos'] = sum(bool((x['registro'].get('fotmobScore') or {}).get('score') is not None and x['preco'] and x['projecao']) for x in L)
        print(rotulo, n, '· encaixes', sum(len(x[2]) for x in novo['encaixe']), '· diferenças', len(d), d[:5],
              '· sha256', hashlib.sha256(json.dumps(novo, sort_keys=True).encode()).hexdigest()[:16])
        assert not d and n == dict(recortes=3552, scores=2511, precos=3140, projecoes=3013, completos=2309), n
    b.close()
print('Auditoria aprovada')
