# Halftime — Inteligência de mercado no futebol

<p align="center">
  <a href="docs/trailer/halftime-trailer.mp4"><img src="docs/trailer/halftime-trailer.webp" width="540" alt="Trailer do Halftime: monte o time, vire o jogo"></a>
</p>
<p align="center"><a href="docs/trailer/halftime-trailer.mp4"><b>▶ Assistir com som (45 s)</b></a><br><sub>Os números do vídeo são ilustrativos.</sub></p>

Aplicação de triagem, não ferramenta de negociação nem recomendação definitiva. Consulta por temporada de 2020 a 2026, com cobertura técnica e financeira variável por liga. O arquivo `dist/data.json` é derivado e deve ser regenerado com os insumos descritos em `dist/manifest.json`.

## Rodar o site

O `dist/` deste repositório tem só a parte pública. Os dados ficam no repositório privado `tcc-dados`, e o build junta os dois. Com Git, Node.js, Python 3.9+ e acesso ao `tcc-dados`:

```bash
npm run build   # monta em .halftime-build/site
npm run dev     # monta e abre em http://127.0.0.1:8080
npm test        # monta e testa num navegador (exige playwright)
```

O build usa `../tcc-dados`, se existir, ou baixa o repositório sozinho, e confere o SHA-256 de cada arquivo. Não envie dados do `tcc-dados` para cá: este repositório é público.

## Versão atual: V178 (28/12/2026)

[Abrir o Halftime](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site) (o endereço publicado pode ainda estar na versão anterior).

**10 ligas:** Brasileirão Série A e B, Argentina, México, Colômbia, Uruguai, Chile, Equador, Peru e Bolívia. As Séries C e D ficam fora por cobertura insuficiente. São 3.552 recortes atleta–liga, 3.140 valores de mercado (88,4%), 3.013 projeções (96,0% dos valores), 2.511 notas (70,7%) e 2.309 recortes com nota, valor e projeção. Entre quem tem 300 minutos ou mais, há nota para 478 de 515 na Série A (92,8%) e 439 de 539 na Série B (81,4%). O Uruguai não tem nota técnica, por falta de evidência.

- **Campo tático, Jogadores, Clubes, Comparar e Dados**, com seleção de temporada e orçamento.
- **Nota geral** e **encaixe no clube**, de 0 a 100, por função e com peso da liga. Valor de mercado e projeção até junho de 2027 não entram na nota; a margem de erro da projeção aparece só no "?".
- Gols, assistências e chances valem 0 quando a fonte cobre o atleta e ele não tem nenhum; sem cobertura, aparece "—".
- Goleiros: bolas longas certas saíram da nota, e gols evitados divide o peso com a % de defesas quando a fonte a traz.
- O índice ofensivo (55% assistências, 35% gols e 10% continuidade) vale até 2025.
- Fontes: FotMob, ESPN, CBF e Transfermarkt. Nenhum dado ausente é inventado.

Decisões e auditoria: [docs/v178](docs/v178/AUDITORIA.md) · [glossário](docs/v178/GLOSSARIO.md). Testes no navegador, sobre o site montado: `scripts/test-site.py`, `scripts/v178/testar-voltar.py` e `scripts/v178/testar-transferidos.py`.

## Histórico de releases

O texto abaixo descreve versões anteriores, com os termos e números da época.

### V133 a V177

- [V177 — paridade das estatísticas](docs/v177/README.md): mesma fonte e exposição no cartão resumido/avançado, métricas complementares sem repetição.

- [V176 — alinhamento da ajuda dos percentis](docs/v176/README.md): correção visual sem alteração do motor V175.

- [V175 — sete funções verificadas](docs/v175/README.md): seis cadastros e uma função observada; sem alterar notas, preços ou projeções.

- [V174 — percentis no perfil](docs/v174/README.md): indicadores relativos à função, cores e leitura de recorte; sem mudar notas ou preços.

- [V173 — Dados, metodologia e busca rápida](docs/v173/README.md): sincronização dos snapshots com o motor atual e correção do rótulo de fonte; sem mudança das notas.

