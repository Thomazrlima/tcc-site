#!/usr/bin/env python3
"""Aplica as trocas de texto da V178 e falha, sem gravar nada, se alguma contagem não bater.

Uso:
  python3 scripts/v178/aplicar-trocas.py --raiz DIR                     confere e grava
  python3 scripts/v178/aplicar-trocas.py --raiz DIR --conferir          só confere
  python3 scripts/v178/aplicar-trocas.py --raiz DIR outra-lista.json    usa outra(s) lista(s)
  ... --mapa app-v177.mjs=app-v178.mjs                                  o arquivo mudou de nome
  ... --so app-v177.mjs                                                 só este arquivo da lista (repetível)

DIR é a pasta com os fontes (site montado, ou a pasta wire-src do motor). As contagens valem para o
texto original: as trocas são achadas todas de uma vez, então a ordem na lista não importa e uma
troca nunca age sobre o resultado de outra.
"""
import argparse
import json
import sys
from pathlib import Path

PADRAO = Path(__file__).with_name("trocas.json")
CAMPOS = {"arquivo_fonte", "de", "para", "ocorrencias", "motivo"}


def carregar(caminhos):
    trocas = []
    for caminho in caminhos:
        for i, t in enumerate(json.loads(Path(caminho).read_text("utf-8"))):
            falta = CAMPOS - set(t)
            if falta or not t["de"] or t["de"] == t["para"] or t["ocorrencias"] < 1:
                raise SystemExit(f"{caminho}[{i}] inválida: {sorted(falta) or t['de']!r}")
            trocas.append(t)
    return trocas


def posicoes(texto, de):
    achadas, i = [], texto.find(de)
    while i >= 0:
        achadas.append(i)
        i = texto.find(de, i + len(de))
    return achadas


def aplicar_texto(texto, trocas, nome=""):
    """Devolve (texto novo, erros)."""
    erros, cortes = [], []
    for t in trocas:
        onde = posicoes(texto, t["de"])
        if len(onde) != t["ocorrencias"]:
            erros.append(f"{nome}: esperava {t['ocorrencias']}, achou {len(onde)}: {t['de'][:90]!r}")
        cortes += [(i, i + len(t["de"]), t["para"], t["de"]) for i in onde]
    cortes.sort()
    for a, b in zip(cortes, cortes[1:]):
        if b[0] < a[1]:
            erros.append(f"{nome}: trocas sobrepostas: {a[3][:60]!r} e {b[3][:60]!r}")
    if erros:
        return texto, erros
    partes, fim = [], 0
    for inicio, termino, para, _ in cortes:
        partes += [texto[fim:inicio], para]
        fim = termino
    return "".join(partes) + texto[fim:], []


def executar(raiz, trocas, mapa=None, so=None, gravar=True):
    por_arquivo, erros, novos = {}, [], {}
    for t in trocas:
        if not so or t["arquivo_fonte"] in so:
            por_arquivo.setdefault(t["arquivo_fonte"], []).append(t)
    if not por_arquivo:
        return ["nenhuma troca selecionada"], {}
    for nome, lista in por_arquivo.items():
        caminho = Path(raiz) / (mapa or {}).get(nome, nome)
        if not caminho.is_file():
            erros.append(f"{nome}: arquivo não encontrado em {caminho}")
            continue
        texto, falhas = aplicar_texto(caminho.read_bytes().decode("utf-8"), lista, nome)
        erros += falhas
        novos[caminho] = (texto, sum(t["ocorrencias"] for t in lista))
    if not erros and gravar:
        for caminho, (texto, _) in novos.items():
            caminho.write_bytes(texto.encode("utf-8"))
    return erros, {str(c): n for c, (_, n) in novos.items()}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("listas", nargs="*", default=[PADRAO])
    p.add_argument("--raiz", required=True)
    p.add_argument("--conferir", action="store_true")
    p.add_argument("--mapa", action="append", default=[], metavar="DE=PARA")
    p.add_argument("--so", action="append", default=[])
    o = p.parse_args(argv)
    erros, feitos = executar(o.raiz, carregar(o.listas), dict(m.split("=", 1) for m in o.mapa), o.so, not o.conferir)
    if erros:
        print("Nada foi gravado.\n" + "\n".join(erros), file=sys.stderr)
        return 1
    for caminho, n in feitos.items():
        print(f"{'conferido' if o.conferir else 'gravado'}: {caminho} ({n} substituições)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
