#!/usr/bin/env python3
"""Copia um site montado, aplica as trocas e gera de novo o motor da V177 com o texto novo.

Uso: python3 scripts/v178/montar-copia.py ORIGEM DESTINO [lista.json ...]
     (sem lista: só confere que a receita refaz o motor original byte a byte)
Exige esbuild em ESBUILD ou /opt/npm-tools. Não regrava as prévias guardadas no shell.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ESBUILD = os.environ.get("ESBUILD", "/opt/npm-tools/node_modules/esbuild/bin/esbuild")
EXTERNOS = ["role-repair-v144", "neutral-score-v145", "short-score-v148", "role-calibration-v150", "residual-v151",
            "finance-recovery-v152", "espn-role-bridge-v153"]


def empacotar(pasta, saida):
    subprocess.run([ESBUILD, str(pasta / "engine-fallback-src-v177.mjs"), "--bundle", "--format=esm", "--minify",
                    "--log-level=error", f"--outfile={saida}"], check=True)


def gerar(site, fallback, motor):
    """Fallback: tudo embutido. Motor: sete módulos de dados vêm de engine-data-v154.json.gz."""
    empacotar(site, fallback)
    with tempfile.TemporaryDirectory() as tmp:
        w = Path(tmp)
        for p in site.glob("*.mjs"):
            shutil.copyfile(p, w / p.name)
        for k in EXTERNOS:
            p = w / f"{k}-data.mjs"
            nome = re.match(r"export const (\w+)=", p.read_text("utf-8"))[1]
            p.write_text(f"export const {nome}=(await window.loadEngineData()).{nome};\n")
        p = w / "return-pack.mjs"
        s = p.read_text("utf-8").replace("startup-v136-", "startup-v154-")
        de = "if(typeof p[file]==='string'){const raw=p[file];delete p[file];const item=JSON.parse(raw);"
        assert de in s
        p.write_text(s.replace(de, "if(Object.hasOwn(p,file)){const item=p[file];delete p[file];"), "utf-8")
        empacotar(w, motor)


def main():
    origem, destino, listas = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3:]
    if destino.exists():
        raise SystemExit(f"destino já existe: {destino}")
    shutil.copytree(origem, destino)
    alvos = destino / "engine-fallback-v177.mjs", destino / "engine-v177.mjs"
    if not listas:
        originais = [p.read_bytes() for p in alvos]
        gerar(destino, *alvos)
        assert [p.read_bytes() for p in alvos] == originais, "a receita não refaz o motor original"
        print("receita confere: fallback e motor idênticos byte a byte")
        return
    aqui = Path(__file__).resolve()
    novo = aqui.parents[2] / "dist" / "rotulos-v178.mjs"
    if novo.is_file():
        shutil.copyfile(novo, destino / novo.name)
    subprocess.run([sys.executable, str(aqui.with_name("aplicar-trocas.py")), "--raiz", str(destino), *listas], check=True)
    gerar(destino, *alvos)
    print(f"cópia montada em {destino}")


if __name__ == "__main__":
    main()
