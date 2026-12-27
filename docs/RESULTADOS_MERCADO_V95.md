# V95 — recuperação adicional de avaliações financeiras datadas

O método preserva a última avaliação real até 27/12/2026, aceita 2025 para triagem de 2026 e mantém preços mais antigos apenas para consulta. A chave canônica Transfermarkt continua separada dos aliases CBF/ESPN/AUF, confirmados por identidade, clube e nascimento quando disponível. Nenhuma inferência de preço, taxa de transferência ou mudança de alvo do modelo foi realizada.

| Liga | Vínculos ativos | Preços 2025–26 antes | Depois | Cobertura recente | Qualquer data | ≥900 min com preço recente |
|---|---:|---:|---:|---:|---:|---:|
| BRA1 | 773 | 671 | 690 | 89.3% | 692 | 339/343 |
| BRA2 | 797 | 494 | 526 | 66.0% | 562 | 279/319 |
| URU1 | 680 | 277 | 288 | 42.4% | 290 | 157/264 |
| COL1 | 462 | 305 | 307 | 66.5% | 307 | 221/254 |
| ECU1 | 447 | 296 | 297 | 66.4% | 298 | 181/232 |

Meta solicitada de 95% no total da Série A: **não atingida**. O mínimo seria 735/773; foram recuperados 690 preços recentes (89,3%), restando 45 adicionais para a meta. A cobertura entre os jogadores ≥450 minutos é 462/473 (97,7%), e ≥900 minutos 339/343 (98,8%). A diferença decorre da baixa exposição de numerosos jogadores sem referência financeira, mas não prova ausência universal de avaliações. Entre todas as 83 lacunas após a rodada, 49 correspondem a vínculos com ≤90 minutos. Série B tem 526/797 (66,0%) recentes, 562/797 (70,5%) com qualquer data. Uruguai tem 288/680 (42,4%) recentes e ainda depende de pesquisa adicional de fontes. O recorte AUF inclui o ano completo; não equivale à lista Transfermarkt de um turno da competição.

## Recuperação e rastreabilidade

Foram consultados dados históricos Transfermarkt por salimt e dcaribou, perfis primários indexados, registros CBF e elencos ESPN/AUF. O campo `date_unix` da base salimt é de fato uma data ISO, não um inteiro Unix; o script valida a data corretamente. A base separada [player_latest_market_value.csv](https://github.com/salimt/football-datasets/blob/62ca05786a63f65ebf1220eaa8de6a4ef29abf69/datalake/transfermarkt/player_latest_market_value/player_latest_market_value.csv) tem 69.441 registros e data máxima de 11/09/2025. O histórico dcaribou permanece [congelado até julho/2026](https://github.com/dcaribou/transfermarkt-datasets/discussions/383). Hashes das fontes e contagens estão no JSON agregado. Os perfis comprovam preços específicos de 2026 (Helton Leite €200 mil; Tadeu €900 mil; Airton €500 mil; Biel Fonseca €500 mil); o valor de mercado da própria fonte fica ausente para alguns atletas, inclusive Vagner do Operário. Mantiveram-se conflitos de nascimento sem vínculo automático. O relatório privado contém URLs, identidade de origem, valores, datas e evidências por registro; os dados originais de desempenho permanecem byte-idênticos.

A aplicação usa um índice de aliases verificados e as avaliações reais; não duplica identidades canônicas. O índice de mercado e as projeções experimentais não são recalibrados retroativamente por uma rodada de recuperação de preço observacional: apenas correspondências ainda compatíveis com o preço-base exibem a projeção.