- [V172 — posições específicas](docs/v172/README.md): 37 rótulos em jogadores já pontuados, incluindo 7 funções observadas; 152/189 goleiros com defesas/90 e 128 com percentual. Notas, preços e projeções preservados.

- [V171 — cobertura de defesas](docs/v171/README.md): 148/185 recortes de goleiros com defesas/90; 124 com percentual, sem estimar totais e sem alterar scores.

- [V170 — resumos de goleiro](docs/v170/README.md): defesas e taxa no card e na tabela exclusiva, 95 recortes com defesas observadas; valores e notas preservados.

- [V169 — filtro imediato e desempenho](docs/v169/README.md): mediana de abertura 10,67 s → 0,24 s; cálculo integral preservado.

- [V168 — nomes de clubes e data de nascimento oficial](docs/v168/README.md): correções de apresentação, sem mudança de score.

- [V166 — score de volantes e teste por divisão](docs/v166/README.md).

- [V165 — Rodinei e Christian: identificação, equivalências, testes e limites](docs/v165/README.md).

- Campo tático, jogadores, clubes, comparação e dados (V177); seletor visual com escudos, temporadas e orçamento.
- Score geral e encaixe por função e clube, com ponderação de liga; preço e projeção separados do score.
- Ficha com métricas resumidas e avançadas no mesmo painel. Recuperação verificável de 437 recortes técnicos e enriquecimento de 63; dados detalhados carregados por fragmentos.
- Fontes: FotMob, ESPN, CBF e Transfermarkt. Nenhum dado ausente é inventado. Projeção até junho de 2027 condicionada à qualidade da referência disponível.

V156 abre a aba Dados a partir de HTML real capturado e validado para a versão, com o motor integral para ações interativas. [Desempenho](docs/v156/README.md) · [Auditoria histórica e correção da Colômbia 2025](docs/v155/README.md) · [Otimização V154](docs/v154/README.md) · [Cinco laterais recuperados via ESPN](docs/v153/README.md). Documentação científica no repositório acadêmico privado.

- [Contagens verificadas e contextualização V157](docs/v157/README.md), [V158](docs/v158/README.md) e [V159](docs/v159/README.md).

Entre V157 e V159, foram recuperados 257 recortes brasileiros com assistência visível até então ausente (985 → 1.242/1.524; 81,5%), 968 campos de contagem novos nas três etapas e 312 campos técnicos adicionais. A V159 contabiliza corretamente dois clubes na mesma liga/temporada sem duplicação e introduz oito perfis de encaixe, dos quais apenas um adiciona nota ao universo. Não há score uruguaio comparável; os dados faltantes não são zeros.

[V160 — paridade entre fichas de Jogadores e Clubes](docs/v160/README.md): 701 recortes com assistência e 391 com gols disponíveis na observação coerente, antes ausentes no registro bruto usado pela rota Clubes. São diferenças de apresentação, não novas coletas em todos os casos. Foram ainda verificados 19 recortes ESPN adicionais, com 1.261/1.524 assistências visíveis no Brasil (82,7%). Score, preço e projeção não sofreram alteração.

[V161 — métricas parciais de jogadores sem nota](docs/v161/README.md): 70 recortes brasileiros de 145 sem nota e ≥300 min validados pelo censo e lista integral de aparições. 53 novos recortes técnicos, 16 existentes enriquecidos, 406 métricas acrescentadas sem sobrescrever dados existentes. Os núcleos mínimos de função continuam incompletos; nenhuma nota artificial promovida. Score, mercado e projeção mantidos.

[V162 — Iago Teles, equivalência validada para ponta](docs/v162/README.md). Identidades e observação ESPN/FotMob conciliadas sem sobrescrever CBF; 13j, 1.036min, 3G/3A. Score geral estimado 55,54, não encaixe por clube, incerteza explícita. Agora 2.504/3.552 scores e 2.306 recortes com os três campos, 434/539 jogadores da Série B ≥300 min com nota. Assistências brasileiras 1.262/1.524 (82,8%).

