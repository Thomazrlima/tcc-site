# Halftime — scouting e análise de mercado

**[Acessar a aplicação](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site)** · versão de produção 90 (protocolo V95).


### V95 — novas avaliações datadas
[Relatório, fontes e cobertura](docs/RESULTADOS_MERCADO_V95.md) · [matriz](docs/market-coverage-v95-summary.json). Série A: 690/773 (89,3%) com avaliação 2025–26; Série B: 526/797 (66,0%); Uruguai: 288/680 (42,4%) entre vínculos ativos. 49 testes direcionados aprovados. Preço do ano anterior mantém data original; projeção permanece separada. Meta de 95% no total da Série A ainda não atingida.

### V91–V94 — avaliações datadas e projeção experimental
- [Cobertura financeira e fontes](docs/RESULTADOS_MARKET_ASOF_V91.md) · [validação temporal da projeção H1/2027](docs/RESULTADOS_VALOR_V91.md) · [matriz por liga e ano](docs/market-asof-coverage-v91.csv). 7.217 IDs com avaliações, 713 projeções experimentais em cinco ligas, 46 testes direcionados aprovados. A referência financeira é a última avaliação registrada até a data da temporada, mantendo a data original. Projeção não é valor intrínseco nem taxa de transferência; não determina teto ou nota esportiva. A interface pública mantém o modelo antigo apenas como pesquisa documentada, não como oportunidade. As fontes brutas e o alvo acadêmico congelado permanecem separados.

### Atualização V90

- [Caso Sport: ponta esquerda até €300 mil, correção de formação e continuidade ausente (V89–90)](docs/RESULTADOS_V89.md). Resultados exploratórios, sem transformar ausência de dado em zero.

### Atualização V88 / pesquisa V85–V86

