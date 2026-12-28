# Geral da temporada 2026, proposta isolada sobre V137

Não carregar season.json como candidatos por clube. A chave liga|ano|id é exclusiva da temporada. adapter.mjs só permite nota geral sem função, sem recorte de equipe, com todos os clubes, mesmos minutos e jogos da linha original, sem candidato anterior. Manter precedência de resolveCandidate. ui.py demonstra a inserção após essa resolução no ranking geral, apenas em memória. Em produção identificar explicitamente "Geral da competição 2026", jogos e minutos FotMob, inclusive no diálogo. Não usar como score posicional, recomendação, encaixe, métrica de clube, prova de vínculo atual ou substituto da avaliação. Cobertura na aba Dados e diálogo precisam de tratamento separado na integração.

| Liga | Dois clubes | Clube principal diferente | Fora do recorte | Proposta | V137 → geral | ≥600 |
|---|---:|---:|---:|---:|---:|---:|
| A | 2/2 | 6/20 | 14 | 8 | 393 → 401 de 750 | 400/426 |
| B | 9/9 | 21/48 | 27 | 30 | 348 → 378 de 774 | 376/435 |

79 vínculos previamente estritos com nome, DOB e ID, reconferidos com SHA, perfil e elenco. Exigência adicional de todos os clubes mapeados por liga com testemunhas e soma exata das aparições por clube em careerHistory.seasonEntries.tournamentStats de 2026 contra censo único FotMob. A equipe do censo não recebe o agregado. Para 38, statSeasons 0-0 de 2026, 268 ou 8814, deep stats, jogos e minutos do perfil iguais ao censo (goleiros sem minutos no cartão validados por duas taxas), ao menos três indicadores concordantes sem conflito conforme segunda rodada B. 41 têm outra competição ou temporada em primeiro lugar e ficam de fora. Não houve soma de percentis, médias de notas por clube nem uso de estatística de outra liga.

O histórico sustenta os jogos por clube e o total de minutos da competição é do FotMob. A página inicial de partidas permite conferir todos os minutos individualmente em 13 de 38, incluindo Coutinho, Léo e Artur. Nos demais é parcial. Não se propõe dividir minutos por clube. Em 5 casos da B os jogos FotMob/site divergem, Bruno 21/20, Joao Vitor 13/14, Welliton 24/23, Luan 27/26 e Alexis Alvariño 15/11. O cálculo usa exclusivamente exposição FotMob e preserva o site. Sem explicitação dessa diferença, reservar esses cinco para revisão (33 restantes).

Modelo V105 inalterado com referências congeladas, mínimo 600, provisório abaixo de 900, cobertura e essenciais originais. Reprodução de 10.241 percentis, 584 registros contextuais originais e 78 notas da V137. Validação de equivalência, não evidência de novo ganho preditivo. audit.json guarda decisões e fontes. season.json só guarda a nota geral e metadados.

A partir de halftime-brazil-score executar python "$PWD/temporada/build.py". Em temporada, node test.mjs e TMPDIR="$PWD/../segunda/browser" python ui.py. Testes contra recortes errados, exposição alterada, função, clube, liga, ano e sobreposição. Chromium abriu Jogadores, teto 100 milhões, Yago Santos 28,34 e Philippe Coutinho 73,99 (faixa 30+). Ver ui.log. Filtros de idade e avaliação seguem ativos. Pottker não apareceu na busca padrão. Não houve edição em dist ou publicação.
