# Série B 2026 | V135 local

Integrar somente combined-fragment.json. Preservar chaves antigas e inserir 51 candidates e 42 profiles novos no overlay. Não adicionar jogadores. Atualizar os dois totais no manifesto e manter o número de blocos esperado pelo carregador. Em V129 isolado ficam 420 candidatos, 411 perfis e 256 jogadores. Sem a atualização, o app descarta o overlay e retorna à V128. Nenhum arquivo de dist foi editado.

## Reprodução na máquina Cloud
Na pasta serie-b-v135, usar os arquivos da V135 do checkout vizinho, o instantâneo missing.json de halftime-brazil-score, as bases originais /tmp/opta-v101, /tmp/opta-v109-crosswalk, /tmp/halftime-score-v124, os cadastros CBF e ESPN de /tmp e fotmob-v109-profile-cache. Os 97 perfis adicionais estão em cache, com coleta pública reproduzível via python fetch.py se ausentes. O conteúdo online pode mudar. O ambiente já fornece Playwright.

    python reconcile.py
    python recover.py
    mkdir -p runtime
    TMPDIR="$PWD/runtime" node test.cjs

Em instalação limpa usar npm ci antes do teste. O teste intercepta as leituras locais de dois JSONs em memória, abre index.html?view=sources no Chromium e confere a tela Dados. O arquivo fragment.json é intermediário de diagnóstico e não deve ser integrado. O código adapta a reconciliação e o cálculo da Série A de halftime-brazil-score.

## Critérios e resultado
O censo FotMob tem 440 registros de pelo menos 600 minutos, dos quais 265 já vinculados, 45 com função pontuável sem vínculo e 130 sem nota de função. O universo CBF difere. diagnostic-identities.json detalha os 172 casos iniciais. A chave combina liga, ID canônico e clube. Exigir ID de perfil, data de nascimento única coincidente, nome compatível, clube mapeado e primário, sem conflito inverso. Dois apelidos documentados em reconcile.py foram conferidos com nascimento da CBF e clube (Gui Lobo e Luquinhas).

Usar somente statSeasons[0].tournaments[0] com 8814, 2026, 0-0 e estatísticas profundas. Jogos e minutos FotMob exatos, ou para goleiro sem minutos impressos pelo menos duas taxas positivas que reproduzam a exposição. Exigir três indicadores coincidentes sem conflito nos campos comparados, aceitando o arredondamento registrado no código. Manter os valores existentes e completar apenas com taxas observadas. metric-decisions.json registra fontes, hashes e métricas. A referência congelada reproduziu 5017 percentis e 285 notas de laboratório. Pesos, indicadores essenciais e limiares originais preservados. Nove perfis prévios conferidos e mantidos.

Com o fragmento, a V135 passa de 265 para 316 em 774, de 263 para 314 em 435 com pelo menos 600 minutos e de 241 para 258 em 324 com pelo menos 900 minutos. browser.log registra a tela local. Sem publicação. remaining.json contém 121 casos com motivo por ID. Em 52 faltou vínculo único (45 sem nascimento), 48 divergiram no clube primário, 9 na temporada ou jogos, 8 tinham múltiplos clubes na CBF, 3 não tinham seção estatística e 1 não atingiu três coincidências. Os motivos seguem a ordem dos filtros.
