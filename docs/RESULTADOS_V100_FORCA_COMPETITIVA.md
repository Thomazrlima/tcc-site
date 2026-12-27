# V100 — não confundir força competitiva com tradução de indicadores

## Problema identificado
O coeficiente estimado por mudança de gols ou assistências do mesmo atleta responde a uma pergunta sobre a portabilidade da taxa observada. Não é uma estimativa causal de qualidade da liga. A seleção de jogadores que se transferem, a função, o clube, a definição de assistência e a cobertura do provedor podem produzir inversões. Exemplos da V99: assistências Série D 1,276 (25 atletas no recorte TM), Equador 1,103 (7 atletas), Bolívia 0,896 (4). Nenhum desses fatores estava em uso no ranking. A comparação proposta exige um índice independente e comum de força competitiva; não se impõe uma ordem numérica por reputação ou gosto.

## Fontes e amostra
ESPN, 115 respostas anuais 2020–2026 com 27.423 registros de eventos brutos, incluindo 3.126 eventos de Libertadores, Sul-Americana, Copa do Brasil, Mundial e Intercontinental; fontes e SHA-256 em league-strength-source-index-v100.json. Jogos da Série D de 2020–2025 via BrazilianFootball/Data, súmulas CBF processadas (commit f843c814c550808ae50cdb01c39680f90a01513a; CC BY 4.0; DOI 10.5281/zenodo.15207727); manifesto e hashes em league-strength-cbf-d-sources-v100.json. Foram filtrados 29.493 jogos distintos, completos, sem disputa de pênaltis/prorrogação explícita. Participantes vinculados por identificadores ESPN e correspondência única normalizada entre nomes oficiais CBF e clubes brasileiros; a evidência de 300 vínculos está no relatório JSON. Não se atribuíram ligas a adversários sem identidade unívoca. Em 2026 ESPN Série C e D não forneceram campeonatos completos; as passagens pela Copa foram vinculadas a clubes CBF com nome único, não se completaram resultados domésticos por estimativa. A amostra de copas para México tem quatro confrontos anteriores a 2026 e um em 2026.

## Modelo e validação
Bradley–Terry regularizado de valor esperado de vitória-equivalente (vitória=1, empate=0,5, derrota=0), efeitos de clube, liga e mando. Os jogos mais antigos têm peso exponencial de meia-vida de três anos. Seleção de penalidades em 2024 com treino 2020–2023; testes temporais em 2025 e 2026, cada um com treino somente até o ano anterior. A força da liga é calculada sobre a média de habilidade dos clubes da temporada completa 2025, equitativamente ponderada, não sobre a magnitude isolada do coeficiente de liga; índice = 2 × fração esperada de vitória-equivalente contra clube médio da Série A em campo neutro. A Série A é exatamente 1; a escala não é rating global nem multiplicador validado para assistência ou gol.

| Teste entre ligas | N | Somente mando (log-loss) | Liga sem efeito de clube | Liga e clube |
|---|---:|---:|---:|---:|
| 2025 | 275 | 0,67890 | 0,64527 | 0,62828 |
| 2026 | 261 | 0,66928 | 0,63740 | 0,62895 |

## A hierarquia brasileira
A Copa do Brasil seleciona clubes e não é amostra aleatória das divisões. O modelo de confrontos estima B 0,657, C 0,704, D 0,448. Não se deve concluir que a C seja superior à B. Em um estudo separado, o mesmo clube em temporadas adjacentes (448 pares, 108 mudanças de divisão), regressão Ridge sobre a fração de pontos inicial e alteração de divisão produziu B 0,861, C 0,835, D 0,742, intervalos bootstrap sobrepostos. O erro médio absoluto em transferências de divisão caiu de 0,06769 para 0,05168 em 2024 e de 0,07859 para 0,06810 em 2025. A seleção de promovidos/rebaixados, regressão à média e alterações de elenco também limitam esta estimativa. Uma terceira versão, com penalidade ancorada nos dados de promoção (pesos 0–1000), não gerou uma hierarquia coerente durante a seleção em 2024. O resultado negativo foi registrado. Não se forçaram separações arbitrárias.

## Matriz de força de clubes (não operacional)

| Liga | Confrontos e clubes | Promoção/rebaixamento | Confrontos de desenvolvimento |
|---|---:|---:|---:|
| BRA1 | 1.000 | 1.0 | 826 |
| BRA2 | 0.657 | 0.8611549934894139 | 191 |
| BRA3 | 0.704 | 0.8346775066239168 | 122 |
| BRA4 | 0.448 | 0.7416440429653743 | 182 |
| ARG | 0.902 | — | 481 |
| MEX1 | 0.756 | — | 4 |
| COL1 | 0.746 | — | 212 |
| CLPD | 0.679 | — | 222 |
| PER1 | 0.549 | — | 180 |
| ECU1 | 0.752 | — | 260 |
| BOL1 | 0.564 | — | 180 |
| URU1 | 0.659 | — | 182 |

## Teste de uso no ranking individual
Testou-se usar o mesmo índice de confrontos como fator de gols e assistências no mesmo conjunto de transferidos do núcleo de 2026. A comparação refaz covariáveis não ligadas à competição no desenvolvimento, fixando os fatores avaliados.

| Indicador | N | Fatores estatísticos V99 | Sem fator | Mesmo índice de força |
|---|---:|---:|---:|---:|
| Gols | 92 | 0,04281 | 0,04141 | 0,05617 |
| Assistências | 66 | 0,04755 | 0,04771 | 0,04818 |

O modelo de força melhora resultados entre clubes, porém não demonstrou melhoria ao multiplicar taxas de atletas. Por isso o índice fica separado da avaliação esportiva e financeira; os pesos experimentais frágeis permanecem fora do motor, e os dados históricos são preservados como estudos. A página de força não expõe antigas traduções como se fossem qualidade competitiva.

## Referências externas e interpretação
O [Opta Power Rankings – junho 2025](https://theanalyst.com/articles/strongest-leagues-in-the-world-opta-power-rankings-june-2025) informou média de 79,4 Brasil A, 78,6 Argentina e 78,5 México, na sua própria escala; comparar ordem é legítimo, dividir diretamente ratings de uma escala proprietária não constitui calibração de jogador. [Metodologia Opta hierárquica Elo](https://theanalyst.com/articles/power-rankings-your-club-ranked). O [ranking CONMEBOL de 2026](https://cdn.conmebol.com/wp-content/uploads/2025/12/Ranking-de-Clubes-CONMEBOL-2026.pdf), emitido 15/12/2025, serve de referência de elite continental, não liga média. A avaliação publicada em 2026 não deve alimentar a previsão de períodos anteriores. É preferível validar uma medida comum de força externa e mantê-la como contexto separado a conceder à Série D um bônus artificial de assistência ou forçar a Bolívia a equivalência com Brasil A.
