# V50 — separação temporal e auditoria de 2026

A temporada Atual usa 1.524 observações de atletas da CBF das Séries A e B de 2026, não desempenho de 2025. A camada ESPN fornece assistências quando o casamento de identidade é inequívoco; Transfermarkt fornece avaliações datadas. 414 registros possuem preço 2026, e 410 também possuem idade e função. Não se preenche preço/fato ausente com zero ou ano diferente.

Teste de interface: Pedro 2025, 21 jogos, 1051 minutos, 12 gols, 6 assistências, €18 mi; Atual, 38 jogos, 3011 minutos, 21 gols, 6 assistências, €20 mi. A listagem e o seletor mudaram juntos. O teto é aplicado sobre o preço do mesmo recorte. Teste de dados verificou Pedro, Patrick de Paula e Gustavo Coutinho.

Perfis coletivos ESPN: 36/40 equipes A/B com recorte regular de 38 jogos. Sport e Flamengo têm contextos observados distintos, porém o teste de recomendação de CA até €3 mi falhou: apenas dois candidatos elegíveis e sem os indicadores individuais necessários. Não é evidência de validade da diferenciação por clube nem de uma estimativa de mercado 2026. Boca utiliza perfil 2025 explicitamente datado; não foi confirmado perfil 2026 completo.

C/D e demais ligas: consulta separada; preço desconhecido é ausente. Não se afirma cobertura comparável de 2026 na América Latina. Sete logos complementares foram verificados em API-Sports (IDs BRA3 75, BRA4 76, MEX1 262, COL1 239, ECU1 242, BOL1 344, URU1 268).

Reproduzir: scripts/build-current-player-cohort.py, scripts/enrich-team-style-espn-2026.py, node --test scripts/test-current-2026.mjs. A quarta asserção é um bloqueio de promoção do ranking contextual, não um teste a ignorar.
