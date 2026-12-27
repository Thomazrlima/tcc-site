# Halftime V76 — nível competitivo e alternativa ao preço previsto

## Evidência externa

A CONMEBOL publica um ranking de clubes utilizado, entre outras finalidades, para a composição dos potes das competições continentais. Ele separa o desempenho recente (janela de dez anos com depreciação temporal) do coeficiente histórico; não é uma medida de produtividade individual. Para evitar a influência do patrimônio esportivo anterior à janela, extraiu-se exclusivamente a coluna *Performance* e calcularam-se as médias dos cinco clubes com maior desempenho de cada país, com sensibilidade para três e dez; a referência relativa é o Brasil em cada edição. As edições 2023–2027 foram obtidas e verificadas por hash, data de emissão e consistência aritmética. Os poucos registros de associações não sul-americanas aparecem separados. O México não tem participação continental recente suficiente para tornar esse indicador comparável. O índice descreve a elite continental do país, não toda sua primeira divisão, tampouco as divisões inferiores.

| Primeira divisão | Proxy continental, edição 2026 (pré-temporada) | Edição 2027 (pós-2026; descritiva) |
|---|---:|---:|
| Brasil | 1,000 | 1,000 |
| Argentina | 0,681 | 0,672 |
| Equador | 0,400 | 0,382 |
| Uruguai | 0,239 | 0,234 |
| Colômbia | 0,208 | 0,206 |
| Chile | 0,189 | 0,190 |
| Bolívia | 0,185 | 0,169 |
| Peru | 0,177 | 0,185 |
| México | indisponível | indisponível |

Os fatores anteriores de tradução sobre jogadores que mudaram de liga têm outro significado: por exemplo, a transferência de produção ofensiva estimada para Argentina/Chile/Peru foi muito menos extrema que os índices continentais. Aplicar diretamente 0,18 aos gols registrados na primeira divisão peruana seria uma extrapolação injustificada. Brasil B/C/D devem permanecer diferenciadas por evidência nacional e não herdar o índice do Brasil A.