- [Cobertura das 12 ligas por ano](docs/RESULTADOS_V82.md), [matriz de auditoria](docs/data-coverage-matrix-v77.csv) e [consulta histórica](docs/RESULTADOS_V83.md): 41 testes aprovados; preços do ano selecionado; pesquisa por jogador em 2020–2024 sem score fictício.
- [Testes de encaixe em 82 clubes e de projeção monetária](docs/RESULTADOS_V85.md); [proposta de maior influência do contexto](docs/RESULTADOS_V86.md). Não se promoveu um novo peso empírico nem estimativa de preço porque os testes não sustentam a alegação de superioridade.
- Dados de produção e fontes de pesquisa permanecem separados; os artefatos acadêmicos ficam no repositório [tcc](https://github.com/Thomazrlima/tcc). A aplicação pública contém dados derivados autorizados, não as bases brutas privadas.


Dados de 12 ligas latino-americanas, 2020–2026, com cobertura variável. A consulta por temporada, a prancheta de clubes, a comparação de atletas e a triagem por orçamento utilizam evidência datada. O checkpoint V73 de pesquisa está registrado em [metodologia e resultados](docs/VALIDACAO_HALFTIME_V73.md), [matriz de cobertura](docs/data-coverage-matrix-v73.csv) e [resultados agregados](docs/validation-summary-v73.json). A nova estimativa monetária e o índice tático definitivo **não foram promovidos** à produção. A versão 73 acrescenta 690 observações técnicas ESPN verificadas e uma opção de encaixe explicitamente experimental: [resultados V74](docs/RESULTADOS_TACTICAL_V74.md). Os preços observados não equivalem a taxas de transferência.

A versão 74 acrescenta triagem comparável de Argentina, Chile e Peru, 335 perfis de desempenho conciliados e dados biográficos ESPN para 3.465 atletas. Veja [a metodologia e comparação Sport × Flamengo × Boca](docs/RESULTADOS_V75.md), [auditoria de biografia](docs/espn-biometry-v75-audit.json) e [resultados agregados](docs/tactical-summary-v75.json). Os demais campeonatos permanecem consultáveis sem peso arbitrário. 27 testes automatizados passaram; a opção tática continua experimental.

A produção 75 oferece **Encaixe × mercado**, a fronteira entre evidência esportiva e preço de mercado datado, sem estimativa inventada. [Validação da força continental e crescimento de valor](docs/VALIDACAO_CONTINENTAL_V76.md) registra os resultados positivos e negativos e os limites de cada indicador. 28 testes automatizados e teste desktop da fronteira passaram.

## Reprodução das versões anteriores

# Halftime (protótipo acadêmico)

Aplicação de triagem, não ferramenta de negociação nem recomendação definitiva. Dados históricos de 2025, com cobertura parcial de funções específicas. O arquivo `dist/data.json` é derivado e deve ser regenerado com os insumos descritos em `dist/manifest.json`.

## Reproduzir

1. Obtenha `dados/base_tcc_5_ligas_2020_2025.csv` como `base.csv` e as previsões individuais originais de 2025 como `pred.csv` na pasta de entrada. Confira os hashes SHA-256 no manifesto.
2. Obtenha os arquivos congelados `players.csv.gz`, `games.csv.gz`, `game_lineups.csv.gz` do projeto [transfermarkt-datasets](https://github.com/dcaribou/transfermarkt-datasets). Confira os hashes do manifesto antes da reconstrução. A origem da posição cadastral é posterior ao recorte; não use essa variável como atributo histórico.
3. Execute `python scripts/build_data.py PASTA_ENTRADA dist`.
4. Execute `node --test scripts/test_rank.mjs` e `python -m http.server 8080 --directory dist`.
5. Abra http://localhost:8080. Para o diagnóstico exploratório de ranking, execute `python scripts/audit_rank.py PASTA_ENTRADA/base.csv auditoria_ranking.json`.

Não há dependências externas em tempo de execução. A classificação por função é limitada à produção ofensiva e continuidade disponíveis; não mede drible, pressão, xG, xA, qualidade defensiva, custo efetivo ou disponibilidade. O ranking principal não usa previsão de mercado. O manifesto documenta a cobertura e a versão dos dados. Não redistribua bases sem verificar as regras de uso das fontes.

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

## Interface em produção — verificação desktop

| Campo tático · Sport | Comparação com referência | Consulta histórica · Colômbia |
|---|---|---|
| ![Campo tático](docs/prints/v88-campo-sport.jpg) | ![Comparação com titular](docs/prints/v88-comparacao-titular.jpg) | ![Consulta por competição](docs/prints/v88-cobertura-colombia.jpg) |

[Relatório de QA V87–88](docs/RESULTADOS_V87.md). Capturas do site público, 2026 e recorte colombiano de 2024; não são mockups. Mobile não validado em viewport real nesta rodada.


### V96 — avaliações do Uruguai e cartão financeiro

46 avaliações recuperadas com identidade corroborada (334/680 atletas ativos com avaliação em 2025–26). O cartão mantém as estatísticas e exibe dois valores em um único bloco; data, variação e intervalo ficam na ajuda. 49 testes automatizados passaram; o caso Junior Marabel foi conferido em produção desktop. A meta de 95% para todos os atletas ativos da Série A permanece aberta.

[Relatório V96](docs/RESULTADOS_MERCADO_V96.md).


### V99 — calibração das 12 competições

[Metodologia, matriz de fatores, intervalos, validação e sensibilidade da Argentina](docs/RESULTADOS_V99_LIGAS.md). Coeficientes de assistência argentinos: 1,158 na amostra original, 0,999 na amostra ampliada. A mudança é exploratória, não uma medida causal de força. A cobertura financeira também ganhou dez avaliações verificadas. [Painel público de calibração](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site/calibracao-v99.html).


### V100 — força competitiva independente

[Pesquisa por confrontos, promoção/rebaixamento e teste de transferência individual](docs/RESULTADOS_V100_FORCA_COMPETITIVA.md). 29.493 partidas verificadas; melhora da previsão de confrontos em 2025/26, mas sem ganho ao aplicar o índice único diretamente aos indicadores de jogador. A matriz de pesquisa fica [disponível no painel](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site/calibracao-v100.html).


### V101–V106 — novo laboratório de score e ficha multifuente

[Aplicação](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site/) · [Pesquisa Opta e validação](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site/calibracao-v106.html) · [Score contextual](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site/score-contexto-v105.html) · [Estudo FotMob independente](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site/fotmob-role-lab-v105.html).

FotMob é a fonte técnica preferencial na ficha de 2026 quando o recorte está verificado; ESPN é alternativa e preserva o histórico e cobertura complementar; CBF é referência oficial brasileira; Transfermarkt é avaliação financeira datada. As estatísticas de cada fonte mantêm seus próprios denominadores. O estudo independente contém 2.600 registros jogador/clube/fase e 4.699 combinações de função, 175 clubes em 9 ligas. Os resultados são experimentais; a nota de produção ainda não foi substituída.

![Cobertura do score FotMob](dist/assets/halftime-fotmob-score-v105.png)
