# V175 — Identificação de posição com evidência independente (28/12/2026)

## Procedimento e resultados
Auditoria de recortes sem função específica, preservando os dados e as notas da V174. A vinculação exige atleta, temporada, equipe e registros de jogos/minutos/gols compatíveis; a função observada exige predominância no registro de partidas. A posição cadastral não é convertida em função observada nem concede pontuação ou percentis.

| Atleta | Liga | Função | Evidência | Score anterior |
|---|---|---|---|---|
| Kadu (Goiás) | B | PE | Cadastro validado, funções mistas | 51,85 |
| Railan (Cuiabá) | B | LD | 16/19 partidas como LD; 1.335/1.399 min | 40,38 |
| Gustavo Cazonatti | A | MC | Cadastro e vínculo verificados | ausente |
| Ziyech | A | PD | Cadastro e vínculo verificados | ausente |
| Emaxwell | B | PE | Cadastro e vínculo verificados | ausente |
| Nacho Sosa | A | VOL | Cadastro e vínculo verificados | ausente |
| Felipe Vieira | B | ZAG | Cadastro e vínculo verificados | ausente |

As ligas e posições estão identificadas nas evidências de cada recorte. Os dois registros com score já existente também tiveram datas de nascimento conferidas na CBF (Kadu 03/03/2002, Railan 10/03/2000). Cinco registros sem score permanecem sem nota; não se imputaram métricas. Duas consultas pontuais a identificadores oficiais retornaram HTTP 500 mesmo após nova tentativa; não foram contornadas. Casos com divergência de equipe, ausência de testemunho verificável ou função sem predominância permaneceram indeterminados. Não foram efetuadas novas coletas automatizadas do FotMob; utilizaram-se registros previamente preservados.

## Validação e limites
138 asserções unitárias; comparação integral dos 3.552 recortes: sete mudanças de função e nenhuma diferença em score, preço, previsão ou demais campos comparados. 432→425 sem função específica; entre pontuados, 30→28. Entre brasileiros sem score e ≥300 minutos, 31→26 sem função. O total de 137 sem score nesse grupo não mudou. Preservados 2.511 scores, 3.140 preços, 3.013 projeções e 2.309 recortes conjuntos. Goleiros: 152/189 com defesas/90 e 128 com porcentagem. O teste de interface em 320, 390 e 1440 px passou sem erros de JavaScript, distinguindo função observada e cadastro e sem mostrar percentis para Ziyech, que não tem nota. Snapshot de consulta: 369 atletas únicos, KPIs iguais ao motor.
Não se trata de recalibração do modelo. Os dados de origem e os vínculos validados encontram-se no acervo de pesquisa; os artefatos derivados e o teste são versionados.