[V163 — Luca Sosa, score de zagueiro com métricas equivalentes](docs/v163/README.md): CBF, FotMob e ESPN conciliados com exposição própria, cinco indicadores validados na metodologia V145, média 50,19 e 240 contextos; Sport 55,27. Agora 2.505/3.552 scores, 2.303 recortes completos e 435/539 atletas da Série B com ≥300 minutos incluindo nota. Preços/projeções inalterados.

[V164 — Brítez, recorte técnico e nota contextual](docs/v164/README.md): ESPN/FotMob 12j/1.073min/0G/1A, CBF 11j/982min preservada; V145 cinco métricas equivalentes, nota geral 41,52, 240 contextos, Sport 45,75. A nota BRA1/Vitória anterior não muda. 2.506/3.552 scores, 2.304 completos, 436/539 atletas da Série B ≥300 min com nota, 1.263/1.524 assistências brasileiras visíveis. Preços/projeções inalterados.

O código é público; bases derivadas extensas e arquivos detalhados permanecem no acervo acadêmico/artefato publicado. Veja [V133](docs/v133/README.md) e [V134](docs/v134/README.md).

- V135: ordenação por lucro projetado, painel Dados atualizado no runtime, cores de score consistentes e compactação histórica sem perda. Veja [V135](docs/v135/README.md).

- V136: recuperação de 88 scores e 22 projeções verificadas; 2.018 recortes com score, preço e projeção. Carga inicial em 3 pacotes gzip, com fallback para arquivos originais. Veja [V136](docs/v136/README.md).

- V137: mais 78 notas brasileiras (46 A e 32 B); 2.079 recortes com os três campos e score geral claramente distinguido do encaixe quando não existe evidência da função solicitada. Veja [V137](docs/v137/README.md).

- V138: entrega rápida da primeira tela e busca padrão, com snapshots gerados pelo motor real. O shell e os dados derivados permanecem no host e acervo privado; o gerador e testes estão em `docs/v138/`. Preferências não padrão e ações avançadas carregam o motor completo.

- V139: cache de retorno por versão e preferências, 38 notas gerais de temporada, 38 avaliações e 45 projeções adicionais; 2.150 recortes completos. As fontes e dados derivados permanecem no TCC privado. Veja [V139](docs/v139/README.md).

- V140: mais sete scores brasileiros, oito recortes de estatísticas resumidas recuperados com fonte coerente, 2.156 recortes completos; correção de identidade/mercado, cache reconstruído e QA mobile 390px. O motor e dados derivados (score-recovery-v140.json, season-general-v140.json, market-scout-v140.mjs e season-display-v140.mjs) permanecem no Site publicado e no repositório acadêmico privado, junto das evidências; restaure-os para executar o código público. Veja [V140](docs/v140/README.md).



### V123 (arquivado)

[Abrir o Halftime](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site).

- **Campo tático:** selecione clube, temporada e vaga; o teto de orçamento limita as avaliações observadas até a data de referência. O encaixe considera a função e o perfil de jogo do destino. A nota do titular pode ser comparada quando o recorte é compatível.
- **Jogadores:** busque por nome e explore histórico, posição, produção e avaliação de mercado. A nota geral agrega contextos válidos; a ficha apresenta encaixe por clube. Resumidas e Avançadas alternam no mesmo card.
- **Clubes:** consulte elencos e função observada/registrada conforme disponibilidade.
- **Comparar:** compare atletas, mantendo fonte e temporada explícitas.
- **Dados:** consulte escopo e informações de auditabilidade.

V123 utiliza FotMob como fonte técnica preferencial, ESPN complementar, CBF para os recortes oficiais no Brasil e Transfermarkt para avaliações financeiras datadas. O score contextual experimental está disponível na temporada Atual; as temporadas históricas preservam a metodologia anterior. A nota considera percentis ponderados por posição, necessidades coletivas e força relativa de liga; não estima preço de contratação. Não há nota quando identidade, função, recorte ou métricas não são suficientes. 1.798 atletas vinculados de 2.882 atletas únicos na coorte técnica (62,4%); 174 destinos contextualizados em nove ligas. Série C, Série D e Uruguai integram a consulta descritiva, com dados oficiais; não recebem score sem cobertura técnica equivalente. No universo completo de 12 ligas são 6.427 atletas únicos. A cobertura não é a totalidade dos elencos ou do universo FotMob.

