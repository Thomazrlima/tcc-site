#!/usr/bin/env python3
"""Aplica as correções de dados da V178 sobre a versão integrada. Pode ser repetido sem efeito.

  python3 scripts/v178/dados/aplicar.py --fontes CAMINHO/tcc/reproducao/halftime-v104 [--motor src/motor/motor.mjs]

1. liga dist/correcoes-v178.mjs ao motor;  2. extrai o índice sem a correção;  3. recalcula e grava o tcc-dados;
4. extrai com a correção e confere;    5. refaz o manifest.json. Depois disso rode build-motor.mjs --fichas.
"""
import argparse, os, subprocess, sys, tempfile
from pathlib import Path
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument('--fontes', required=True); a.add_argument('--motor', default='src/motor/motor.mjs'); a.add_argument('--saida', help='grava o motor alterado em outro arquivo'); o = a.parse_args()
motor = RAIZ / o.motor; s = motor.read_text()
TROCAS = [
    ("from './fotmob-ranking-v164.mjs';", "from './fotmob-ranking-v178.mjs';"),
    ("import {rankingTechnicalRecords} from './profile-ranking-evidence-v133.mjs';", "import {installCorrecoes178,zerosCartao178,rankingTechnicalRecords} from './correcoes-v178.mjs';"),
    ("installBritez164(fotmobRanking,identityOverlay);", "installBritez164(fotmobRanking,identityOverlay);installCorrecoes178(fotmobRanking,identityOverlay,season139);"),
    ("const statDisplay=r=>displayESPN160(r,verifiedSeasonDisplay(r,presentationRecord(r,fotmobCandidate(fotmobRanking,r),technicalCounts,annualDisplayPolicy)));", "const statDisplay=r=>zerosCartao178(r,displayESPN160(r,verifiedSeasonDisplay(r,presentationRecord(r,fotmobCandidate(fotmobRanking,r),technicalCounts,annualDisplayPolicy))));")]
for de, para in TROCAS:
    if para in s: continue
    if s.count(de) != 1: raise SystemExit(f'Trecho não encontrado uma única vez no motor: {de[:70]}')
    s = s.replace(de, para)
destino = RAIZ / o.saida if o.saida else motor; destino.write_text(s)
with tempfile.TemporaryDirectory() as t:
    rodar = lambda *c: subprocess.run(c, check=True, cwd=RAIZ)
    antes, depois = f'{t}/antes.json', f'{t}/depois.json'
    # A extração sem correções ignora só as trocas acima; o arquivo de dados precisa existir para o import.
    dados = Path(os.environ.get('HALFTIME_DADOS_DIR', RAIZ.parent / 'tcc-dados')) / 'dist/correcoes-v178-data.mjs'
    if not dados.exists(): dados.write_text('export const correcoes178={"candidatos":{},"temporada":{},"perfil":{},"cartao":{}};\n')
    rodar('node', str(AQUI / 'extrair.mjs'), antes, '--sem-correcoes', '--fonte', str(destino))
    rodar(sys.executable, str(AQUI / 'corrigir.py'), '--indice', antes, '--fontes', o.fontes)
    rodar('node', str(AQUI / 'extrair.mjs'), depois, '--fonte', str(destino))
    rodar(sys.executable, str(AQUI / 'comparar.py'), antes, depois)
    rodar(sys.executable, str(AQUI / 'pe.py'), depois)
    rodar('node', str(AQUI / 'test-apresentacao.mjs'))
rodar(sys.executable, str(RAIZ / 'scripts/build.py'), '--manifest')