### Fontes primárias
- [CONMEBOL, ranking 2023 (edição oficial hospedada pela Federação Colombiana)](https://fcf.com.co/wp-content/uploads/2022/12/Ranking-CONMEBOL-2023_para-publicacion.pdf)
- [CONMEBOL, ranking 2024](https://cdn.conmebol.com/wp-content/uploads/2023/12/Ranking-CONMEBOL-2024-Final-1.pdf)
- [CONMEBOL, ranking 2025](https://cdn.conmebol.com/wp-content/uploads/2024/12/Ranking-CONMEBOL-2025-Final.pdf)
- [CONMEBOL, ranking 2026](https://cdn.conmebol.com/wp-content/uploads/2025/12/Ranking-de-Clubes-CONMEBOL-2026-1.pdf)
- [CONMEBOL, ranking 2027](https://cdn.conmebol.com/wp-content/uploads/2026/12/Ranking-de-Clubes-Conmebol-2027-1.pdf)
- [Manual de Clubes Sudamericana 2026, metodologia §2.5](https://cdn.conmebol.com/wp-content/uploads/2025/12/CS-2026-Manual-de-Clubes-POR-1.pdf)

## Teste temporal

Foram testados modelos Ridge fixos sobre atacantes e meias de Brasil A, Argentina, Chile e Peru, com produção anterior e futura observada, ambos recortes de ≥450 min e um único clube/liga em cada temporada. Modelo base idade/função, liga categórica, proxy continental logarítmico e liga + proxy. As edições pré-temporada do ano-alvo antecederam os resultados; o documento 2027 não participou da predição de 2026. Devido à primeira edição comparável disponível (2023), restringiu-se o treinamento aos anos-alvo anteriores entre 2023 e 2025. A reprodução de 2025 já foi examinada anteriormente e a observação de 2026 aproveita o universo adicional V75, não é um teste causal independente.

| Modelo | MAE 2024 (459) | MAE 2025 (488) | MAE 2026 (231) |
|---|---:|---:|---:|
| Persistência | .1525 | .1588 | .1501 |
| Idade/função | .1409 | .1339 | .1320 |
| Liga categórica | .1404 | .1333 | .1323 |
| Proxy continental | .1405 | .1337 | .1320 |
| Liga + proxy | .1403 | .1335 | .1326 |

No recorte de apenas 15 mudanças de liga em 2026, o MAE da liga categórica foi .0953; proxy .1069; liga+proxy .1008. O ganho global foi pequeno/inconsistente, e os resultados não sustentam a incorporação de um novo peso forte nem a extrapolação de ligas não vistas. O indicador externo passa a ser uma fonte explicativa adicional, não um multiplicador de gols. A aplicação mantém as traduções empíricas disponíveis e não iguala as demais ligas.

## Alternativa financeira operacional

O modelo monetário de V73 foi inferior à persistência de preço e superestimou a amostra barata. Não se apresenta uma estimativa não validada. A alternativa da aplicação é a fronteira de decisão entre preço de mercado datado (menor é preferível) e encaixe esportivo observado (maior limite inferior é preferível), condicional ao orçamento e à função. Um atleta está na fronteira se não houver outro com menor ou igual preço e maior ou igual nota, com superioridade estrita em pelo menos um eixo. Atletas sem evidência suficiente ou preço do ano não integram a fronteira. Não é uma economia prometida nem taxa de transferência.

Exemplo de centroavantes, €3 milhões, pool externo comum com 26 nomes e 23 aptos à nota: no Sport, Ramiro Ruiz Rodríguez (€400 mil, 54,13) aparece na fronteira acima da referência Perotti; no Flamengo, Mikael (€800 mil, 57,52) está na fronteira, mas abaixo de Pedro. O ordenamento depende da pergunta do clube, não de um valor monetário presumido. A metodologia permite concluir resultados negativos de modelagem financeira e ainda construir uma ferramenta relevante.

Reprodução: `python scripts/audit-conmebol-strength-v76.py` e `python scripts/validate-continental-proxy-v76.py`; testes de fronteira em `scripts/test-tactical-v74.mjs`. As fontes, datas, hashes, agregados e comparação temporal estão nos JSONs correspondentes.

## Alternativa prospectiva: crescimento de avaliação

Para separar prospecto de valorização de uma pretensa avaliação intrínseca, modelou-se a variação logarítmica do valor de mercado registrado de uma temporada para a seguinte. Exigiram-se valores datados nos dois anos, desempenho da temporada anterior e ≥450 min; o preço anterior, idade, função e liga de origem compõem a referência. Não se usou destino futuro. Compararam-se modelos de preço/idade/função sem produção e modelos acrescentando jogos, exposição, titularidade, gols e assistências. Treino até 2022, seleção em 2023, calibração conformal em 2024; reproduções 2025 e observação 2026. A melhor configuração na seleção foi gradient boosting com produção.

| Métrica | 2025 (1.174) | 2026 (755) |
|---|---:|---:|
| Erro absoluto log de mudança, persistência | .401 | .231 |
| Erro absoluto log de mudança, modelo | .333 | .247 |
| *Average precision* para crescimento ≥25%, modelo | .514 | .370 |
| Frequência do evento (referência sem habilidade) | .229 | .195 |
| Precisão do décimo superior, modelo | .568 | .342 |
| Cobertura do intervalo nominal 90% | 88,7% | 94,8% |

No grupo de 131 atletas cujo preço **anterior** era ≤€300 mil, a taxa observada de valorização ≥25% em 2026 foi 12,2%; a precisão no décimo superior foi 50% (amostra pequena). O *average precision* do modelo completo foi .532, frente a .518 sem dados esportivos; portanto, o incremento esportivo não é expressivo. O limite inferior da mudança projetada superou zero em apenas 0,4% do conjunto de 2026. O ponto estimado não venceu a persistência em 2026 e a classificação não estima retorno financeiro de contratação. O resultado sugere investigar ordenação de potenciais casos para observação, e não publicar preço futuro ou "economia real". Nenhum desses modelos passou à interface.

Reprodução adicional: `python scripts/validate-market-growth-v76.py`. O arquivo `docs/market-growth-validation-v76.json` contém as métricas da seleção, amostras e cortes por orçamento anterior, sem previsões individuais.