Para executar uma cópia histórica completa da V123 com os insumos daquela versão, sirva o respectivo diretório `dist` por HTTP. Para a versão atual, use o build descrito no início deste README. A integração usa `dist/fotmob-ranking-v108.mjs` e `dist/fotmob-ranking-index-v115.json`; o código está separado dos conjuntos acadêmicos privados. Confira [QA responsivo](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site/qa-responsive-v108.html) e [registro V108](docs/QA-V108.md), [universo V115](docs/full-universe-v115.json) e [auditoria de sensibilidade](docs/SENSIBILIDADE-V110.md).


## Fluxo real da aplicação (V119)

Capturas obtidas em 27/12/2026 da aplicação publicada. Código, arquivos derivados e documentação desta versão foram reunidos na main. A candidata V118 rejeitada não foi integrada.

### Prancheta e recomendações por clube

![Prancheta e recomendações por clube](docs/screenshots/v119/07-sport-contexto-2026.jpg)

### Explicação da nota contextual

![Explicação da nota contextual](docs/screenshots/v119/08-score-explicado.jpg)

### Comparação com titular

![Comparação com titular](docs/screenshots/v119/09-comparacao-titular.jpg)

### Lista de jogadores

![Lista de jogadores](docs/screenshots/v119/10-jogadores-2026.jpg)

### Ficha de desempenho resumido

![Ficha de desempenho resumido](docs/screenshots/v119/11-ficha-vinicius.jpg)

### Estatísticas avançadas no mesmo card

![Estatísticas avançadas no mesmo card](docs/screenshots/v119/12-avancadas-vinicius.jpg)

### Elenco oficial atual

![Elenco oficial atual](docs/screenshots/v119/13-clubes-sport-2026.jpg)

## Histórico 2020–2025 (V116)

As sete ligas que antes estavam apenas na consulta auxiliar passam a integrar a lista Jogadores, com 35.353 recortes descritivos adicionais, filtros de orçamento as-of e seleção por liga/ano. O ranking de 2025 das cinco ligas originais permanece; recortes novos sem score comparável são identificados. A ficha permite abrir observações de cada clube e competição separadamente, sem somar fases/clubes sobre um total agregado. Há 1.247 recortes FotMob históricos com clube confirmado e 16.938 medidas exibíveis em Avançadas, separadas por fase. Dados de elenco e competição recebem metadados suplementares comprovados, sem alterar jogos/minutos/gols originais. Os arquivos são carregados por liga/ano quando necessários. Consulte [matriz histórica](docs/coverage-history-v116.json) e [auditoria FotMob](docs/historical-fotmob-audit-v116.json).

## Reproduzir (linha de base histórica)

