# V91 — projeção financeira: o viés de baixo orçamento e o horizonte de observação

## 1. Diagnóstico e mudança metodológica

A previsão antiga de nível de avaliação em 2025, entre atletas com pelo menos 900 minutos, preço válido e estimativa, ficou acima da avaliação registrada em 91,2% dos 409 atletas de até €300 mil. O erro mediano em log foi +0,5083 (estimativa mediana 1,662 vez o preço). No universo completo dos mesmos critérios, a proporção foi 45,1% (1.473), e até €1 milhão, 63,3%. Logo o resultado de 90% não pode ser interpretado como descoberta de jogadores subvalorizados. O filtro selecionava o próprio alvo baixo e a regressão ao centro da distribuição favorecia previsões maiores. Não se deve impor 50/50 artificialmente, nem ajustar o modelo pela diferença sobre o preço de teste.

Testou-se uma nova regressão descritiva para nível de avaliação utilizando idade, idade quadrática, log dos minutos, gols/90, assistências/90, macroposição e liga. Foram comparados Ridge, Gradient Boosting Huber, Gradient Boosting mediana, HistGradientBoosting mediana e mediana por liga/posição. Escolha em 2023, treino até 2023, correção dos resíduos de 2024 por faixas da **predição**, nunca do alvo. A persistência do viés demonstra que recalibração simples não resolve a pergunta: em 2025, 84,8% dos 580 atletas até €300 mil tiveram estimativa acima da avaliação (45,3% global); em 2026, 86,2% dos 152 (40,6% global). Não usar essa projeção de nível em produção.

Há outro problema: as avaliações de 2026 concentravam-se em maio e junho, enquanto 2025 continha muitas avaliações em novembro/dezembro. Comparar a alteração anual indistintamente mistura horizontes. A projeção anual repetida também perdeu para a persistência em 2026 (MAE log 0,2586 para 0,2310). A nova pergunta estimada é **a próxima avaliação publicada até 30 de junho do ano seguinte**, condicionada a uma nova avaliação realmente observada nesse período, e não o preço de transferência, valor intrínseco, lucro ou economia.

## 2. Insumos, identidades e protocolo

A execução utilizou o checkout V90, a atualização de preços da V91 (patch2), e os snapshots de avaliações Transfermarkt via dcaribou e salimt preservados no ambiente. Seleção por identidade canônica TM previamente comprovada; 7.214 identidades e 138.549 observações datadas de mercado, sete conflitos de data/valor excluídos. A data real foi preservada. Preço ausente não é zero; preço anterior pode ser referência de entrada, mas nunca é um alvo novo imputado. As fontes, hashes SHA-256 e resultados por recorte estão em `value-validation-v91.json`. A base acadêmica congelada original não foi substituída.

Unidade: um único atleta/temporada de origem, idade, posição ampla e produção esportiva observadas nas cinco ligas originais, mínimo 450 minutos; excluíram-se recortes múltiplos, falta de gols/assistências/minutos/idade, observações financeiras conflitantes, avaliações anteriores com mais de 730 dias e recortes com data de referência posterior a 31/12 do ano de origem. O preço-base é a avaliação real mais recente até 31/12 do ano anterior ao alvo. O alvo é o último preço efetivamente publicado entre 01/01 e 30/06 do ano seguinte. Não se exige estatística do ano-alvo, para evitar seleção de atletas por dados posteriores à projeção.

Variável resposta: log(preço alvo / preço-base). Foram comparadas persistência (preço-base), Ridge, Gradient Boosting Huber e quantílico mediano, HistGradientBoosting quantílico, com idade, idade², log(preço-base), log(1+dias desde preço-base), liga, macroposição; as variantes esportivas acrescentaram log(1+minutos), gols/90, assistências/90. As transformações de padronização/categorias são ajustadas apenas no treino. O fator de encolhimento da previsão de variação rumo à persistência pertence à grade predefinida {0,25; 0,5; 0,75; 1}. Critério de seleção: MAE em log **em 2023**, incluindo a persistência. Modelo selecionado: Gradient Boosting Huber esportivo, 150 árvores, profundidade 2, taxa 0,05, multiplicador 0,5 da alteração prevista. Treino inicial em alvos 2021–2022; refit até 2023; correção da mediana dos resíduos na calibração de 2024 por faixas de **preço-base** [<€300 mil, €300 mil–<€1 mi, €1 mi–<€3 mi, ≥€3 mi]. Nenhuma faixa foi escolhida pela distribuição dos alvos futuros. O preço previsto é exp(log preço-base + 0,5 × variação Huber + mediana de resíduo da faixa). O experimento de 2025/2026 é retrospectivo e não teste independente, porque resultados desses anos já foram examinados em versões anteriores.

