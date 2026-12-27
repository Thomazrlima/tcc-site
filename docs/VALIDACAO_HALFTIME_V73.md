# Halftime — auditoria e validação V73 (27/12/2026)

**Estado:** checkpoint de pesquisa; a V72 permanece em produção. Não se promoveu uma estimativa financeira ou um índice tático definitivo com base nesses resultados.

## 1. Dados e escopo

A matriz `data-coverage-matrix-v73.csv` contém 117 recortes de fonte em 84 pares liga×ano (12 ligas, 2020–2026). Os conjuntos CBF, ESPN, AUF oficial e Transfermarkt foram mantidos com chaves persistentes, origem, temporada e escopo de competição; as bases antigas foram preservadas para reprodução, não usadas como substituto silencioso da informação atual. Minutos ausentes, valor sem data comprovada e estatística não fornecida são nulos. A proporção de preços refere-se a atletas com minutos observados, não à população total de inscritos.

| Liga | Ativos com minutos | Preço no ano | Preço + gols + assistências + minutos |
|---|---:|---:|---:|
| Brasil A | 750 | 638 (85,1%) | 397 |
| Brasil B | 774 | 451 (58,3%) | 135 |
| Brasil C | 665 | 8 (1,2%) | 0 |
| Brasil D | 2.729 | 0 (0%) | 0 |
| Argentina | 470 | 402 (85,5%) | 402 |
| Chile | 452 | 314 (69,5%) | 310 |
| Colômbia | 462 | 289 (62,6%) | 281 |
| Equador | 447 | 294 (65,8%) | 289 |
| México | 471 | 361 (76,6%) | 361 |
| Peru | 373 | 245 (65,7%) | 245 |
| Uruguai | 680 | 274 (40,3%) | 0 |
| Bolívia | 498 | 248 (49,8%) | 142 |

Brasil A/B usa o recorte conciliado CBF/ESPN; demais, as vistas primárias. Zero na última coluna significa ausência da combinação, não zero gols/assistências/preço. Série C/D e Uruguai oficial preservam utilidade descritiva, mas não sustentam um ranking econômico ou ofensivo baseado em G+A. Não há evidência para transformar falta de mercado em preço zero. As lacunas históricas mais críticas são Bolívia 2020/2022 e Equador 2020, onde o provedor não retornou as súmulas completas. Conferir também o denominador de partidas da fonte; cobertura de atletas não equivale a cobertura do campeonato.

## 2. Validação esportiva

Hipótese: informações anteriores de idade, função, exposição, produção, competição e estilo do clube de destino ajudam a prever produção **observada** na temporada subsequente. A resposta foi gols + assistências por 90 min entre atletas com ≥450 min em cada temporada, identificados em um clube e uma liga por temporada. Para avaliações de ranking, restringiu-se a atacantes e meias. Os estilos incluem posse, finalizações, finalizações sofridas, precisão de passes e conversão. A identidade do clube de destino é conhecida na tarefa hipotética, mas suas estatísticas são exclusivamente da temporada anterior. O procedimento não estima a probabilidade de jogar 450 min, nem o efeito causal de trocar de clube.

Compararam-se persistência da taxa anterior, regressão Ridge (α=10) com idade/função, competição, estilo e interações de produção×estilo. O pré-processamento foi ajustado exclusivamente nos dados anteriores ao ano avaliado. Seleção pela média de NDCG@5 de 2023/24 em grupos clube de destino×macroposição, ≥3 atletas, pelo menos um resultado positivo. A reprodução de 2025, já conhecida, e a avaliação observacional de 2026 não selecionaram hiperparâmetros. Intervalos de diferenças foram obtidos por reamostragem de clubes (1.000 réplicas).

| Modelo | NDCG@5 2023/24 | 2025 | 2026 | MAE G+A/90 2026 |
|---|---:|---:|---:|---:|
| Persistência | .9320 | .9084 | .9514 | .1411 |
| Idade/função | .9295 | .9127 | .9532 | .1243 |
| Liga | .9306 | .9084 | .9414 | .1245 |
| Liga + estilo (selecionado) | .9340 | .9080 | .9554 | .1214 |
| Interações | .9321 | .9099 | .9550 | .1209 |

