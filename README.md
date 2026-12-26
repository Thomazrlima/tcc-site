# Scout Sul

Interface web de inteligência de recrutamento do TCC de Thomaz Lima: prancheta tática, busca por posição, comparação, fichas e histórico de atletas, gráficos de desempenho, avaliação de mercado e registros públicos de afastamentos.

## Organização

- `dist/`: interface estática (HTML, CSS, JavaScript e ícones Lucide).
- `scripts/`: ferramentas de reconstrução dos conjuntos autorizados e testes automatizados.
- [TCC — trabalho acadêmico](https://github.com/Thomazrlima/tcc): artigo, análises, dados originais e documentação científica em repositório privado.
- [Aplicação hospedada](https://scout-sul-thomaz.admirablepeacock64.chatgpt.site): edição privada atual, com dados autorizados.

## Execução local

1. Obtenha o pacote privado de dados derivado do TCC (ou reconstrua os arquivos usando os scripts com as fontes licenciadas). Extraia seus arquivos de dados para `dist/`, preservando o layout do pacote. Não envie esses arquivos ao GitHub público automaticamente.
2. Execute `python scripts/prepare_offline.py` caso o pacote esteja comprimido.
3. Execute `python -m http.server 8080 --directory dist`.
4. Abra `http://localhost:8080`. Sem conjunto autorizado, a interface exibe uma mensagem de dados indisponíveis; não usa dados fictícios.
5. Com as entradas autorizadas disponíveis, execute `node --test scripts/test_rank.mjs scripts/test_formations.mjs`.

O ranking usa indicadores observados por temporada, não garante contratação ou economia. As posições cadastrais e históricas são distinguidas; mapa esquemático não é mapa de calor. Goleiros não recebem nota de produção ofensiva.

Ícones [Lucide](https://lucide.dev/) sob licença ISC, disponível em `dist/assets/LUCIDE-LICENSE.txt`. A pesquisa de interface se inspira em Wyscout, FotMob, Sofascore, DataMB, StatsBomb, Opta, ScoutDecision e Football Manager, sem reutilizar as interfaces proprietárias como código.


## Identidade visual V7
Prancheta e seletores redesenhados, cartões de desempenho com hierarquia financeira e gráficos ampliáveis. O cache de escudos por identificador de clube permanece na edição privada autorizada; os dados e marcas não são redistribuídos neste repositório.


## Divisões (V8)
Os gráficos e os seletores usam nomes legíveis e identificadores de competição. As cinco marcas visuais, com manifesto de origem, ficam na edição privada em `dist/assets/leagues/`; não são redistribuídas pelo repositório público. Os valores históricos não têm associação automática à divisão.


## V14: preenchimento automático do campo
O XI vem de escalações observadas ou de disposição esquemática do próprio recorte, sem inferir posições táticas específicas. As bases e manifestos são versionados separadamente no repositório de pesquisa privado; para executar os testes, restaure os dados/manifestos correspondentes. `scripts/test-lineup-placement.mjs` valida a alocação; `scripts/test-autofill.cjs` e `scripts/test-macro-evidence.cjs` validam os fluxos em Chromium.
