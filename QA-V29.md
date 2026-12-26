# V29 — QA, 26/12/2026
- Sport Série B 2026: 4-4-1-1, XI 11/11, todos os 11 retratos carregados no navegador após selecionar clube. A ficha Perotti mostrou Sport 2026 (37, 2.886, 15, assistências nulas), e histórico Chapecoense 2025 com 21, 602, 4, 0. Captura móvel 390px sem sobreposição visível.
- Palmeiras 2026: 3-4-2-1, XI 11/11; não inventa retratos de identidades não vinculadas.
- Validação automática: node --check dist/app.mjs; scripts/test-2026-xi.mjs; scripts/test-historical-rosters.mjs; scripts/test-league-calibration.mjs; scripts/test-identity-2026.mjs.
- Métricas, regras, fontes e lacunas em docs/identity-2026/README.md. Preservadas as bases originais e as limitações temporais do ranking.