O modelo selecionado melhora em 2026 frente ao modelo de liga (+.01395; IC95% [.00103, .03744]), mas não apresenta diferença conclusiva frente à persistência (+.0040; IC95% [−.00035, .01094]). A amostra de 2026 inclui 151 atletas, 27 grupos válidos, 19 clubes; 106 atletas estão nesses grupos. Em 2025, não houve ganho claro. O resultado apoia investigar estilo, não elevar pesos arbitrariamente, não predizer adaptação individual nem afirmar que os rankings contrafactuais por clube são validados.

O experimento de microestatísticas com os pesos táticos publicados anteriormente, mesmas regras e orçamento, encontrou no pool comum Sport/Flamengo/Boca de €3 mi: 9 centroavantes (3 suficientes em cada clube), 10 pontas esquerdas, 15 direitas, 17 meias centrais, 27 volantes, 30 zagueiros (nenhum com todos os critérios essenciais e ≥70% do peso), 11 goleiros (8 suficientes em cada clube). O pool deste teste é recorte Brasil A/B conciliado, não representa a oferta LATAM completa. A ausência impede promover o índice tático como padrão de todos os papéis. Métricas específicas dos goleiros não devem ser substituídas por gols e assistências.

## 3. Valor estimado por desempenho

Separou-se o objetivo esportivo da questão monetária. Um modelo *gradient boosting*, selecionado com treino até 2022 e validação 2023, foi reajustado até 2023; os intervalos conformais foram calibrados em 2024. Foram utilizados dados esportivos da temporada anterior, sem preço anterior ou atual como atributo. A amostra observada de 2026 contém 536 pares com preço datado e desempenho anterior; 557 atletas têm previsão, nem todos têm preço observável. O preço do Transfermarkt é referência de mercado, não custo de transferência nem avaliação intrínseca comprovada.

| Medida 2026 | Modelo esportivo | Último preço observado |
|---|---:|---:|
| Erro absoluto log médio | .685 | .234 |
| Erro absoluto mediano | €449.161 | €100.000 |
| Dentro de um fator 2 | 58,0% | 95,1% |
| Spearman | .857 | .969 |

Entre 97 atletas com preço observado até €300 mil, 93,8% tinham estimativa pontual maior; só 6,2% tinham limite inferior do intervalo nominal de 90% maior que o preço. A seleção por preço baixo cria viés de extremo/regressão à média, não prova subvalorização. A cobertura geral do intervalo em 2026 foi 85,6% (vs. nominal 90%), e a razão mediana limite superior/inferior foi 12,52. A simples persistência de preço supera amplamente a previsão esportiva. Conclusão: manter o valor observado, filtrar orçamento rígido por ano e não transformar diferença de preço em economia. Não publicar ponto estimado do modelo como recomendação definitiva.

Exemplo de aplicação no TCC: comparar o limite de orçamento com preço de mercado realmente datado e analisar separadamente o desempenho e encaixe. Os resultados negativos da modelagem de preço são relevantes: mostram por que a metodologia não deve confundir valor de mercado com qualidade esportiva. O modelo financeiro não teve uso para a nota.

## 4. Reprodução

Executar no checkout com os arquivos privados restaurados pelos manifests V72/V73 e ambiente Python NumPy, Pandas, SciPy, scikit-learn e matplotlib; Node para o experimento de microestatísticas:

```sh
python scripts/audit-data-gate-v73.py
python scripts/validate-market-reference-v73.py
python scripts/validate-club-ranking-v73.py
# O script original grava o relatório sem sufixo; copiar para o artefato V73 antes de atualizar outro.
python scripts/validate-score-2026-holdout.py
node scripts/audit-current-micro-context-v73.mjs
python scripts/report-validation-v73.py
```

Os JSONs de pesquisa preservam seleção, exclusões, denominadores, protocolo, resultados e, quando aplicável, SHA256 das entradas. O gráfico agregado `halftime-auditoria-v73.png` não contém dados individuais. `validation-summary-v73.json` é o resumo agregado adequado ao repositório público; previsões individuais e resultados por clube/atleta ficam no repositório acadêmico privado. As versões anteriores permanecem reproduzíveis. O próximo passo é testar um método de priorização tática por posição com disponibilidade explícita de microdados e revisão de interface, sem confundir a análise de contexto com uma previsão causal.
