#!/usr/bin/env python3
"""Monta o site completo: código deste repositório + dados do repositório privado tcc-dados.

Uso:
  python3 scripts/build.py               monta em .halftime-build/site
  python3 scripts/build.py --serve       monta e abre em http://127.0.0.1:8080
  python3 scripts/build.py --manifest    refaz o manifest.json do tcc-dados após uma alteração

Os dados são procurados em HALFTIME_DADOS_DIR, depois em ../tcc-dados e, por fim,
clonados de HALFTIME_DADOS_URL para .halftime-cache/tcc-dados.
"""
import argparse
import functools
import hashlib
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".halftime-cache" / "tcc-dados"
OUT = ROOT / ".halftime-build" / "site"
DATA_URL = os.environ.get("HALFTIME_DADOS_URL", "https://github.com/Thomazrlima/tcc-dados")


def git(*args):
    subprocess.run(["git", *args], check=True)


def data_dir():
    configured = os.environ.get("HALFTIME_DADOS_DIR")
    if configured:
        path = Path(configured).resolve()
        if not (path / "manifest.json").is_file():
            raise SystemExit(f"HALFTIME_DADOS_DIR não contém manifest.json: {path}")
        return path
    sibling = ROOT.parent / "tcc-dados"
    if (sibling / "manifest.json").is_file():
        return sibling
    try:
        if (CACHE / ".git").is_dir():
            git("-C", str(CACHE), "fetch", "-q", "--depth", "1", "origin", "main")
            git("-C", str(CACHE), "reset", "-q", "--hard", "FETCH_HEAD")
        else:
            CACHE.parent.mkdir(parents=True, exist_ok=True)
            git("clone", "-q", "--depth", "1", "--branch", "main", DATA_URL, str(CACHE))
    except subprocess.CalledProcessError:
        raise SystemExit("Não foi possível baixar o tcc-dados. Ele é privado: confira o seu acesso no GitHub.")
    return CACHE


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_manifest(source):
    files = {p.relative_to(source).as_posix(): digest(p)
             for p in sorted((source / "dist").rglob("*")) if p.is_file()}
    path = source / "manifest.json"
    current = json.loads(path.read_text("utf-8"))
    current["files"] = files
    path.write_text(json.dumps(current, indent=0, ensure_ascii=False), "utf-8")
    print(f"manifest.json atualizado: {len(files)} arquivos")


def safe(name):
    parts = PurePosixPath(name).parts
    return len(parts) > 1 and parts[0] == "dist" and ".." not in parts


def build(source):
    files = json.loads((source / "manifest.json").read_text("utf-8"))["files"]
    staging = OUT.with_name("site.tmp")
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True)
    # Só o que está versionado (ou é novo e não ignorado) entra: sobras locais não vazam para o site.
    listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "-co", "--exclude-standard", "dist"],
                            check=True, capture_output=True).stdout.decode().split("\0")
    public = [n for n in listed if n and (ROOT / n).is_file()]
    for name in public:
        target = staging / PurePosixPath(name).relative_to("dist")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    bad = []
    for name, expected in files.items():
        origin = source / name
        if not safe(name) or not origin.is_file() or digest(origin) != expected:
            bad.append(name)
            continue
        target = staging / PurePosixPath(name).relative_to("dist")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origin, target)
    if bad:
        shutil.rmtree(staging)
        raise SystemExit(f"{len(bad)} arquivo(s) do tcc-dados ausentes ou diferentes do manifesto, ex.: {bad[:3]}")
    check_entry(staging)
    shutil.rmtree(OUT, ignore_errors=True)
    staging.rename(OUT)
    print(f"Site montado em {OUT.relative_to(ROOT)}: {len(public)} arquivos públicos + {len(files)} de dados")


def check_entry(site):
    html = (site / "index.html").read_text("utf-8")
    refs = {r.split("?")[0] for r in re.findall(r'(?:src|href)="\./([^"#]+)', html)}
    missing = sorted(r for r in refs if not (site / r).is_file())
    if missing:
        raise SystemExit(f"index.html aponta para arquivos que não existem: {missing}")


def serve(port):
    handler = http.server.SimpleHTTPRequestHandler
    handler.extensions_map.update({".mjs": "text/javascript", ".webp": "image/webp"})
    print(f"http://127.0.0.1:{port}", flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(handler, directory=str(OUT))).serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--manifest", action="store_true")
    options = parser.parse_args()
    source = data_dir()
    if options.manifest:
        write_manifest(source)
        sys.exit()
    build(source)
    if options.serve:
        serve(options.port)
