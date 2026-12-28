# V141 — novas avaliações e projeções ancoradas (27/12/2026)

Publicação nativa concluída (V137 da hospedagem, revisão V141 do Halftime). 3.552 recortes atleta×liga; 3.135 valores datados (+42), 2.994 projeções (+43), 2.378 notas (sem alteração) e 2.199 completos (+43). 136 notas sem preço (−42), 893 preços sem nota, 43 nota+preço sem projeção. Série A/B continuam 94,13%/87,82% entre >=600 min. Uruguai sem score técnico validado. 

55 candidatos financeiros de Transfermarkt foram confrontados com V140. 50 passaram pelos controles de identidade, fontes locais, nascimento independente, clube/temporada, ID canônico, unicidade, ausência de conflito histórico e âncora anterior; 42 novas avaliações, 2 atualizações de data e valor, 6 reforços de âncora. 5 quarentenas: 3 sem testemunha independente de nascimento, 2 multi-liga. Valores anteriores foram preservados. O preço observado não depende da aprovação do prognóstico. 43 projeções H1/2027 usando o modelo já validado por liga (preço datado, idade, recência, agrupamento parcial); 7 não passaram pelos limites de validação (4 liga, 2 domínio, 1 recência). Referências históricas anteriores não foram reescritas; ano de atualização preservado. As projeções não são preço de transferência nem economia garantida.

Teste em tempo de execução integral (3552), QA desktop: Rodrigo (Cuiabá), Heitor (Chapecoense), Sánchez (Ceará), exibição preço e projeção; mobile 390px sem overflow, zero erros JS. Build regenerou snapshot de busca, shell, engine e hash de cache. 

O repositório público contém lógica de aplicação e auditoria agregada; a entrada detalhada e arquivos de hospedagem com dados permanecem no TCC privado. Reproduzir: aplicar lógica pública com batch detalhado, mantendo as chaves de identidade/ano/clube e âncora. Dados-fonte são registros datados das fontes indicadas, não snapshots HTML redistribuídos. 

Para reconstrução pública, a dependência `market-paired-v141-data.mjs` deve exportar a entrada validada e privada do TCC. O bundle hospedado tem esses dados incorporados, não incluídos neste repositório público.
