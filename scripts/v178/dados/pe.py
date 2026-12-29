#!/usr/bin/env python3
"""Gera dist/pe-dominante-v178.json no tcc-dados: {id: right|left|both}, só dos jogadores de 2026 cuja biografia já tem o dado."""
import json, os, sys
from pathlib import Path
D = Path(os.environ.get('HALFTIME_DADOS_DIR', Path(__file__).resolve().parents[3].parent / 'tcc-dados')).resolve() / 'dist'
ids = {r['id'] for r in json.loads(Path(sys.argv[1]).read_text())['rows']}; b = json.loads((D / 'biographies.json').read_text())['players']
o = {i: b[i]['foot'] for i in sorted(ids) if (b.get(i) or {}).get('foot') in ('right', 'left', 'both')}
(D / 'pe-dominante-v178.json').write_text(json.dumps(o, separators=(',', ':')) + '\n'); print('pé dominante', len(o), 'de', len(ids))
