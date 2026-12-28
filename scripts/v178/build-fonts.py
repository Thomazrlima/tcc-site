#!/usr/bin/env python3
"""Gera os recortes latinos das fontes da marca. Exige fontTools (pyftsubset).

O arquivo original continua publicado e atende, por unicode-range, os demais caracteres.
Sai em woff porque o módulo brotli, exigido para woff2, não faz parte do ambiente.
"""
import importlib.util
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("css", HERE / "build-css.py")
css = importlib.util.module_from_spec(spec)
spec.loader.exec_module(css)
BRAND = css.DIST / "assets" / "brand"
for name in ("dm-sans-bold", "inter-regular", "inter-bold"):
    source, target = BRAND / f"{name}.woff", BRAND / f"{name}-latin-v178.woff"
    # Só os recursos OpenType que o CSS usa: os padrões do pyftsubset e números tabulares.
    subprocess.run(["pyftsubset", str(source), f"--unicodes={css.LATIN}", "--flavor=woff",
                    "--layout-features+=tnum", "--no-recalc-timestamp", f"--output-file={target}"], check=True)
    print(name, source.stat().st_size, "->", target.stat().st_size)
