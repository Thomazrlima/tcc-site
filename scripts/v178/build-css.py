#!/usr/bin/env python3
"""Gera dist/halftime-v178.css a partir das folhas originais, na mesma ordem da cascata,
e atualiza o <style id="critical"> de dist/index.html.

  python3 scripts/v178/build-css.py           gera o arquivo
  python3 scripts/v178/build-css.py --check   falha se o arquivo estiver desatualizado ou se
                                              uma classe listada em MORTAS passou a ser usada

As folhas originais não são alteradas: páginas antigas ainda as usam. Só sai o que depende
exclusivamente de uma classe em MORTAS (ausente do HTML e de todo o JS do shell e do motor).
"""
import base64
import gzip
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DIST = ROOT / "dist"
SITE = ROOT / ".halftime-build" / "site"
OUT = DIST / "halftime-v178.css"
# Mesma ordem dos <link> da V177; a folha nova fecha a cascata.
SHEETS = [DIST / n for n in (
    "style.css", "visual.css", "halftime.css", "halftime-layout-v97.css", "profile-refactor-v108.css",
    "score-integration-v108.css", "historical-overlay-v116.css", "presentation-v131.css",
    "league-picker-v133.css", "keeper-market-v170.css", "percentile-readout-v176.css")] + [HERE / "interface.css"]
INDEX = DIST / "index.html"
# Tudo o que aparece antes de o aplicativo rodar.
INICIAL = set("""html body main header footer button svg img a b i p small h1 div root before after not is .topbar .topnav .nav-on .nav-icon
.brand .halftime-brand .halftime-lockup .brand-visually-hidden .ui-feedback #uiFeedback #shell #countCompare .hidden .sr-only""".split())
MORTAS = set("""brand-icon brand-wordmark calibrated-badge candidate-actions candidate-context candidate-finance
candidate-latest candidate-price candidate-value club-numbers club-selector club-table compact-calibration coverage-any
coverage-card coverage-dominant coverage-fine coverage-grid coverage-heading coverage-kpis coverage-minor
coverage-no-track coverage-notes coverage-participation coverage-residual coverage-scope-label coverage-scope-note
coverage-tag coverage-total coverage-track coverage-track-title coverage-unavailable finance-strip forecast-help
forecast-range forecast-table-range gap-color header-right latest-chip latest-over-budget league-tabs live-dot
margin-cell market-budget-edit market-gap market-index-label market-score-line negative positive roster-open-profile
score-caption score-intro score-limit score-link score-method section-header single-current specific
specific-qualified stats-table tech-source-link unlinked-note valuation-method value-grid value-history-help""".split())
TOKEN = re.compile(r"""/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|[^"'/]+|/""", re.S)
# A fonte foi dividida: o recorte latino carrega sempre, o arquivo integral só para outros caracteres.
LATIN = "U+0000-024F,U+1E00-1EFF,U+2000-206F,U+2070-209F,U+20A0-20CF,U+2100-214F,U+2190-21FF,U+2200-22FF,U+25A0-25FF,U+2700-27BF"
REST = "U+0250-1DFF,U+1F00-1FFF,U+20D0-20FF,U+2150-218F,U+2300-259F,U+2600-26FF,U+27C0-10FFFF"


def tidy(css):
    """Tira comentários e espaços redundantes; o conteúdo de strings fica intacto."""
    parts = []
    for token in TOKEN.findall(css):
        if token.startswith("/*"):
            parts.append(" ")
        elif token[0] in "\"'":
            parts.append(token)
        else:
            parts.append(re.sub(r"\s*([{};,])\s*", r"\1", re.sub(r"\s+", " ", token)))
    return re.sub(r"\s*([{};])\s*", r"\1", "".join(parts)).replace(";}", "}").strip()


def split(css):
    """Separa em regras de primeiro nível: (prelúdio, corpo)."""
    depth, start, brace, quote = 0, 0, 0, ""
    for i, c in enumerate(css):
        if quote:
            quote = "" if c == quote and css[i - 1] != "\\" else quote
        elif c in "\"'":
            quote = c
        elif c == "{":
            depth += 1
            brace = i if depth == 1 else brace
        elif c == "}":
            depth -= 1
            if depth < 0:
                raise SystemExit(f"Chave sobrando: {css[max(0, i - 80):i + 1]}")
            if depth == 0:
                yield css[start:brace].strip(), css[brace + 1:i].strip()
                start = i + 1
    if depth or css[start:].strip():
        raise SystemExit(f"CSS incompleto: {css[start:][:120]}")


def commas(selectors):
    """Divide a lista de seletores sem quebrar :is(a,b) nem [x="a,b"]."""
    parts, depth, start = [], 0, 0
    for i, c in enumerate(selectors):
        depth += (c in "([") - (c in ")]")
        if c == "," and depth == 0:
            parts.append(selectors[start:i])
            start = i + 1
    return parts + [selectors[start:]]


