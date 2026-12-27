# V98 — projeção independente do clube
A V97 descartava todo atleta com mais de um registro de competição em 2026. Foram localizados 51 atletas com dois registros distintos de liga (Série A e B), ligados por identificador persistente, dos quais 47 tinham identidade canônica, avaliação de 2026, idade e contexto suficientes. O Perotti é um exemplo: 2.886 minutos no Sport e 19 na Chapecoense, preço observado de €900.000 em 19/05/2026. Não se somaram estatísticas com denominadores distintos nem se imputaram assistências faltantes.

O modelo de projeção esportiva original foi reproduzido integralmente: 713 projeções idênticas, erro de reprodução zero. Foi avaliada a extensão por média ponderada em log da previsão de passagens com dados suficientes (cobertura ≥80% da exposição). Apenas seis atletas atendiam a esse critério; o MAE logarítmico dos transferidos foi pior que persistência em 2024, 2025 e 2026. Portanto, empregou-se, para TODOS os 47 transferidos com dados adequados, uma variante explicitamente exploratória baseada na última avaliação, recência, idade, macroposição e liga com mais minutos, sem imputação de desempenho. Seleção entre ridge/Huber/mediana/histmedian e fatores de encolhimento em 2023, refinamento até 2023, calibração em 2024. A variante escolhida foi regressão de mediana com encolhimento 0,5.

| Ano de avaliação retrospectiva dos transferidos | N | MAE log mercado | MAE log persistência | Intervalo contém valor |
|---|---:|---:|---:|---:|
| 2024 | 12 | 0,2136 | 0,2154 | 83,3% |
| 2025 | 9 | 0,2454 | 0,2376 | 88,9% |
| 2026 | 14 | 0,2157 | 0,2175 | 85,7% |

Amostras pequenas e resultados mistos: não comprovam superioridade robusta à persistência nem valor de negociação. O modelo é descrito na ajuda, não interfere no ranking esportivo ou orçamento. Quatro transferidos não receberam projeção (três identidades canônicas não confirmadas; um sem avaliação observada). 760 atletas no total, com o mesmo identificador/valor atribuído às duas passagens. Perotti: €863.000 projetados, diferença −€37.000; intervalo exploratório €518.000 a €1.439.000.

Na prancheta, o candidato é excluído se seu identificador constar do clube de referência em qualquer passagem no ano selecionado. Isso não elimina seu cadastro ou sua consulta global. Os 21 testes focados passaram, incluindo a preservação das 713 previsões anteriores, os 47 vínculos, a projeção temporal e a exclusão de clubes distintos.