Intervalos: quantil empírico conservador dos resíduos absolutos em log em 2024, com correção de tamanho de amostra para 90%. Inicialmente raio global = 0,5482 (×/÷1,73); na análise de heterogeneidade, raios por faixas de preço-base = 0,9259 / 0,5255 / 0,5461 / 0,4575. As faixas foram predefinidas por orçamentos disponíveis; a inclusão de intervalos condicionais após a análise anterior é exploratória e requer novo teste prospectivo. Para o orçamento mais baixo, a amplitude chega a ×/÷2,52 e não permite concluir que uma pequena diferença positiva seja oportunidade.

## 3. Resultados do horizonte igualado

MAE log compara erros proporcionais; erro absoluto mediano em euros é apresentado separadamente. O orçamento é definido ANTES da previsão, pelo preço-base. Em 2024 houve 1.231 observações para calibração.

| Ano alvo, recorte | n | Persistência MAE log | Mercado apenas MAE log | Desempenho + mercado MAE log | Acima do alvo | Razão mediana previsto/observado |
|---|---:|---:|---:|---:|---:|---:|
| 2025 geral |1.323|0,2485|0,2422|0,2387|56,7%|1,029|
| 2025 base ≤€300 mil |302|0,2642|0,2564|0,2591|57,9%|1,065|
| 2026 geral |1.443|0,2381|0,2295|0,2237|54,1%|1,017|
| 2026 base ≤€300 mil |303|0,2894|0,2751|0,2612|61,1%|1,051|

IC95% de diferença pareada em MAE log, 1.000 reamostragens por atleta (uma observação por ano, semente 20261227): geral 2025 [−0,01412; −0,00534], geral 2026 [−0,01783; −0,01067], base ≤€300 mil 2025 [−0,02200; +0,01063], e 2026 [−0,04014; −0,01717], sempre comparando com persistência. Em 2026 o modelo esportivo também supera o melhor modelo exclusivamente de mercado escolhido em 2023: IC95% geral [−0,00845; −0,00295] e base barata [−0,02405; −0,00393]. Em 2025 o intervalo da diferença vs mercado apenas inclui zero nos dois recortes. Portanto o ganho global é promissor, mas a vantagem esportiva no baixo orçamento ainda não se sustenta uniformemente nos dois anos. No recorte base ≤€300 mil, a mediana do erro monetário absoluto em 2026 foi €22.975. Para o conjunto geral foi €97.987.

Intervalos por faixa de preço-base: em 2026, 91,6% das avaliações efetivas caíram dentro da faixa geral. No orçamento ≤€300 mil, 93,4% dentro, 1,0% abaixo do limite inferior da projeção e 5,6% acima do limite superior. Em 2025, cobertura geral 90,7% e de baixo orçamento 95,0%. Assim, 61,1% de diferenças pontuais positivas não equivalem a 61,1% de oportunidades. Mesmo o 1,0% fora do intervalo não prova que uma negociação teria sido vantajosa.

## 4. Expansão das ligas — teste separado

Além do núcleo de cinco ligas, cruzaram-se dados observados CBF/ESPN/AUF obtidos nos novos recortes com identidades verificadas e data de nascimento estável da fonte de cadastro; rejeitaram-se recortes duplicados, fontes API anteriormente desativadas, situações sem participação observada e conflitos. Teste secundário de **mercado apenas**, sem fingir assistências ou posição fina. Liga e macroposição entram como categorias; macro ausente consiste em categoria desconhecida, não posição inventada. 2.109 alvos em 2025 e 2.157 em 2026; Huber de mercado, variação encolhida 50%; MAE log geral 0,2529 vs 0,2637 em 2025, e 0,2615 vs 0,2759 em 2026.

| Liga adicional, alvos 2026 | n | Produção completa | MAE persistência | MAE mercado |
|---|---:|---:|---:|---:|
| Série C |32|0|0,861|0,802|
| Série D |0|0|—|—|
| México |324|259|0,325|0,302|
| Colômbia |293|237|0,315|0,323|
| Equador |56|0|0,373|0,351|
| Bolívia |0|0|—|—|
| Uruguai |9|0|—|—|

