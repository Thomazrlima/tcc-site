# V161 — recuperação de métricas parciais observadas para atletas sem nota

28/12/2026. Parte-se dos 145 recortes brasileiros com ≥300 minutos e sem score, observados no motor V160 (39 A, 106 B; 21 com ≥900). O objetivo é aproveitar os dados disponíveis sem inventar métricas nem nota. Nenhuma nova coleta de FotMob; uso exclusivo do acervo já preservado.

## Validação e cobertura
Para aceitar a identidade: clube conciliado com duas evidências, fonte CBF persistente, DOB único e coerente, nome/alias conciliado, mesma temporada/liga, jogos idênticos, diferença de exposição até 10 minutos. Lista integral de aparições sem duplicatas: jogos, gols, assistências e minutagem reconciliados com histórico do atleta e o recorte do provedor. Gols CBF conhecidos não podem divergir; se ausentes, exigida confirmação pelo ESPN previamente verificado. Não preencher métrica ausente com zero. Taxas /90 calculadas de contagens da própria competição e exposição do provedor, sem misturar minutos CBF.

70/145 passam (25 da Série A, 45 da B), 458 métricas observadas. Os outros 75: 40 sem censo único/coerente, 25 DOB ausente/conflitante, 7 identidade ou lista integral não conciliada/sem cache, 3 recortes multiclube. Após comparar com as fichas V160: **53 novos recortes técnicos**, 16 existentes enriquecidos, um sem novo campo, 406 valores adicionados. Valores existentes preservados integralmente, inclusive dez valores xA mais precisos do que o zero arredondado da classificação. Campos adicionais: xG, xG no alvo, xA, chances, grandes chances criadas/perdidas, pênaltis conquistados/cometidos e erros que geraram finalização. O rótulo de erro por finalização não é erro que gerou gol.

O painel aprovado Resumidas/Avançadas continua único. Quando a observação ESPN verificada já era mais completa, preserva-se como fonte principal da seção avançada; exibem-se separadamente apenas as métricas FotMob não disponíveis no ESPN. Fonte e exposição próprias; nenhuma média cruzada, nenhuma duplicação de métricas nesse caso.

## Nota
65/70 falham na cobertura mínima e/ou métricas essenciais da posição, 5 sem função específica confirmada. **Nenhuma nota adicionada**. Uma lista de contribuição ofensiva parcial não sustenta a avaliação completa de goleiro, zagueiro, volante ou atacante. Reproduzir gate.py; o modelo operacional permanece o V160 (2.503 scores, 3.140 preços, 3.013 projeções e 2.301 recortes completos de 3.552). Dados observados úteis à triagem não equivalem a uma validação de score comparável. A cobertura de 21 sem nota com ≥900 permanece.

Exemplos: Dodô tem 16 jogos, 1.358 min na fonte, 5G/2A, xG 4,9 e xA 4,7; Bruno Santos 16 jogos, 1.395 min, 11G/3A e xG 8,8; Zé Lucas (Sport) 14 jogos, 993 min, 0G/0A, xG/xA 0,8 e 9 chances criadas. Não atribuir essas métricas parciais a uma nota defensiva.

## QA
70 perfis e 70 painéis positivos, 420 negativos (identidade, exposição, temporada/clube), comparação com mapa real 70 recortes antes/depois, nenhum valor existente sobrescrito. Fichas Dodô, Bruno Santos, Zé Lucas, Gabriel Pires, Diego Caito e Neto, 390/1440px, sem erro ou overflow; teste cache e fallback 320/390/1440. Nenhum dado de partida, mercado ou modelo financeiro alterado. Versionar somente código, resultados derivados permitidos, hashes e metodologia; não redistribuir HTML bruto.
