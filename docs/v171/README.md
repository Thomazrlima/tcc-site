# V171 — cobertura de métricas de goleiro com recorte verificável
28/12/2026. A V170 expôs defesas e taxa em 95/185 e 94/185 recortes com função goleiro. A V171 usa apenas arquivos já presentes no site e dados de candidatos técnicos autorizados; nenhuma nova requisição a provedores. O objetivo é apresentar os indicadores disponíveis e não confundir ausência de métricas com ausência de nota.

- 29 correspondências completas da família de arquivos fotmob-profile-*-v115.json e uma adicional do perfil recuperado score-recovery-v142.json (Raul). Identidade de candidato, ID canônico/de fornecedor, time, club ID, fase, minutos, jogos, papel GK e hash de identidade quando presente conferidos. Há duas fases anteriores (Apertura de 2026), explicitadas como tais; uma identidade com múltiplos clubes (Matheus Cunha) não é tratada como total de um só clube.
- 23 registros adicionais com **apenas defesas/90** verificadas em candidate.detail.values.saves, sem percentual observado: 4 com jogos explícitos no candidato, 3 com exposição no recorte alternativo já validado pelo gate de contagens técnicas, 16 com jogos e minutos do próprio recorte primário FotMob (mesmo ID/time/fase/minutos). Mesma observação da taxa, não o total CBF ou outra fase.
- O quadro usa defesas/90 comum: ESPN = total observado × 90 / minutos daquela observação; FotMob = taxa publicada, sem converter taxa arredondada para total. Percentual só quando existente, não estimado. Prioridade ao recorte ESPN com métrica (inclusive zero observado); o complemento FotMob é usado apenas sem métricas ESPN disponíveis. Ausência é —.
- Na comparação, jogos/minutos de liga continuam separados dos jogos/minutos técnicos. Acrescentados taxa, percentual e total ESPN quando disponível, com fonte/fase junto da coluna. Nenhum total é inferido.

| Liga | GK nos recortes | Defesas V170 | Defesas/90 V171 | % defesas V171 |
|---|---:|---:|---:|---:|
| Brasil A | 52 | 42 | 46 | 44 |
| Brasil B | 41 | 30 | 37 | 31 |
| Argentina | 27 | 17 | 27 | 24 |
| México | 18 | 0 | 17 | 10 |
| Colômbia | 15 | 0 | 15 | 9 |
| Chile | 2 | 2 | 2 | 2 |
| Peru | 4 | 4 | 4 | 4 |
| Uruguai | 26 | 0 | 0 | 0 |
| **Total** | **185** | **95** | **148** | **124** |

Equador e Bolívia não têm recortes com função goleiro neste universo ativo; não inferir cobertura nacional. 148/185 (80%) com taxa /90; 124/185 (67,0%) com ambas, 37 sem taxa e 61 sem percentual. As 53 adições se dividem em 30 completas nas duas métricas e 23 parciais. Não se trata de 53 scores novos.

Exemplos:
- Gabriel Delfim: ESPN 10 j, 900 min, 37 defesas, 3,7/90 e 75,51%.
- Mauro Silveira: FotMob Clausura, 14 j, 1.259 min, 3,1/90, 72,9%, sem total observado.
- Federico Abadía: FotMob Clausura, 19 j, 1.710 min, 4,6/90, percentual e total indisponíveis.
- Carlos Miguel: recorte FotMob verificado, 35j, 3.150 min, 3,2/90, percentual não inferido.

## Testes e invariantes
997 verificações unitárias (papel, dados ausentes, mutações de identidade/fase/clube/time/exposição, provas de jogos, preferência ESPN); auditoria em runtime dos 53 complementos e 185 goleiros. Score-runtime de 3.552 recortes comparado integralmente ao baseline V168; 2.511 scores, 3.140 valores, 3.013 projeções e 2.309 conjuntos mantidos. Não alterar cálculo, elegibilidade, dados brutos, pesos de liga, posição ou preço. Engine-data-v154.json.gz byte idêntico. QA em 320/390/1440: cards de linha intactos, seleção GK, tabela, fontes, valores, comparação de três goleiros, ausência registrada, nenhuma rolagem do documento nem erro JS, recarga quente e fallback wire. Comparação mostra valores de diferentes fases indisponíveis para inferência causal; não destacar um vencedor automático.

Reproduzir keeper-card-v171.mjs, keeper-fm-v171-data.mjs, patch.py, test-keeper171.mjs, audit171.py, qa171.py, compare171.py, warmqa171.py, chart.py com acervo local autorizado. Dados de identidade são derivados da base existente; não redistribuir snapshots brutos ou solicitar nova coleta. Para aumentar cobertura das 37 lacunas restantes ou Uruguai, avaliar fonte autorizada e reconciliar identificadores; não alterar critérios para preenchimento artificial.
