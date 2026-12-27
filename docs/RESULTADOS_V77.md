# Halftime V77 — recuperação histórica, integridade de identidades e fatores de liga

## Recuperação de dados
Foram consultados calendários e súmulas públicas da ESPN por competição, clube, ano e identificador da partida, preservando os recortes originais e as datas. No México, o ano civil exige consultar duas temporadas do provedor, sem duplicar partidas e sem atribuir o elenco de uma fase ao ano inteiro. Minutos foram reconstruídos a partir de titulares, substituições e expulsões, com validação das aparições e placar; ausência ou inconsistência permanece nula. Uma fonte torna-se principal apenas se atingir ≥90% das partidas esperadas tanto na liga quanto em cada clube. A fonte alternativa permanece acessível. Observações incompletas não são médias anuais.

| Liga | 2024 válidas/esperadas | 2025 válidas/esperadas | Decisão |
|---|---:|---:|---|
| México | 339/340 | 334/340 | ESPN partidas principal |
| Colômbia | 416/432 | 353/364 | ESPN partidas alternativa; há clubes abaixo de 90% |
| Equador | 239/240 | 310/312 | ESPN partidas principal |
| Bolívia | 0/319 | 0/240 | ESPN sem escalações nas súmulas; manter fonte parcial anterior |

Preços observados entre atletas com exposição: México 487/621 (78,4%) em 2024 e 499/657 (76,0%) em 2025; Colômbia 416/780 (53,3%) e 415/744 (55,8%) nas vistas alternativas; Equador 101/542 (18,6%) e 88/514 (17,1%). A fonte equatoriana não permite considerar assistências completas. Preço ausente não equivale a zero ou estimativa. Consulte a matriz de cobertura por liga/ano e os JSON agregados de auditoria para os denominadores e escopos. Dados brutos anteriores foram preservados; a derivação possui referências de origem, identificadores e escopos.

## Integridade de identidade

A auditoria encontrou o identificador não vinculado af:43331, rotulado Vicente Belmar, presente em 42–63 clubes por ano em cinco ligas, entre 2020 e 2025. Foram colocados em quarentena 327 registros fantasmas de elencos e 103 registros legados de ID zero em 17 vistas. Mantiveram-se os arquivos originais e a rastreabilidade da exclusão. Transferências reais não foram removidas por coincidência de nome. A deduplicação e vinculação exigem identificadores persistentes e evidência observada.

## Experiência de tradução entre ligas (não promovida)

Treino de pares consecutivos 2020–2024, teste temporal em 2026; 5.382 pares e 631 mudanças de liga para gols, 5.299 pares e 611 mudanças para assistências. O Brasil A é a referência 1. Os fatores e IC95% estão no JSON, com amostras por liga. A análise de sensibilidade usa observações por recorte, inclusive fases incompletas, e não é uma validação de temporada completa. Exemplo: gols COL 0,947 [0,803;1,115], ECU 0,889 [0,760;1,055], MEX 1,090 [0,857;1,406]; assistências COL 0,906 [0,762;1,104], MEX 1,003 [0,794;1,309]. Equador e Uruguai desconectados na rede de assistências; Uruguai desconectado também para gols. Não imputar fator 1 aos desconectados.

| Teste temporal estrito | n | MAE anterior | MAE sem fator de liga | MAE com fator de liga |
|---|---:|---:|---:|---:|
| Gols | 621 | 0,067940 | 0,056729 | 0,056797 |
| Gols, transferências | 107 | 0,066043 | 0,044833 | 0,045324 |
| Assistências | 508 | 0,057658 | 0,050496 | 0,050489 |
| Assistências, transferências | 75 | 0,050501 | 0,046312 | 0,046177 |

As diferenças são pequenas e o efeito nos gols não melhora o erro. A estimação é exploratória, não justifica pesos universais novos, uma classificação de força entre todos os campeonatos ou uma nova nota operacional. Mantêm-se as cinco ligas com evidência suficiente para recomendação na versão anterior. As demais continuam consultáveis descritivamente. Nenhum valor financeiro é criado para preencher lacunas; a experiência de projeção monetária anterior não superou a persistência e não foi publicada.

## Reprodução
Executar na ordem: collect-espn-historical-season-match-v77.py ANO; audit-espn-historical-season-match-v77.py ANO; build-historical-season-match-views-v77.py ANO (somente após auditoria completa); quarantine-source-identities-v77.py; audit-data-gate-v77.py; validate-extended-league-translation-v77.py. Testes node --test scripts/test-historical-recovery-v77.mjs e suite existente. O coletor é cacheável e separa calendário de súmula. Os arquivos de auditoria agregada e o código são versionados; não distribuir os insumos individuais de pesquisa no repositório público.
