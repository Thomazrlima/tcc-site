# Avaliações e projeções vinculadas ao score de 2026

Patch local, sem publicação. A integração consiste em colocar market-paired136.mjs junto aos módulos da aplicação e mudar só o import financeiro do app de ./market-fresh-v136.mjs para ./market-paired136.mjs. Manter o módulo original como dependência. Não alterar os pacotes de inicialização. O novo módulo contém os dados aprovados, sem busca adicional de JSON. Para reverter, restaurar o import anterior. Evitar combinar com outra alteração financeira sem reauditar.

## Amostra e resultados

A unidade é liga e ID de atleta, com a maior minutagem entre as linhas do recorte. As fases não são somadas. O universo permaneceu em 3.552. O score geral finito vem de resolveCandidate. As funções marketRecord e projectionFor determinam avaliação e projeção. A disponibilidade de preço independe da elegibilidade no filtro orçamentário.

A V136 tinha 2.255 notas, 203 sem avaliação e 34 com preço sem projeção. Foram recuperados 35 preços e seis projeções dos 34 casos da segunda fila. Dos 35 novos preços, 33 permitem projetar. Restaram 168 e 30 nas duas filas. Os casos completos passaram de 2.018 a 2.057. O módulo inclui ainda seis jogadores que só ganham nota na V137.

Os dois fragmentos seguintes acrescentaram 32 notas da B e 46 da A, sem duplicação. São 2.333 notas na V137. Entre os novos, nove não tinham preço e oito tinham preço sem projeção. Três de cada grupo ficaram completos. Na V137, a correção total passou de 3.054 para 3.092 preços, de 2.906 para 2.951 projeções e de 2.079 para 2.124 completos. Os 212 sem preço passaram a 174. Nove dos 42 que tinham preço sem projeção foram resolvidos. Entraram dois nessa fila, totalizando 35. Os 933 com preço sem nota não mudaram.

## Método e limites

Usaram-se os vínculos esportivos CBF, ESPN e FotMob da temporada, data de nascimento completa, ID Transfermarkt, nome ou nome registrado compatível, clube verificado e data de atualização do próprio valor positivo em euros até 27/12/2026. A revisão de clube considera abreviações. A triagem excluiu conflitos, inclusive Mamady Cissé (janeiro na CBF e julho no perfil financeiro), outros clubes não comprovados e IDs com múltiplas ligas. O homônimo de Jhonatan do Athletic nascido em 1991 foi descartado. O cadastro 811949 de 13/07/1999 coincide com Jhonatan Paulo da Silva. O arquivo evidence.csv identifica os vínculos e fontes. As buscas são instantâneos públicos, sujeitos a atualização. Ausência de dado verificável não significa valor nulo ou atleta sem mercado.

Uma observação anterior só muda quando há atualização confirmada ou a mesma data e valor documentados no perfil. A referência anterior fica no histórico. Matías Abisab conserva a última avaliação localizada de 11/12/2025. A referência antiga não passou pela validação temporal para projetar. Alexis Bravo tem € 10 mil fora do domínio de preços do ajuste. Não se extrapolou. A previsão para 30/06/2027 usa o modelo reduzido preexistente de preço, idade e tempo desde a avaliação, com ajuste parcial por liga, ou o modelo regional sem Bolívia no treino e calibração para BOL1. Foram mantidos os limites dos quantis 0,001 e 0,999 e intervalo nominal de 90%. A cobertura boliviana observada em 2026 foi 75% em 12 exemplos. O intervalo é exploratório. Projeções condicionadas à disponibilidade de avaliações posteriores não equivalem a taxas de transferência ou à validação do alvo acadêmico de 2025.

## Reprodução

A partir desta pasta, no checkout original, executar node run.mjs e node extended.mjs, python verify.py, OPENBLAS_NUM_THREADS=1 python build.py, python stage.py, node after.mjs, node after137.mjs e python audit.py. O script de verificação depende dos caches anteriores no computador. A lista revisada é aplicada em stage.py. Apenas accepted.json é o lote final. Os arquivos verified.json e patch.json são intermediários e incluem descartes. A auditoria compara todos os recortes com halftime-v137-gaps.json e halftime-v137-coverage.json, além de verificar a preservação dos demais valores e projeções. coverage.csv detalha as quatro execuções. pending.json contém as duas filas remanescentes na V137.

Os testes python ui.py e python ui137.py usam Chromium local e servem o index.html e os arquivos reais do checkout em rotas locais com substituição do import financeiro. Os resultados estão em browser.log e browser137.log, ficha.png e ficha137.png. A busca e a ficha de Jorge Del Castillo exibiram € 200 mil e € 217 mil projetados. As de Jhonatan exibiram € 300 mil e € 293 mil. A versão pública não recebeu esta alteração.
