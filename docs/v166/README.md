# V166 — equivalência de volantes com amostra da Série B ampliada
28/12/2026. Continuação da análise negativa V165. A expansão não alterou a regra de seleção, o alvo congelado, a família de variáveis, a divisão treino/teste por hash do identificador ou os critérios de aprovação. Foram identificados 46 atletas da Série B 2025 por cruzamento de identidade (DOB e nome), clube e aparições entre registros arquivados FotMob e ESPN. Para meias/volantes, 18 consultas pontuais exatas ESPN 2025 (uma já em cache); 8 recortes de teste atuais ESPN recuperados por ID, sem novas coletas FotMob. Foram adicionados 33 recortes-função de treino de 2025 e 13 de teste de 2026, sem interseção de IDs FotMob ou ESPN, sem duplicação atleta–liga–função. A correspondência de clubes usa os 20 participantes de 2025 e seus IDs nos dois provedores. Os documentos brutos permanecem no acervo autorizado.

O alvo é a nota esportiva por função congelada do Halftime, não valor de mercado ou desempenho futuro. Regressão Ridge, escolha de regularização por GroupKFold no treino, comparação com a média de função no treino. O teste é retrospectivo; não é holdout intocado. Critério global anterior: ≥15 treino/≥20 teste, IC bootstrap 95% do delta MAE inteiramente negativo, Spearman ≥0,5, viés absoluto ≤5; também exigir representação de 15 recortes de treino e 15 de teste na Série B para a promoção nesta divisão. **Não ajustar a régua para atingir cobertura.**

| Função ≥900 | treino/teste total | MAE modelo/referência | rho | viés | Série B treino/teste |
|---|---:|---:|---:|---:|---:|
| CM | 37/37 | 6,29/12,59 | 0,917 | +4,50 | 19/14 |
| DM | 35/41 | 8,57/14,88 | 0,864 | +4,55 | 17/15 |

DM Série B: MAE 8,04 vs referência 14,97; rho 0,889; viés +3,84; IC do delta MAE [−10,55; −3,57]. Global IC [−8,96; −3,78]. A ponte de volante passou; meia central ainda abaixo de 15 testes B (14), não promovida. A incerteza permanece relevante (MAE ≈8 pontos), sem calibração de encaixe individual. Não somar fonte ESPN e CBF. Aplicação usa somente seis medidas verificadas, sem imputação no candidato: desarmes/90, interceptações/90, passes certos/90, acerto dos passes, bolas longas certas/90 e acerto de bolas longas. Coeficientes e fórmula em candidates.json; métricas de clube não inferidas. Nenhuma nota produzida para outra função ou exposição abaixo de 900 minutos.

## Três notas gerais recuperadas
- **André Luiz (Londrina):** TM792343, CBF423695, ESPN301608, FM1180676, DOB 22/08/1995; 10/16 jogos de volante. ESPN e FM 16j/1.342min/2G0A; CBF 16j/1.338min/2G. Score 53,53.
- **Zé Lucas (Sport):** TM1365897, CBF731156, ESPN402423, FM1733226, DOB 23/03/2008; 9/14 jogos de volante. ESPN e FM 14j/993min/0G0A; CBF 14j/989min/0G. Score 41,22. Sem misturar com Cruzeiro/BRA1.
- **Willian Oliveira (Sport):** TM252900, CBF334881, ESPN186589, FM450868, DOB 16/05/1993 comprovado com página CBF oficial; 13/15 jogos de volante. ESPN e FM 15j/1.152min/0G2A; CBF 15j/1.150min/0G. Score 57,26. Recorte Coritiba/BRA1 preservado.

Os três registros têm fonte de identidade própria e os seis indicadores completos. Preços e projeções não foram recalculados. Ian Luccas não foi forçado a volante (função observada varia) e Gustavo Barreto tem divergência de clube ESPN/FotMob/CBF (Botafogo-SP vs América-MG), portanto não promovidos. Nenhum valor em falta virou zero.

## QA e cobertura
174 testes negativos de escopo/posição/ID/temporada/contagens, não atribuição de encaixe. Motor real: apenas as três notas mudaram entre 3.552 recortes. Todos os 1.524 recortes brasileiros preservam contagens CBF; a data de nascimento comprovada de Willian foi inserida. 1.263 assistências conhecidas permanecem. Fichas em 390/1440 px verificadas com estatísticas avançadas, passagens de fonte e score geral; cache/fallback em 320/390/1440. 2.511 scores, 3.140 preços, 3.013 projeções, 2.309 completos. Série A 478/750, 478/515 ≥300 min (92,8%); Série B 439/774 e 439/539 ≥300 min (81,4%). Restam 137 BR ≥300 sem nota, 13 ≥900. Preço de mercado não é economia e não equivale a nota. Uruguai permanece sem score técnico.

Reproduzir historical-candidates.py, current-candidates.py, fetch.py/fetch-current.py somente com autorização e se a fonte permitir, expand.py e test.py, candidates.py, patch.py, test-dm.mjs. As consultas podem ser totalmente substituídas pelos snapshots autorizados já existentes, identificados pelos hashes do relatório audit.json. Sem redistribuição dos arquivos brutos.
