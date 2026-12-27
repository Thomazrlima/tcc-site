# V66 — Comparação de minutagem histórica CBF 2025

Fonte de reprodução: [BrazilianFootball/Data](https://github.com/BrazilianFootball/Data/tree/f843c814c550808ae50cdb01c39680f90a01513a), súmulas CBF processadas. Não é uma API oficial CBF; os arquivos e hashes íntegros estão em `cbf-2025-source-audit-v66.json`.

A partir dos IDs persistentes da súmula, intervalos de formação e dois tempos regulamentares de 45 minutos (excluindo acréscimos), foram validadas 1.449/1.485 partidas: A 375/380, B 370/380, C 205/216 e D 499/509. Foram obtidas 4.996 relações atleta-clube-competição. Conflitos de atletas ausentes na súmula, contagem de titulares e quantidade em campo foram rejeitados. O validador independente por substituições/camisa comparou exatamente 632 partidas, mas não recuperou partidas rejeitadas com segurança. Os respectivos eventos permanecem excluídos.

Nos 40 clubes A/B, 24 tiveram todos os jogos validados. 513 relações ativas desses clubes tinham identidade vinculada à base histórica. Diferenças medianas de minutagem (CBF regulamentar menos anterior) de −20 e −26,5 minutos em A e B; não se trata de erro uniforme, pois o relógio das fontes pode incluir acréscimos. Somente 464 relações com mesma contagem de jogos foram atualizadas: A 318 e B 146. O valor anterior e a fonte nova estão preservados em cada registro. Outros 49 vínculos com contagens divergentes não foram aplicados. Não se alteraram os gols, assistências nem o modelo financeiro.

A coleta de elencos internacionais em falta segue por partidas e referências individuais ESPN. Não extrapolar de partidas disponíveis para totais anuais, nem simular valores de mercado.