def dead(selector):
    # Dentro de :not/:is/:where/:has a classe ausente não impede a regra de valer.
    previous = None
    while previous != selector:
        previous, selector = selector, re.sub(r":(?:not|is|where|has)\((?:[^()]|\([^()]*\))*\)", "", selector)
    return bool(set(re.findall(r"\.([A-Za-z_][\w-]*)", selector)) & MORTAS)


def prune(css):
    out = []
    for head, body in split(css):
        if head.startswith(("@media", "@supports", "@container")):
            body = prune(body)
            if body:
                out.append(f"{head}{{{body}}}")
        elif head.startswith("@"):
            out.append(f"{head}{{{body}}}")
        else:
            alive = [s for s in commas(head) if not dead(s)]
            if alive and body:
                out.append(f"{','.join(alive)}{{{body}}}")
    return "".join(out)


def fonts(css):
    """Cada @font-face vira recorte latino + arquivo integral para o resto."""
    def swap(match):
        face = match.group(0)
        found = re.search(r'([\w-]+)\.woff"', face)
        if not found:
            return face
        name = found.group(1)
        if not (DIST / f"assets/brand/{name}-latin-v178.woff").is_file():
            raise SystemExit(f"Falta o recorte de {name}: rode scripts/v178/build-fonts.py")
        latin = face.replace(f"{name}.woff", f"{name}-latin-v178.woff")
        return f"{latin[:-1]};unicode-range:{LATIN}}}{face[:-1]};unicode-range:{REST}}}"
    return re.sub(r"@font-face\{[^}]*\}", swap, css)


def critical(css):
    """Regras do cabeçalho e do esqueleto, para a primeira pintura não esperar a folha inteira."""
    out = []
    for head, body in split(css.replace("\n", "")):
        if head.startswith(("@media", "@supports")):
            body = critical(body)
            if body:
                out.append(f"{head}{{{body}}}")
        elif head.startswith("@font-face"):
            if f"unicode-range:{REST}" not in body:
                out.append(f"{head}{{{body}}}")
        elif head.startswith("@keyframes"):
            if head.split()[1] in ("skeleton", "boot-slow", "boot-pulse"):
                out.append(f"{head}{{{body}}}")
        elif not head.startswith("@"):
            keep = [s for s in commas(head) if inicial(s)]
            if keep:
                out.append(f"{','.join(keep)}{{{body}}}")
    return "".join(out)


def inicial(selector):
    if re.search(r":(hover|active|has|focus)", selector):
        return False
    bare = re.sub(r"\[[^\]]*\]|::?[a-z-]+", " ", selector)
    names = re.findall(r"[.#]?[A-Za-z_][\w-]*", bare)
    return all(n in INICIAL or n.startswith((".boot", ".skeleton")) for n in names)


def page(css):
    html = INDEX.read_text("utf-8")
    new, n = re.subn(r"(<style id=\"critical\">).*?(</style>)", lambda m: m[1] + critical(css) + m[2], html, flags=re.S)
    if n != 1:
        raise SystemExit('index.html precisa de um <style id="critical">')
    return html, new


def render():
    # Uma folha por vez: chave sem par numa folha não pode engolir a seguinte.
    return "\n".join(fonts(prune(tidy(p.read_text("utf-8")))) for p in SHEETS) + "\n"


def used_dead():
    names = [p for p in SITE.glob("*") if re.fullmatch(r"(index\.html|(shell|engine|engine-fallback(-src)?|app|interface)-v17[78].*\.mjs)", p.name)]
    if not names:
        raise SystemExit("Rode antes python3 scripts/build.py")
    text = ""
    for path in names:
        raw = path.read_text("utf-8")
        text += raw
        for blob in re.findall(r'"(H4sI[A-Za-z0-9+/=]{400,})"', raw):
            text += gzip.decompress(base64.b64decode(blob)).decode("utf-8")
    return sorted(c for c in MORTAS if re.search(rf"(?<![\w-]){re.escape(c)}(?![\w-])", text))


if __name__ == "__main__":
    css = render()
    if "--check" in sys.argv:
        again = used_dead()
        if again:
            raise SystemExit(f"Classes dadas como mortas voltaram a ser usadas: {again}")
        if OUT.read_text("utf-8") != css:
            raise SystemExit("dist/halftime-v178.css está desatualizado")
        old, new = page(css)
        if old != new:
            raise SystemExit("O CSS crítico de dist/index.html está desatualizado")
        print("halftime-v178.css confere")
    else:
        OUT.write_text(css, "utf-8")
        INDEX.write_text(page(css)[1], "utf-8")
        print("CSS crítico:", len(critical(css).encode()), "bytes")
        raw = sum(p.stat().st_size for p in SHEETS)
        print(f"{raw} -> {len(css.encode())} bytes; gzip {len(gzip.compress(css.encode()))}")
