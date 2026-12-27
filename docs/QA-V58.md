# V58 — Reconciliação estrutural CBF/ESPN
Coleta incremental (não final): 40 elencos ESPN A/B de 2026; perfis CBF com nome completo, nascimento e ID oficial. O filtro de identidade exige data de nascimento exata e alias/cadastro compatível único no clube e temporada. As relações são persistidas por ID, inclusive se o recorte estatístico não coincidir. A inclusão de estatística exige jogos e gols compatíveis no mesmo clube/liga/temporada. Conflitos não foram somados. O histórico de identidade Transfermarkt foi usado apenas onde nome e nascimento produziam candidato único; dados de jogo de 2025 não foram usados para 2026.
 
| Métrica | V57 | V58 |
|---|---:|---:|
| Identidade ESPN (sem conflito) | 549 | 784 |
| Identidade TM (sem conflito) | 710 | 727 |
| Três identificadores | 359 | 471 |
| Conflitos isolados | 3 | 3 |
| A — assistência conhecida | 331/750 | 348/750 |
| B — assistência conhecida | 137/774 | 202/774 |
| A — valor datado | 407/750 | 411/750 |
| B — valor datado | 233/774 | 234/774 |
| B — idade | 532/774 | 615/774 |
| B — função específica | 316/774 | 322/774 |

O lote adiciona 89 observações CBF/ESPN compatíveis, 17 identidades TM e 259 perfis oficiais. 12 testes de regressão passaram (trajetória, escudos, limites de orçamento, casos e escalações). O resultado não implica score definitivo ou 70% de cobertura em todas as métricas. O teste anterior com pool de candidatos de clubes próprios não basta; validar pool externo comum e amostragem temporal. Coleta Argentina/Peru segue separada.
