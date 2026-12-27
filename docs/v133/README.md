# Halftime V133 — escopo ativo e interface

Séries C e D são excluídas do recorte de consulta, recomendação, clube e dados por cobertura financeira/técnica insuficiente; suas fontes e experimentos históricos permanecem versionados no TCC, sem reescrever o experimento original. Dez ligas ativas, 3.552 recortes atleta × liga (3.496 pessoas), 3.054 valores de mercado (85,98%), 2.876 projeções (94,17% dos preços), 2.167 scores. A subida proporcional decorre da alteração do denominador.

- Seletor de consulta e de clubes: dez ligas com logos locais, agrupamento Brasil / América Latina, seleção visual e atalhos Todas/Limpar. Inputs do modal responsivos em duas colunas, busca de clube por competição.
- Clubes: país, liga e status separados, sem redundância de minutagem/valor no elenco.
- Ficha: valor de mercado, sem ressalva redundante (fontes/datas preservadas).
- Métricas: fallback somente para mesma identidade, fase, exposição e clube; 437 recortes faltantes recuperáveis no conjunto verificado, 63 enriquecidos. Ignacio Rodríguez: 17 indicadores verificados com 1.277 minutos e 15 jogos na fase ARG-C. Não se mistura fase e ano.
- Desempenho: retirada de 7 arquivos de C/D da carga inicial (5.153.429 bytes brutos); antecipação de downloads independentes, sem duplicar requisições; 64 arquivos de detalhe particionados. Para Ignacio, 280.826 bytes de detalhes contra 13.532.025 brutos anteriores. Isto mede bytes, não latência ponta a ponta.
- Verificações: carregamento do campo tático e seletor no navegador, 10 opções visíveis; teste real desktop e viewport 390 px em iframe. O navegador sofreu falha de renderização durante uma repetição, portanto não há declaração de tempo verificado para todos aparelhos. 