1. Obtenha `dados/base_tcc_5_ligas_2020_2025.csv` como `base.csv` e as previsões individuais originais de 2025 como `pred.csv` na pasta de entrada. Confira os hashes SHA-256 no manifesto.
2. Obtenha os arquivos congelados `players.csv.gz`, `games.csv.gz`, `game_lineups.csv.gz` do projeto [transfermarkt-datasets](https://github.com/dcaribou/transfermarkt-datasets). Confira os hashes do manifesto antes da reconstrução. A origem da posição cadastral é posterior ao recorte; não use essa variável como atributo histórico.
3. Execute `python scripts/build_data.py PASTA_ENTRADA dist`.
4. Execute `node --test scripts/test_rank.mjs` e `python -m http.server 8080 --directory dist`.
5. Abra http://localhost:8080. Para o diagnóstico exploratório de ranking, execute `python scripts/audit_rank.py PASTA_ENTRADA/base.csv auditoria_ranking.json`.

Não há dependências externas em tempo de execução. **A linha de base histórica 2025**, não o score técnico atual, utiliza produção ofensiva e continuidade; não mede drible, pressão, xG, xA, qualidade defensiva, custo efetivo ou disponibilidade. O ranking principal não usa previsão de mercado. O manifesto documenta a cobertura e a versão dos dados. Não redistribua bases sem verificar as regras de uso das fontes.

A cópia derivada, para reprodução desta versão sem baixar novamente os insumos, está em `dist/data.json.gz` no repositório privado. Descompacte para `dist/data.json` antes de executar o servidor local. Verifique as condições de acesso e redistribuição antes de compartilhar.

## Enriquecimento V3

Depois da etapa de construção inicial, execute `python scripts/enrich.py PASTA_ENTRADA dist`, incluindo na pasta `salimt_profiles.csv` da versão fixada no manifesto. Isso acrescenta as fotos, posição cadastral de 2025, histórico de temporadas, filiações de clubes e fotografia cadastral de julho de 2026. Os dados de filiação de 2020–2025 são os atletas elegíveis da base original, não elencos completos. Os totais de atletas com mais de um clube na mesma liga/edição não são atribuídos a cada clube. A lista de reapresentação do Sport de 15/12/2026 é citada diretamente do site oficial. Para uma reconstrução offline da versão V3 também descompacte `dist/clubs.json.gz`.

## V4: planejamento tático, perfis e mercado

Execute, após V3, os scripts `enrich_v4.py`, `lineups_v4.py`, `weights_wikidata.py` e `market_injury_v4.py`, respeitando os respectivos argumentos e fontes pinadas; consulte `dist/enrichment-manifest.json`. O índice de formação e as fichas são independentes: a prancheta é hipótese, não elenco oficial. Para reprodução offline, além de data/clubes, descompacte os conjuntos biométrico/histórico e mercado/lesões quando disponibilizados como gzip. Use `node --test scripts/test_rank.mjs scripts/test_formations.mjs`. Peso sem data, último valor com data e ausência de lesão reportada são explicitamente sinalizados.

## V5

A prancheta usa fontes datadas, comparação de critérios por posição e cartões financeiros. `current-market-index.json` conserva o registro mais recente disponível para jogadores da amostra; inclui um registro manual verificável de Beto da Silva (2026), separado da avaliação histórica. A escolha "último registro de 2026" exclui atletas sem avaliação de 2026 e não informa disponibilidade real. Gráficos são produzidos com as observações existentes; metas e estimativas não são notas de videogame.

Para reconstrução offline da cópia versionada execute `python scripts/prepare_offline.py`, que descompacta somente os insumos versionados do protótipo e os retratos verificados. A instalação local de navegador não integra a aplicação.

### Identidade visual V7
Sistema de cores de alto contraste, prancheta e seleção com melhor hierarquia; cards priorizam desempenho, temporada e diferença estimada, sem confundir avaliação e preço de contratação. Gráficos de desempenho podem ser ampliados sem alterar o recorte. O cache privado dos escudos é associado aos identificadores dos clubes (139/139, 105/105 de 2025); as marcas pertencem aos titulares e não são distribuídas no repositório público. Escudos não são garantia da versão usada na temporada histórica.

### Halftime — identidade visual oficial

A proposta 04 foi aprovada pelo autor em 26/12/2026. A assinatura vetorial, o símbolo, favicon SVG/PNG e fontes licenciadas estão em `dist/assets/brand/`. Consulte o [manual de marca](docs/brand/README.md) e o [PDF](docs/brand/Halftime-Manual-de-Marca.pdf). A mudança é de identidade visual e não altera a base de dados ou cálculo dos indicadores; os arquivos do TCC permanecem no repositório privado.

## V65 — Dados e rastreabilidade

[Acessar Halftime](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site). A versão utiliza CBF, ESPN e Transfermarkt com prioridade de fonte por métrica, ano e escopo. A nota exploratória não representa preço real nem previsão financeira validada. A estimativa financeira fica indisponível até validação. Consulte [auditoria V65](docs/QA-V65.md) para cobertura e testes; os dados de reprodução e fontes detalhadas permanecem versionados no repositório acadêmico privado. Os registros históricos anteriores são preservados para reprodução, não como fonte ativa.

## Organização dos dados de publicação
As 28 cópias de índices e perfis de V109–V112 já substituídas foram retiradas da árvore ativa; os commits anteriores preservam as versões e o manifesto de hashes. A base experimental V108 usada na reprodução, o fallback V114 e os dados atuais permanecem disponíveis. Não houve remoção de fonte primária.

### V117 — biblioteca histórica de clubes e identidade

516 recortes clube-temporada de Série C/D (16.291 observações CBF, não censo oficial), consultáveis em Clubes, 2020–2025. Escopo descritivo, sem score, formação presumida ou alteração da prancheta. 841 IDs com nome canônico corrigido em 2.054 observações; preservação de nome fonte. 511 recortes AUF reconcilidados por allowlist de evidência anterior, ambas datas de nascimento preservadas; 3 recortes CBF sem identidade confirmada degradados a ID fonte. Loader histórico tolera falha de uma liga sem tratar como zero registros. V115 continua sendo o índice score vigente. Testes e manifesto em docs/.

### V119 — revisão independente de identidade histórica

A candidata V118 foi rejeitada após identificação de homônimos e dados biográficos financeiros incorretos na origem ESPN V77. A V119 aplica proteção por ID do provedor, DOB independente, clube e recorte a 13.087 observações de partidas ESPN 2020–25 e 9.389 registros históricos de elencos derivados de partidas. 3.356 vínculos antigos foram confirmados e 3.232 avaliações foram reconstruídas de snapshots históricos com data limite; os demais vínculos sem comprovação não recebem preço, retrato ou nota por associação automática. Os dados esportivos observados permanecem inalterados. As consultas México 2021/2023 e Colômbia 2024 usam recortes inteiros ESPN com 409/435/103 avaliações confirmadas; API segue como alternativa independente. Colômbia 2025 oferece ESPN complementar (18 clubes), com 86 avaliações confirmadas. Os testes preservam filtro estrito, observações locais e excluem três associações incorretas. C/D recebem 1.123 nomes adicionais e 590 DOB históricos por ID CBF oficial (sem alterar papéis/performance/nota). Consulte os manifestos e testes em docs/.

### V122 — projeção complementar experimental e metodologia

Preserva o score V115 e o gate V119, o elenco oficial Atual do Sport e a seleção histórica de partidas. Acrescenta 498 projeções de próxima avaliação até junho/2027, exclusivamente quando identidade, âncora 2026, liga e evidência de desempenho retrospectivo permitem, mantendo 807 chaves anteriores sem alteração. O modelo complementar usa histórico de mercado, idade, recência, tendência e liga; não é um preço negociado nem entra no score. Testes retrospectivos de 2025/26 não são holdout cego. [Auditoria de cobertura](docs/financial-coverage-v119.csv), [validação experimental](docs/market-fallback-experiment-v122.json), [metodologia](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site/metodologia-v120.html).

### Projeção complementar em produção

![Mercado do jogador no site](docs/screenshots/v122/07-david-lista-publicada.jpg)

![Ficha com explicação e intervalo](docs/screenshots/v122/08-david-ficha-publicada.jpg)

### V123 — recuperação financeira e robustez de carregamento

213 projeções adicionais (139 Série A,74 Série B), 711 cumulativas no modelo complementar, preservando 498 anteriores e 807 chaves V98; 1.471 atletas / 1.518 chaves. Sete referências financeiras recuperadas com prova CBF/ESPN, TM e preço datado: cinco 2025–26 elegíveis ao orçamento, duas antigas somente histórico. Score, jogos e minutos intactos. Nova carga de projeções possui verificação do índice e tentativas limitadas, não converte falha transitória em zero.

![Lucas Marques no mercado](docs/screenshots/v123/03-lucas-producao.jpg)

![Homônimos mantidos separados](docs/screenshots/v123/04-douglas-producao.jpg)

### V124 — recuperação de vínculos e cobertura financeira

Lucas Marques (Londrina) e Rodriguinho (Fortaleza) recuperaram as notas técnicas já existentes no laboratório, por ID persistente, clube e data de nascimento. Nenhuma nota anterior foi recalculada. A previsão financeira experimental é ampliada para Colômbia e Uruguai (273 novas chaves, 1.791 chaves no total; não equivale ao preço real). O limiar mínimo de amostra financeira por liga passou de 60 a 50 em análise de sensibilidade retrospectiva, não validação independente. O limiar esportivo não foi alterado nesta etapa: a análise de amostras curtas ainda não justifica uma redução indiscriminada. Ver [testes e cobertura](docs/score-v124/).

### V125 — Douglas Teixeira e Vágner

Recuperados dois vínculos adicionais por ID persistente, clube e nascimento: Douglas Teixeira (Avaí, score 46,08; lateral esquerdo) e Vágner (Operário, 20,99; goleiro). Douglas Silva do Athletic mantém o score 59,77, sem fusão de homônimos. Os quatro novos vínculos desde V123 reutilizam notas calculadas pelo V105. Referências: [Douglas](https://www.fotmob.com/players/1347940/douglas) e [Vágner](https://www.fotmob.com/pt-BR/players/128083/vagner). A [auditoria de faixas](docs/score-v125/band-audit.json) identificou potencial adicional de 547 recortes atleta-fase entre 600 e 899 minutos e 192 entre 450 e 599, antes de validar identidade e disponibilidade contextual. Não são novas notas publicadas.

### V126 — régua técnica de 600 minutos

A consulta passa a sugerir 600 minutos por padrão, com 79 novos recortes verificados (BRA1 14, BRA2 18, ARG 31, COL1 5, MEX1 11). Cada nota preliminar usa dados FotMob 600–899, percentis calculados com pares >=900 e o mesmo modelo de função/contexto, sem redistribuir métricas ausentes. Todas as 1.802 notas anteriores permanecem inalteradas, total de 1.881 chaves esportivas. A fonte pode ter exposição de fase diferente da temporada exibida. A indicação de nota preliminar e o modal explicam a incerteza. Foram 547 recortes tecnicamente candidatos, 141 elegíveis para revisão de vínculo, 79 aprovados, 34 chaves preexistentes/ambíguas não sobrescritas e 28 sem confirmação de perfil. O teste temporal exploratório foi misto; a faixa de 450–599 não foi promovida. Ver [auditoria e teste](docs/score-v126/).

### V127 — nota direta

A versão ativa mantém a lógica e o limiar de V126 sem selo separado no cartão. A amostra de 600–899 continua anotada no dado e descrita no botão de ajuda (?), sem uma segunda nota. A V126 ficou salva sem publicação; V127 é a versão com a interface solicitada.

### V128 — integração estrutural de IDs e expansão financeira

- 2.147 chaves esportivas verificadas (+266 em relação a V127; 345 da faixa nova desde V125).
- 246 atletas incorporados ao pool pelo cruzamento de fontes, 211 com avaliação observada de 2026. Mais 20 notas recuperadas para atletas existentes.
- Os registros FotMob são por fase e clube; as fases alternativas não são somadas. ID de cada fonte preservado, nascimento e clube corroborados antes de vincular. 349 chaves de métricas técnicas adicionais, 5.471 campos da própria fonte.
- 2.628 projeções exibíveis para 3.282 avaliações datadas, 80,07% dos recortes com valor; 837 novas e 1.791 anteriores intactas. Modelo financeiro complementar Huber com preço, idade, recência e efeito de liga parcialmente agrupado; não determina o score esportivo. Bolívia e Série D continuam sem evidência suficiente; C residual. Valores anteriores seguem visíveis como referência, mas não são convertidos em projeção automaticamente.
- [Auditoria e testes](docs/v128/) e [metodologia no site](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site/metodologia-v120.html). A cobertura não é um censo universal da liga, e a validação temporal é retrospectiva.

### V129 — Bolívia, IDs residuais, gols e assistências

- 2.167 chaves de nota (365 novos desde V125), 256 novos IDs no pool, 30 notas religadas a atletas existentes. 442 de 498 atletas distintos tecnicamente elegíveis na faixa de 600–899 contam com alguma nota verificada; o denominador não é o universo do site. Transferidos antigos são mantidos como recorte histórico, não transplantados para outro clube.
- Recuperadas 196 contagens reais de gols e assistências em 143 fichas, via subestatística **observada** da mesma fase, jogador, equipe e exposição FotMob. 2.501 cruzamentos de listas sobrepostas sem divergência; não foram inferidos valores a partir de xG/xA. Juan Villalba: 11j, 617min, 0 gols, 1 assistência.
- 2.754 projeções / 3.300 preços observados, 83,45%. As 2.628 previsões V128 estão intactas. 126 extensões: 108 da Bolívia, outras 18 pelo modelo parcialmente agrupado. A Bolívia foi excluída integralmente do ajuste e usada em quatro cortes retrospectivos de validação, 115 observações / 63 atletas; MAE log 0,263→0,207. Série D e preço antigo continuam sem previsão não sustentada.
- 10 novos atletas e 9 vínculos financeiros, 18 preços realmente adicionais. Testes e [auditoria V129](docs/v129/).

### V130 — cobertura financeira e logos versionados

- 2.864 projeções entre 3.300 preços registrados (86,79%); 110 novas, 2.754 anteriores intactas. Série A 641/670 preços (95,67%). Sete observações efetivas em 2026 substituíram a referência de 2025 para a consulta Atual, preservando o histórico; 16 idades faltantes recuperadas por ID/nascimento verificadas. Não há aumento artificial da avaliação observada.
- Todas as doze marcas de competição passam a ser arquivos WebP locais, sete convertidas sem perda da imagem PNG antes usada via URL remota, com transparência e hash no manifesto. Eliminada dependência de CDN para logos de ligas.
- Teste integrado executou 2.167 notas, 3.300 preços, 2.864 previsões, campos observados, controles negativos e preservação dos resultados anteriores. Auditoria atual de estrutura e histórico em [docs/v130](docs/v130/): 11 formações válidas e 12 logos locais, nenhum preço histórico futuro, nenhuma chave inválida nas vistas primárias/secundárias (7 placeholders permanece apenas nos arquivos legados de diagnóstico). Os resultados antigos com expectativas fixadas em uma versão anterior não devem ser confundidos com o teste de integridade atual.

### V131 — contagens esportivas coerentes na visualização

- 716 dos 739 recortes com gols/assistências ausentes recuperaram informação observada. 556 preenchimentos na própria linha FotMob; 126 blocos inteiros do FotMob anual (mesmo clube, competição e ID) exibidos na consulta, preservando CBF original; 34 alternativas apenas na ficha, nunca combinadas com os totais anuais.
- Na consulta, de 2.167 notas, 2.109 têm gols visíveis e 2.124 assistências; somente 94 continuam com uma ou ambas as contagens ausentes na linha principal. Com a alternativa separada, 2.110 com gols e 2.158 com assistências. 23 sem evidência nova permanecem nulos. Não foram geradas contagens artificiais.
- Alef Manga: CBF 28 jogos/1.767 min; consulta FotMob anual 28 jogos/1.769 min/5 gols/3 assistências, fonte identificada. Nenhum minuto ou estatística oficial foi sobrescrito; filtros e score usam a base primária. CSV acompanha a visualização e registra fonte.
- Testes dos 716 registros, 13.358 negativos, 10.098 overlaps entre campos da fonte sem divergência. [Auditoria técnica](docs/v131/).


### V140–V141 — recuperação técnica e financeira

- V140: 2.378 scores em 3.552 recortes, 3.093 preços, 2.951 projeções; sete notas nacionais recuperadas e identificação por fontes independentes. V141: 3.135 preços, 2.994 projeções, 2.199 recortes completos. 42 novos preços e 43 novas projeções; score inalterado. Consulte [auditoria V141](docs/v141/README.md). Dados e snapshots detalhados versionados no TCC privado; não há redistribuição desses datasets neste repositório.

