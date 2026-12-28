# Série A 2026, segunda recuperação sobre a V136

Integrar somente candidates de delta.json, 46 chaves inéditas. Não há linhas novas de jogadores nem alterações de preço ou projeção. A aplicação valida a contagem da recuperação e lê pacotes gzip. Atualizar ambos na integração. Nenhuma escrita em dist.

| Minutos do site | Atletas | Antes | V136 | Com delta |
|---|---:|---:|---:|---:|
| 0–449 |283|0|0|0|
| 450–599 |41|0|0|1|
| 600–899 |78|19|19|63|
| 900+ |348|291|328|329|
| Total |750|310|347|393|

392/426 a partir de 600 min. Camutanga tem 599 no site e 600 na fonte das métricas. Mantive as duas exposições originais e o corte do FotMob. Os 34 restantes dos 79 estão em verification.json com os motivos. Em 20 o clube principal diverge, em 2 há múltiplos clubes, em 3 falta identidade única (Carlos Eduardo e Raul sem DOB local, Huguinho com datas divergentes), 6 têm só uma ou duas métricas em comum com o ranking, 2 falham no teste de competição/temporada/jogos e Pedro Lima não tem seção completa. Não inferi zeros.

Executar nesta pasta com os insumos originais disponíveis em /tmp e na V136. python fetch.py usa o cache perfis. python build.py reaproveita reconcile.py e recover_metrics.py com escopo ampliado aos jogadores sem nota e exclui os já pontuados. Exige ID, clube atual único, nome compatível, nascimento, statSeasons 2026 torneio 268 na entrada 0-0 com estatísticas profundas, jogos e minutos do censo (taxas para goleiros), três métricas concordantes sem conflitos. Preserva pesos, cobertura, essenciais e distribuições congeladas. metric-decisions.json traz fontes e hashes. audit.json cobre todos os sem nota da V136.

node test.mjs executa resolveCandidate e compara cada nota existente, incluindo as 37 da primeira recuperação. TMPDIR=$PWD/browser python ui.py serve a V136 localmente e substitui apenas as respostas em memória para incluir o delta e ajustar a contagem. Chromium 137, Jogadores, teto de 100 milhões, Kerwin Vargas, nota 60,86, valor de € 3,5 milhões e projeção de € 3,63 milhões, ficha aberta com 724 minutos. Ver ui.log. Não houve teste público.
