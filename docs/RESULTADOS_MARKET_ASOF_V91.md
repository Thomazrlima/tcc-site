# Cobertura financeira as-of — V91

Data de referência: 27/12/2026. Para temporadas anteriores, corte no encerramento do respectivo ano civil. Não se trata de nova avaliação; preço é a última observação real até o corte. Valores do ano anterior podem entrar no filtro de orçamento, mais antigos só na consulta com data explícita. O modelo financeiro deve usar apenas alvos genuinamente observados no ano, e jamais o carry-forward como rótulo de treinamento.

## Cobertura atual (jogador–clube ativo no recorte primário)

Contagens por vínculo, não atletas distintos. Na Série A e B, a interface V90 já consultava o índice canônico: o antes efetivo era 661/773 e 467/797, respectivamente, apesar de os arquivos CBF brutos terem preço nulo. Nos demais, o antes abaixo é o campo datado do arquivo. Não somar categorias ou fontes alternativas.

| Liga | Vínculos | Antes | Depois, qualquer data | 2025–26 | 2026 | ≤2024 (só referência) |
|---|---:|---:|---:|---:|---:|---:|
| ARG | 470 | 402 | 412 (87.7%) | 406 (86.4%) | 406 | 6 |
| BOL1 | 498 | 248 | 253 (50.8%) | 253 (50.8%) | 250 | 0 |
| BRA1 | 773 | 661 | 673 (87.1%) | 671 (86.8%) | 661 | 2 |
| BRA2 | 797 | 467 | 532 (66.8%) | 494 (62.0%) | 467 | 38 |
| BRA3 | 665 | 8 | 154 (23.2%) | 72 (10.8%) | 10 | 82 |
| BRA4 | 2729 | 0 | 114 (4.2%) | 21 (0.8%) | 3 | 93 |
| CLPD | 452 | 314 | 324 (71.7%) | 323 (71.5%) | 314 | 1 |
| COL1 | 462 | 289 | 305 (66.0%) | 305 (66.0%) | 302 | 0 |
| ECU1 | 447 | 294 | 297 (66.4%) | 296 (66.2%) | 294 | 1 |
| MEX1 | 471 | 361 | 373 (79.2%) | 371 (78.8%) | 369 | 2 |
| PER1 | 373 | 245 | 250 (67.0%) | 250 (67.0%) | 245 | 0 |
| URU1 | 680 | 274 | 279 (41.0%) | 277 (40.7%) | 274 | 2 |

## Reprodutibilidade e fonte

1. Fontes: Transfermarkt por dcaribou (snapshot julho/2026) e salimt (outubro/2025). Os hashes SHA-256 dos arquivos de perfis e avaliações são registrados no JSON de auditoria. Os dados brutos e o registro individual de reconciliação devem ficar preservados no ambiente acadêmico privado; a saída do site é um índice derivado de referências efetivamente escolhidas por ano.
2. União somente por ID canônico TM previamente confirmado, ID persistente CBF/ESPN corroborado, ou nome exato normalizado + data de nascimento com a mesma identidade única entre dois cadastros. Nenhuma chave numérica de API legada foi presumida TM. Os dois novos pares de identidade primária (Mailson e Jean Gabriel) têm CBF e TM com nome completo, nascimento e clube concordantes; os cinco demais perfis já tinham identidade verificada. O arquivo market-direct-v91.json contém URL e data de cada observação.
3. Foram identificadas sete discordâncias de valor na mesma data entre snapshots; nenhuma coincidia com a última observação as-of para as temporadas 2020–2026. Caso futuro de conflito na última data é marcado, sem usar uma data anterior silenciosamente.
4. Índice derivado: 7,217 IDs com pelo menos uma referência, sem alterar o conjunto acadêmico congelado. O CSV contém todas as ligas, anos e visões, sem duplicar o denominador entre primária e secundária.
5. A Série C/D tem limitação de oferta da própria fonte: [ranking Série C](https://www.transfermarkt.com.br/campeonato-brasileiro-serie-c/marktwerte/pokalwettbewerb/BRA3/pos//detailpos/0/altersklasse/alle/plus/1) (cache indexado 25/26, lista curta; abertura direta requer verificação), [Série D](https://www.transfermarkt.com.br/campeonato-brasileiro-serie-d/marktwerte/pokalwettbewerb/BRA4/pos//detailpos/0/altersklasse/alle/plus/1) (cache 24/25, 10 nomes) e [análise de mercado do Brusque](https://www.transfermarkt.com.br/brusque-futebol-clube-sc-/marktwertanalyse/verein/14390) (um valor e diversos campos vazios). A ausência significa que a fonte não forneceu uma avaliação datada verificável, e não que o atleta não tenha valor.
6. Para Colômbia/Bolívia 2024–2025 a visão legada de desempenho sem identidade canônica continua sem valores; a fonte secundária ESPN/TM apresenta valores verificáveis, sem extrapolar escopo ou casar jogadores por semelhança de nome.

## Executar a extração

    python scripts/enrich-market-asof-v91.py --root CAMINHO_CHECKOUT_V90 --output CAMINHO_PATCH --sources /tmp --manual docs/market-direct-v91.json --cutoff 2026-12-27

O script não escreve no checkout de entrada. Os arquivos dist/market-asof-history.json e visões de campeonato/elencos são derivados; o processo não muda os alvos congelados do TCC. A coorte de produção pode ler o índice como referência descritiva sem alterar as variáveis originais de pesquisa.

Arquivos: [matriz CSV](market-asof-coverage-v91.csv), [auditoria JSON](market-asof-coverage-v91.json), [fontes primárias](market-direct-v91.json).
