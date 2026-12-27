# V135: carga inicial compacta e histórico sob demanda

## Mudança 1: mercado lossless
`market-asof-history.json` contém 31.091 avaliações de 7.247 IDs. O mesmo rótulo de fonte e URL de origem é repetido em numerosos registros. O arquivo wire `market-asof-packed-v135.json` usa dicionários de strings e conjuntos de fontes; cada linha contém índices reversíveis, data, valor e presença/ausência dos campos originais. O índice é validado antes de uso, e as observações do atleta são materializadas e memorizadas ao acessar o identificador correspondente. As fontes, URLs, datas e valores são idênticos. Suplementos e aliases permanecem íntegros, além do fallback à base integral em falha da compactada. Nenhuma observação é descartada, inclusive as mais antigas; os gráficos históricos continuam completos.

Dados originais 7.293.829 B; wire compactado 743.810 B (−89,80%). Com gzip local nível 6: 289.523 B→155.093 B, −46,43%.

## Mudança 2: dados técnicos históricos sob demanda
`player-style.json` (2.729.775 B; métricas complementares históricas de 2025) sai da carga inicial do fluxo Atual (2026). Carregamento memoizado ao acessar funcionalidades que exigem 2025: classificação histórica, comparação histórica, perfil de 2025, goleiro histórico e detalhamento histórico de encaixe. A lista histórica espera os dados completos antes de ordenar; o perfil renderiza demais seções e atualiza o painel técnico quando disponível. O manejo de falha continua equivalente (fonte opcional indisponível), sem fabricar métricas.

Redução conjunta inicial: 9.279.794 bytes brutos e cerca de 456.734 bytes no cenário de gzip local. Se o visitante entra diretamente por 2025 ou escolhe essa temporada, o arquivo histórico será solicitado. Isso não é tempo de navegação cronometrado, nem tráfego medido na produção. A melhoria vem da menor alocação de objetos, menos parsing inicial e menor carga de dados.

## Testes
`test.mjs`: igualdade exata de todas as 31.091 observações, 50.729 checagens as-of 2020–26, aliases e aplicação do suplemento; índice incompleto rejeitado. Sintaxe do app V135 validada. A integração deve testar navegador com Fluxo Atual, temporada 2025, comparação e ficha técnica histórica e atual. Não altera score, projeção, seleção nem coorte.

Aplicar em cópia do V134: `python apply.py /caminho/dist/app-v135.mjs`; gera módulo e índice compacto. A fonte integral permanece disponível.

## Interface e validação V135

- Retira "Índice geral" do seletor de ordenação (mantém "Score geral") e acrescenta "Maior lucro projetado", por diferença absoluta entre projeção e valor de referência: maiores diferenças primeiro, ausentes no fim; somente em Atual/2026, pois não há projeção temporal equivalente para 2025.
- As notas dos clubes na ficha passaram a aplicar as bandas oficiais (0–39,99 vermelho; 40–59,99 âmbar; 60–74,99 azul; 75–89,99 verde; 90–100 lima).
- Aba Dados usa diretamente o universo ativo do mesmo runtime: 3.552 recortes, 3.054 preços, 2.884 projeções, 2.167 scores. Visual por competição, barras de cobertura com seus denominadores.
- Verificação navegador: desktop seleção e ordenação real, 10 ligas, seleção de clube Série B com 20 clubes, Dados com totais consistentes. Celular: viewport nominal 390 px, área útil 375 px e largura documento 375 px; seção Dados 351 px de scrollWidth e clientWidth. Filtro mostra os dez controles, e orçamento tem o prefixo € conforme o padrão do campo tático.
- A ausência de score técnico no Uruguai (363 recortes) não equivale a nota zero; permanece item de cobertura. Não imputar um score.
