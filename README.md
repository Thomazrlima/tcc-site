# Halftime

Inteligência de mercado no futebol latino-americano. Protótipo acadêmico desenvolvido no TCC de Ciência da Computação de Thomaz Lima, CESAR School.

[**Acessar o Halftime**](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site) · [Repositório acadêmico (privado)](https://github.com/Thomazrlima/tcc) · [Manual de marca](docs/brand/README.md)

O Halftime ajuda a montar uma lista de observação a partir de necessidades específicas do elenco, orçamento e desempenho dos atletas. Não é uma plataforma de negociação, não prevê preço de transferência nem substitui a avaliação de um scout.

## Como usar

| Função | O que permite |
|---|---|
| Campo tático | Selecionar clube, temporada, formação e vaga; partir de uma escalação observada quando disponível, ajustar a prancheta e buscar candidatos por posição e orçamento. |
| Jogadores | Filtrar por posição, idade, minutagem e avaliação de mercado; consultar uma única nota adequada ao recorte e abrir sua explicação. A aba **Todas as competições** dá acesso às observações adicionais sem confundi-las com o ranking comparável. |
| Clubes | Consultar elencos por temporada, titulares, reservas por setor e fichas individuais. Atual representa o cadastro mais recente validado; temporadas anteriores preservam o recorte histórico. |
| Ficha | Conferir trajetória por liga, clube e temporada, jogos, minutos, gols, assistências, posição, gráficos, mercado, afastamentos e procedência. Em 2026, as observações identificadas são recuperadas mesmo quando a ficha é aberta pelo elenco atual de outro clube. |
| Comparar | Comparar até três atletas ou um candidato com o titular do mesmo posto; examinar métricas, recortes e valores datados sem pressupor equivalência entre fontes. |
| Dados | Consultar cobertura, indicadores, limitações, metodologia, fontes e auditorias. |

## Fluxo em imagens

Capturas reais da V45 no navegador (viewport móvel 390×844). A V47 preserva esse fluxo e acrescenta a correção do histórico de 2026, estatísticas ESPN e navegação unificada por competições.

| Campo tático | Comparação com titular | Mercado de jogadores |
|:---:|:---:|:---:|
| <img src="docs/prints/01-Campo.jpg" width="230" alt="Campo tático"> | <img src="docs/prints/04-Titular.jpg" width="230" alt="Comparação com titular"> | <img src="docs/prints/05-Jogadores.jpg" width="230" alt="Jogadores"> |
| Ficha | Clubes | Comparação geral |
| <img src="docs/prints/07-Ficha.jpg" width="230" alt="Ficha do atleta"> | <img src="docs/prints/08-Clubes.jpg" width="230" alt="Clubes"> | <img src="docs/prints/09-Comparar.jpg" width="230" alt="Comparação"> |

[Ver tela Dados](docs/prints/10-Dados.jpg).

## Dados e score

A base original do TCC abrange Brasil A/B, Argentina, Chile e Peru (2020–2025), e permanece congelada exclusivamente no repositório acadêmico privado, para reprodução. O produto inclui recortes observacionais de 2026, Brasil C/D e outras ligas latino-americanas; a disponibilidade depende de cada temporada e métrica. O plano de migração utiliza **CBF** como referência brasileira de jogos e minutos, **ESPN** como fonte esportiva complementar no Brasil e principal candidata para dados internacionais, e **Transfermarkt** para avaliações datadas e identidade complementar. Fontes históricas descontinuadas permanecem apenas no TCC. Na aplicação, os recortes derivados necessários ao funcionamento serão substituídos por CBF/ESPN/Transfermarkt após validação por liga e ano. Nenhuma ausência é convertida em zero.

O índice exibido em produção ainda é a versão exploratória documentada (posição, produção, ajuste em métricas calibradas e estilo de jogo, conforme recorte e cobertura). Preço não constitui a nota esportiva e valor estimado não significa economia garantida. A nova abordagem por domínios, força de liga e contexto de clube foi testada como baseline exploratório, mas não promovida a produção sem validação. Consulte o [plano acadêmico](https://github.com/Thomazrlima/tcc/blob/main/docs/PLANO_MIGRACAO_E_SCORE.md), [auditoria V46–V47](docs/QA-V46-V47-ESPN.md) e o [experimento de domínios](scripts/audit-score-domains.mjs).

### Estado V57

- 116 escudos oficiais das Séries C e D convertidos para PNG transparente, com procedência preservada.
- Bases brutas e congeladas fora da main pública. Apenas código, documentação e referências necessárias à execução.

### Estado V49

O seletor de competições mostra cinco ligas com ranking e sete com observações de acesso direto. Série C/D, México, Colômbia, Equador, Bolívia e Uruguai não recebem ranking artificial enquanto preço/posição/calibração não tiverem cobertura suficiente. QA no navegador: acesso direto à Série C de 2026 retornou 187 jogadores com ≥900 min. O índice ainda é exploratório; [validação temporal e casos de uso](https://github.com/Thomazrlima/tcc/blob/main/docs/VALIDACAO_TEMPORAL_E_CASOS.md) versionados no TCC.

### Estado V48

- O orçamento segue automaticamente a temporada do elenco. 2025 usa valores observados de 2025; Atual usa valores registrados em 2026. O ranking não usa estimativa histórica como preço atual. Para temporadas anteriores, os elencos permanecem consultáveis sem ranking que use valor de ano incompatível.
- Teto reativo nos campos da prancheta e de Jogadores. Teste de David Romero (€650 mil em 2025, €5 milhões em 2026) confirma exclusão no Atual de €3 milhões. Pesos padrão protegidos; personalização sob opção avançada.
- QA: quatro testes automatizados, oito tetos/ano sobre a base real, e verificação de temporada e orçamento no navegador. 

### Estado V47

- Históricos CBF de 1.815 registros de 40 clubes A/B de 2026, indexados por identidade.
- 416 observações complementares reconciliadas da ESPN com jogos e gols corroborados; 256 conflitos de recorte mantidos separados.
- Ficha do Patrick de Paula verificada: Sport Série B, 12 jogos, 761 minutos CBF, 2 gols, 0 assistências ESPN, avaliação datada de €2,5 milhões.
- Gustavo Coutinho: histórico de 2026 recuperado pelo identificador, inclusive quando aberto no elenco atual do Sport.
- Correções de interface móvel, nota única e seletor de temporadas, com fonte preservada.

## Arquitetura e execução

Aplicação estática HTML, CSS e módulos JavaScript; não requer backend na execução local. 
- `dist/index.html`, `app.mjs`, `halftime-layout.css`: navegação, fichas, mercado, prancheta e comparação.
- `dist/rank.mjs`, `club-fit.mjs`, `league-calibration.mjs`: índices, contexto e fatores de tradução de ligas.
- `dist/latam.html`, `latam.mjs`: jogadores por competição, incluindo os recortes observacionais.
- `scripts/`: transformação, testes, auditorias e reprodução.
- `docs/`: metodologia de aplicação, referência de interface, identidade visual e controle de versões.

A cópia pública contém código e documentação, não toda a base derivada protegida. O repositório privado do TCC conserva snapshots e insumos permitidos, manifestos, documentação de acesso, resultados e dados derivados da pesquisa. Restaure os mesmos arquivos no diretório `dist/` antes de executar localmente, incluindo `player-history-2026.json` e `espn-observations-2026.json` do [snapshot acadêmico V47](https://github.com/Thomazrlima/tcc/tree/main/dados/scout-sul/espn-v47). Verifique as condições de uso e não redistribua dados/fontes de terceiros sem autorização. 

```bash
python -m http.server 8080 --directory dist
node --test scripts/test_rank.mjs scripts/test_formations.mjs
# Com os dados privados restaurados:
python scripts/build-player-history-index.py
node scripts/audit-score-domains.mjs
```

Abra http://localhost:8080. O experimento novo grava os resultados em `docs/audit-score-domains-2025.json` e não altera o índice de produção.

## Histórico de reprodução (V1–V7)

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

### V50 — dados esportivos de 2026

[Auditoria e testes](docs/QA-V50.md). Ano de desempenho e de avaliação alinhados; três casos conferidos, dois anos revisitados na interface. A cobertura de preço e o teste de personalização ainda não atendem aos critérios de promoção. A base completa e os resultados estão versionados no repositório acadêmico privado.

### V51 — complemento ESPN e mercado

[Auditoria de cobertura e sensibilidade](docs/QA-V51.md). Aplicação publicada com os dados esportivos adicionais; confirmação de encaixe preditivo ainda pendente.

### V54 — seleção e ficha

[Auditoria de interface e gráficos](docs/QA-V54.md): 12 competições, 266 clubes adicionais, 2026 visível nos gráficos mesmo com métricas incompletas. Prancheta esquemática com cargos cadastrados; não constitui XI confirmado. Dados congelados e auditorias do acervo permanecem no repositório acadêmico privado.