O teste introdutório da Série C tem amostra de treino/calibração escassa; Uruguai não atingiu mínimo de dez casos para sequer divulgar erro por liga. Série D e Bolívia não tiveram alvos semestrais elegíveis nesta definição. Isso não significa inexistência de atletas ou de preços: significa ausência da conjunção origem temporal, participação observada, identidade e avaliação nova até junho. Colômbia piorou explicitamente; não promover peso/modelo para as sete ligas adicionais só por apresentar ganho agregado. O estudo sugere ampliar a coleta de eventos e testar o modelo esportivo para Colômbia/México separadamente.

## 5. Projeções de pesquisa para 2027 (não operacionais)

Arquivo `research-2027-h1-projections.json`: previsão mediana e limites por atleta, ancorados em valor realmente publicado em 2026, preço/data iguais ao recorte financeiro conciliado, identidade canônica única, posição macro e estatísticas de 2026 observadas, mínimo 450 minutos, cinco ligas originais. Horizonte 30/06/2027; entradas até 27/12/2026. Modelo congelado como no experimento e sem refit com 2025/2026. 713 registros elegíveis de 1.859 atuais no núcleo, sendo Argentina 249/251, Série A 293/750, Série B 90/774, Chile 39/42 e Peru 42/42. A condição mais conservadora exclui dez casos com referência de preço apenas de 2025, mesmo que possam utilizar tal referência na consulta/filtro de mercado. Ausências de assistências (302 Série A e 557 Série B), idade (12/104), gols (30/21), baixa minutagem (283/289) e vínculo múltiplo reduzem a cobertura; contagens de critérios se sobrepõem. Nada foi imputado.

Este arquivo não deve ser apresentado como “valor real” do jogador, “economia”, prova de subvalorização ou ranking por preço previsto. É uma projeção de avaliação futura e somente uma hipótese de pesquisa. A recomendação esportiva e o teto real de orçamento continuam separados. Em 2027, antes de examinar as avaliações-alvo, congelar artefatos/assinaturas e os critérios de teste, para obter a primeira validação prospectiva genuína. Se apresentado em interface experimental, deixar data-base, horizonte e intervalo visíveis e não usá-lo como filtro de orçamento.

## 6. Reprodução

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python validate_value_v91.py \
  --site /checkout/halftime-v90 \
  --market-patch /checkout/enriquecimento-v91-patch2 \
  --source-dir /caminho/snapshots \
  --out ./resultados-v91
python render_value_v91.py ./resultados-v91/value-validation-v91.json ./resultados-v91/value-validation-v91.png
```

Python, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, SciPy e Matplotlib 3.10.8. Os arquivos de entrada são preservados separadamente, com hashes no resultado. As tabelas JSON incluem todas as variantes da grade, subgrupos, intervalos, erros, cobertura e resultados negativos; o arquivo individual de projeções é um artefato derivado separado. Os sete registros CBF/TM de avaliação de 2025 da rodada seguinte patch3 não modificam os alvos 2026 do experimento patch2 e não foram incorporados retroativamente. 

## 7. Aplicação experimental V92–93
A produção exibe projeção H1/2027 somente quando o ID canônico, liga, data e preço-base coincidem exatamente com a avaliação mostrada ao atleta. São 713 projeções utilizáveis, sem substituição do preço observado e sem alterar classificação esportiva ou orçamento. No caso Sport PE ≤€300 mil, Mauro Valiente: avaliação €175.000 em 22/05/2026; projeção mediana €171.000, intervalo empírico €68.000–€431.000. A variação pontual de −2,29% não é certeza de perda nem recomendação de contratação. Dadá e Iago não possuem projeção por falta de dados completos. A reprodução do modelo foi executada duas vezes, retornando métricas e projeções idênticas. Hashes SHA-256 de resultados: 5be44bebb6309f796afb025a749b9ecbd4951c08f0ef21f960c2af97f6190f13; de projeções: f2a2855fb4d790728d0611dd4041c268be129b31574751f9c1fcd75e0b289cf4.
46 testes direcionados aprovados (incluindo orçamento, identidade, anos, validação de limites, duplicidade e âncora), e revisão desktop em produção da prancheta e ficha. QA mobile não executado. Na V93, ficha de atleta internacional sem biografia histórica passou a usar os campos da própria observação atual, preservando nome e retrato do jogador.
