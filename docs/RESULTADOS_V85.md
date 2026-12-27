# V85 — teste ampliado da personalização e projeção financeira

## Encaixe tático: teste de 82 clubes
Aplicaram-se os critérios fixados no V75 a todos os 82 clubes com perfis ESPN de 2026. Para cada par de clubes, função e teto, o conjunto de candidatos é o mesmo e exclui os atletas dos dois clubes. Assim, a diferença não pode resultar da simples exclusão do próprio elenco. 9 funções, 4 tetos (€300 mil, €1 milhão, €3 milhões e €10 milhões), idade 18–29, mínimo 900 minutos, preço datado e função registrada/observada. O modelo usa critérios de desempenho por função e necessidades observadas, não valor financeiro na nota. A sensibilidade original (pesos perturbados) continua no V75.

Dos 119.556 cenários, 7.686 não têm dois candidatos suficientemente documentados em ambos os clubes. Nos 111.870 comparáveis, 69.266 (61,9%) têm ordem diferente entre os cinco primeiros, mas somente 13.986 (12,5%) têm o primeiro atleta diferente. Logo, a personalização existe e é mais forte para centroavante e meia central, porém é fraca para o primeiro colocado em muitas posições. Não se força alteração artificial do ranking quando um atleta domina as métricas observadas.

| Função, teto €3 mi | Pool global | Média de candidatos elegíveis por clube | Ordem diferente | Primeiro diferente |
|---|---:|---:|---:|---:|
| Centroavante | 27 | 23,6 | 93,8% | 53,3% |
| Ponta esquerda | 24 | 10,9 | 63,6% | 0,1% |
| Ponta direita | 25 | 12,8 | 83,7% | 5,8% |
| Meia central | 30 | 10,9 | 86,2% | 31,0% |
| Volante | 40 | 10,9 | 75,9% | 1,0% |
| Zagueiro | 63 | 19,8 | 86,4% | 0,6% |
| Lateral esquerdo | 36 | 13,8 | 69,3% | 1,1% |
| Lateral direito | 41 | 14,8 | 84,1% | 0,0% |
| Goleiro | 20 | 12,8 | 76,5% | 1,3% |

O teste é diagnóstico de comportamento, não comprovação de sucesso em transferências. A amostra é condicionada à cobertura da fonte e não se generaliza para todas as ligas. O resultado negativo para primeiro colocado em várias posições deve constar da defesa, e não ser disfarçado por pesos escolhidos após olhar os resultados. Para uma próxima etapa científica, coletar eventos específicos de funções e medir desempenho pós-transferência em temporadas ainda não vistas; necessidade de dados é mais defensável do que aumentar pesos arbitrariamente. A fronteira observada preço × encaixe e a comparação do titular continuam mais úteis para a decisão do que uma promessa de recuperação financeira.

## Projeção financeira após correção das datas
Reexecutou-se o protocolo da V76 com as datas históricas corrigidas, sem ajuste sobre 2026. Treino ≤2022, escolha 2023, refit ≤2023, calibração 2024, reprodução 2025 e teste observacional 2026 (já analisado agregadamente na V76, portanto repetição, não nova validação independente). A variável resposta é alteração no logaritmo de duas avaliações publicadas, não preço de transferência ou valor intrínseco. Modelo selecionado em 2023: gradient boosting esportivo, hiperparâmetros fixados.

| Modelo, 755 observações 2026 | MAE log alteração | Erro absoluto mediano | Dentro de fator 2 | AP crescimento ≥25% |
|---|---:|---:|---:|---:|
| Persistência (último preço) | 0,2310 | €100.000 | 95,1% | 0,195 |
| Boost apenas mercado/idade/posição/liga | 0,2507 | €196.466 | 95,2% | 0,375 |
| Boost incluindo desempenho | 0,2464 | €184.539 | 94,8% | 0,372 |

O modelo esportivo identifica sinais de crescimento (AP 0,372 versus prevalência 0,195), mas piora o erro monetário frente à persistência. Em 131 atletas originalmente ≤€300 mil, AP 0,540 e precisão no decil superior de 42,9%, versus prevalência de 12,2%; desempenho não prova que a compra de um jogador produzirá lucro. Intervalo calibrado 90% cobre 95,0% do teste, mas limite inferior acima do preço anterior em apenas 0,4%. Portanto, não promover a projeção pontual nem denominar a diferença de “economia”. Preservar preço observado, orçamento real e score de adequação separado. O objetivo de identificar oportunidades continua possível como comparação esportiva condicionada ao orçamento, sem confundir projeção com valor real.

Reprodução: scripts/audit-club-pair-diversity-v85.mjs e scripts/validate-market-growth-v85.py, JSON agregados e gráfico gerado. Nenhum peso modificado em produção; as métricas foram documentadas antes de qualquer eventual novo experimento, e resultados negativos não foram descartados.
