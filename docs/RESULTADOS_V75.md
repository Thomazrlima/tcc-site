# Halftime V75 — ampliação comparável e dados biográficos

## Fontes e escopo

Foram consultados 340 atletas com identidade persistente, posição cadastrada, nascimento e ≥900 min em três competições que já tinham fatores de tradução históricos. Argentina: 253; Chile: 44; Peru: 43. Em Argentina e Peru somaram-se duas fases regulares ESPN disjuntas, sem mata-mata, somente quando os quatro totais (minutos, jogos, gols e assistências) coincidiram com a observação anteriormente verificada. No Chile, a fase regular foi confrontada do mesmo modo. Todos os 340 retornaram recorte válido; excluir uma identidade simultaneamente presente no Brasil e quatro linhas em duplicidade entre ligas deixou **335 atletas**, **330 com valor de mercado observado de 2026**. A posição é cadastral quando não há prova de posição em campo. Os outros sete campeonatos permanecem consultáveis, sem equiparação por ausência de coeficiente validado.

A consulta biográfica cobriu 190 elencos ESPN de dez ligas; os 190 responderam. O vínculo atleta-fonte foi feito por identificador persistente e data de nascimento exata, não por semelhança de nomes. Foram encontrados 3.465 atletas com campos complementares, incluindo nacionalidade e nascimento em todos, altura em 2.881 e peso em 2.716. A altura/peso em cm/kg foi convertida somente quando a ESPN demonstrou polegadas/libras no campo de exibição; não houve conflito agregado. As medidas de 2026 não substituem valores históricos existentes e não integram o score. C/D não têm esse recorte de elenco ESPN disponível.

## Validação do encaixe

Os candidatos continuam filtrados pela função exata. Percentis de microestatísticas são calculados na mesma liga e família de função se houver ≥15 observações válidas e não constantes. Se a amostra específica não atinge esse limiar, utiliza-se o grupo de macroposição da mesma liga, também com ≥15 observações e variação, identificado explicitamente no detalhamento. O universo permanece separado por liga; não se inventa valor, evento ou ajuste de força. Essa ampliação de referência foi adotada para evitar que métricas comprovadas ficassem inutilizáveis por apenas uma diferença marginal na amostra de pares, sem baixar o limiar. Não é uma afirmação de equivalência entre diferentes funções. A triagem continua opcional e experimental.

Dos 36 cenários fixos Sport × Flamengo com orçamento e posição idênticos, V75 apresentou 18 ordens diferentes, 16 iguais e 2 sem comparação (V74: 12/13/11). A diferença de ordem não é evidência automática de qualidade. Para centroavante até €3 milhões, o pool comum aumentou de 9 para 26 e os candidatos com dados suficientes de 3 para 23. A sobreposição do top 5 Sport × Flamengo foi 2/3 (4 em comum, 6 na união). O comparador de referência utiliza maior titularidade entre função observada quando disponível, ou posição cadastrada e titularidade da fonte quando não há observação de função. Não equivale a escalar o jogador.

Exemplo documentado: Sport tem Perotti como referência observada (40,8 pontos conservadores); a lista exploratória inclui Ramiro Ruiz Rodríguez (54,1), Marcelo Torres (51,2), Mikael (50,5). Flamengo tem Pedro (77,5); Mikael aparece com 57,5 e nenhum dos primeiros candidatos desse orçamento supera o limite superior da referência. Boca tem Merentiel (73,0; função cadastrada), e Mikael (57,4) também não supera a referência. Assim, o mesmo atleta pode ser um possível reforço num clube e não indicar melhora em outro. A comparação não demonstra adaptação causal, taxa efetiva de transferência nem qualidade absoluta.

O resultado mantém a produção por liga como padrão e restringe o encaixe experimental à evidência disponível. A estimativa financeira reprovada em V73 não foi reintroduzida. O estudo deve apresentar tanto o ganho de cobertura quanto as limitações de comparação, a validação temporal e o teste de sensibilidade.

### Reprodução
`python scripts/collect-espn-latam-tactical-2026.py` → `python scripts/build-current-latam-tactical-v75.py`
`python scripts/collect-espn-biometry-v75.py` → `python scripts/build-espn-biometry-v75.py`
`node --test scripts/test-current-latam-tactical-v75.mjs scripts/test-tactical-v74.mjs scripts/test-career-series.mjs`
`node scripts/audit-tactical-v75.mjs` → `python scripts/report-tactical-v75.py`

Matrizes e resultados agregados são versionados; os recortes de eventos individuais são gerados pelas rotinas documentadas com os identificadores e fontes. Não redistribuir cópias de origem sem condições de uso verificadas.
