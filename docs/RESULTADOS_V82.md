# Halftime V82 — fechamento da recuperação de dados e validação temporal exploratória

O inventário cobre 84 combinações (12 ligas × 7 anos) e 137 vistas de fonte. Uma combinação inventariada não implica cobertura integral. Cada vista explicita fonte, escopo, denominador de observações ativas, minutos, jogos, posições, gols, assistências e avaliações datadas. Não se somam as vistas porque os mesmos atletas podem estar em diferentes recortes. A matriz CSV contém todos os denominadores, inclusive alternativos e arquivados.

**Recuperação histórica.** México, 2020–25: 250/261, 328/341, 333/342, 333/341, 339/340, 334/340 partidas verificadas. Colômbia, 2020–25: 223/233, 406/411, 439/452, 439/452, 416/432, 353/364. Equador, 2021–25: 230/242, 240/242, 240/242, 239/240, 310/312. A regra de promoção exige ≥90% em cada clube; vistas que não passam permanecem alternativas. Bolívia 2023: 361/361 partidas consultadas, 0/361 com escalações em súmula, apesar de o calendário anunciar boxscoreAvailable. Também foram documentadas ausências em 2020, 2022, 2024, 2025 e cobertura parcial 2021/26; não há base para imputar exposição. Preservam-se as fontes anteriormente disponíveis.

**Calendário financeiro.** A amostra histórica tinha 426 referências de 2021 em perfis exibidos como 2020, devido ao período de referência originalmente adotado na pesquisa. Consultaram-se snapshots públicos documentados do Transfermarkt por identificador persistente e data. Recuperaram-se 388 avaliações de 2020: Brasil A 344, Brasil B 21, Argentina 17, Chile 6. Excluíram-se 38 datas de outro ano sem avaliação observada no recorte. Cobertura datada na amostra Brasil A 2020 passou de 15/382 para 359/382; Brasil B 145/180 para 166/180. Não se altera a amostra acadêmica congelada ou se reaproveita uma avaliação futura como dado retroativo. A atualização é exclusiva da referência exibida na ficha, com SHA das fontes e método versionados. 4.443 biografias; nenhum registro com data de preço fora do ano selecionado.

## Cobertura monetária 2026

| Liga | Ativos com avaliação datada | % |
|---|---:|---:|
| Brasil A | 638/750 | 85,1 |
| Brasil B | 451/774 | 58,3 |
| Brasil C | 8/665 | 1,2 |
| Brasil D | 0/2729 | 0 |
| Argentina | 402/470 | 85,5 |
| Chile | 314/452 | 69,5 |
| Peru | 245/373 | 65,7 |
| México | 361/471 | 76,6 |
| Colômbia | 289/462 | 62,6 |
| Equador | 294/447 | 65,8 |
| Bolívia | 248/498 | 49,8 |
| Uruguai | 274/680 | 40,3 |

Os denominadores brasileiros A/B correspondem à coorte consolidada CBF–ESPN; outros recortes são de partidas ou fases, não necessariamente temporada completa. As séries C e D permanecem descritivas, não se anuncia valor estimado nem candidatura dentro de orçamento sem preço observado. Os números não satisfazem a meta de 70% em todas as ligas; a ausência de uma fonte ampla verificável é limitação explícita. O universo de atletas sem avaliação não é equivalente ao universo de atletas com valor zero. A comparação de ligas ou a incidência de oportunidades fica condicionada à cobertura e à seleção amostral.

## Validação após recuperação histórica (protocolo fixo)

Repete-se o protocolo V77, agora usando as observações recuperadas 2020–2025, sem ajustar parâmetros ao teste 2026. Para gols, 6.720 pares de treino e 777 transferências; assistências, 6.491 e 715. Identidade persistente, macroposição idêntica, ≥450 minutos em cada temporada, ≥90% de cobertura por clube, ajuste pela idade e exposição; Ridge com alpha=10 fixo, bootstrap por atleta, teste temporal estrito e análise de sensibilidade dos recortes parciais.

| Teste estrito 2026 | n | MAE anterior | MAE sem liga | MAE com liga |
|---|---:|---:|---:|---:|
| Gols | 621 | 0,067887 | 0,056639 | 0,056722 |
| Transferências (gols) | 107 | 0,066068 | 0,045113 | 0,045733 |
| Assistências | 508 | 0,057650 | 0,050366 | 0,050318 |
| Transferências (assist.) | 75 | 0,050513 | 0,046366 | 0,045959 |

Os fatores de gols exploratórios Brasil B 0,943, Argentina 0,927, Chile 0,833, Colômbia 0,919, Equador 0,897, México 1,020, Peru 0,738. Para assistências a rede não conecta Equador ou Uruguai; Bolívia não tem observações elegíveis. O resultado de gols não melhora MAE ao adicionar fator; assistências têm diferença pequena. Os ICs novos de Colômbia, México e Equador incluem 1. Não são pesos universais, nem evidência causal de qualidade de liga. Os cinco domínios com ranking já validado permanecem consultáveis; outros descritivos. Não usar resultados vistos em 2026 para otimizar hiperparâmetros. A estimativa monetária anterior continua rejeitada por não superar persistência; não se denomina a diferença entre previsão e preço como economia.

## Reprodução e defesa
Arquivos: auditorias por ano, data-coverage-matrix-v77.csv, calendar-history-market-v82.json, extended-league-translation-v82.json, scripts de coleta, reconstrução, controles de identidade, validação e gráfico. A figura usa uma vista de cada liga/ano; números no denominador mostram por que 100% de um pequeno recorte não prova completude. Testes de integridade/temporalidade preservam ausentes como nulos e exigem preço do ano correto. A base congelada acadêmica permanece separada e os resultados exploratórios não substituem os experimentos originais. Na defesa, separar coleta, critérios de elegibilidade, dados descritivos, experimentos estatísticos, resultados negativos e limites de generalização.
