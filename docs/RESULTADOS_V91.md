# V91 — recuperação de avaliações de mercado datadas
O objetivo de triagem é identificar jogadores compatíveis com um orçamento e papel, não declarar que o jogador vale mais que o mercado. Preço de mercado é uma avaliação registrada, não taxa de transferência negociada. A estimação acadêmica anterior (incluindo seu alvo congelado de 2025) permanece arquivada, mas a interface operacional não exibe a estimativa antiga enviesada nem a chama de oportunidade de economia.

## Recuperação e temporalidade
A junção utiliza IDs persistentes corroborados entre CBF, ESPN e Transfermarkt ou combinação única de nome normalizado + data de nascimento, com evidência de identidade. As fontes congeladas Transfermarkt via dcaribou (julho/2026) e salimt (outubro/2025) são preservadas; as observações datadas já verificadas na edição V90 são reutilizadas. O script `scripts/enrich-market-asof-v91.py` gera um diretório de saída isolado, sem reescrever os insumos. Hashes das quatro entradas e cobertura por liga, ano, recorte, ativos, preços do ano, anteriores e antigos: `docs/market-asof-coverage-v91.json`. O índice canônico contém somente última observação de cada ano e mantém fonte (7.217 IDs com avaliações). Sete perfis foram verificados diretamente após o segundo cruzamento; os registros com URLs e datas constam em `docs/market-direct-v91.json` e devem ser fornecidos ao script com `--manual docs/market-direct-v91.json`. Datas conflitantes ficam sinalizadas. No site, desempenho e preço não são somados nem imputados; a data de referência é 31/12 do ano escolhido, exceto 2026 (27/12/2026). Para triagem por orçamento, aceita-se a avaliação do ano ou do anterior, com data visível. Preços mais antigos permanecem disponíveis para consulta descritiva, sem comprovar elegibilidade financeira atual. Zero, ausência, conflito não resolvido ou avaliação posterior não são valores utilizáveis.

A tabela abaixo mede registros ativos nas visões principais de 2026, não atletas aleatórios nem somente titulares. Para A/B, a cobertura anterior da interface inclui os preços vindos da coorte CBF/ESPN, não só coluna bruta; não se deve comparar a coluna vazia com o total enriquecido.

| Liga | Ativos | Antes | Última avaliação | 2025–26 | ≤2024 |
|---|---:|---:|---:|---:|---:|
| ARG | 470 | 402 | 412 | 406 | 6 |
| BOL1 | 498 | 248 | 253 | 253 | 0 |
| BRA1 | 773 | 661 | 673 | 671 | 2 |
| BRA2 | 797 | 467 | 532 | 494 | 38 |
| BRA3 | 665 | 8 | 154 | 72 | 82 |
| BRA4 | 2729 | 0 | 114 | 21 | 93 |
| CLPD | 452 | 314 | 324 | 323 | 1 |
| COL1 | 462 | 289 | 305 | 305 | 0 |
| ECU1 | 447 | 294 | 297 | 296 | 1 |
| MEX1 | 471 | 361 | 373 | 371 | 2 |
| PER1 | 373 | 245 | 250 | 250 | 0 |
| URU1 | 680 | 274 | 279 | 277 | 2 |

As Séries C e D continuam descritivas: a cobertura financeira não sustenta uma recomendação comparável. A página de participantes do [Transfermarkt Série C](https://www.transfermarkt.com.br/campeonato-brasileiro-serie-c/teilnehmer/pokalwettbewerb/BRA3) e [Série D](https://www.transfermarkt.com.br/campeonato-brasileiro-serie-d/teilnehmer/pokalwettbewerb/BRA4) mostra lacunas também na própria fonte. A recuperação não completa avaliações jamais publicadas. O índice de 2026 permite consultar um preço antigo, mas não o transforma em preço novo. A coorte de treino e alvos originais não foram alterados pelos preenchimentos da apresentação. A auditoria de modelo utiliza somente preços realmente publicados no horizonte alvo.

## Verificação
42 testes direcionados passaram antes da publicação; testes as-of incluem ano anterior, conflito de data, orçamento, data futura e preço antigo. Comparação de arrays confirma que as colunas de identidade de origem, clube, minutos, jogos, gols, assistências, posição e retrato da visão de partida não foram substituídas por causa do preço. Nos elencos históricos, as mudanças se restringem ao campo de avaliação datada. Não se alegou recuperação de valores de transferência.
