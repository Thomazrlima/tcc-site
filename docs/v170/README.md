# V170 — indicadores de goleiro nos resumos
28/12/2026. A auditoria integrada V169 confirmou defesas e taxa de defesa na comparação de goleiros, mas os cards da prancheta e do mercado móvel mostravam gols/assistências. A tabela de mercado quando filtrada por goleiro também tinha colunas de atletas de linha; a prancheta atual apresentava controles legados de recorte parcial 2025 que não mudavam a consulta 2026.

A V170 muda **somente apresentação**. Nos cards atuais de goleiro e na tabela filtrada exclusivamente por goleiro: jogos, minutos, defesas e % de defesas. Quando há recorte ESPN técnico 2026 verificado, usa-se exposição e métricas da mesma observação, com rótulo ESPN 2026, preservando registro CBF primário, FotMob de score, orçamento, preço, histórico e projeção. Quando defesas não são observadas, exibe-se —, nunca zero artificial. Taxa percentual utiliza a lógica existente; não estimar total de defesas a partir de uma taxa arredondada. Atletas de linha e tabela de posições mistas preservam as colunas esperadas. Os modos históricos de goleiro 2025 só aparecem nesse contexto; nenhuma alteração nos dados nem na classificação.

## Prova
- 185 recortes com função goleiro no universo atual; 95 com defesas observadas exibidas e 94 com taxa de defesas verificável. A=42, B=30, ARG=17, CHI=2, PER=4 com defesas; outras ligas e lacunas permanecem visíveis como ausência. Esses números não são censo de goleiros.
- Gabriel Delfim: 10 jogos, 900 minutos, 37 defesas e 75,51%, exatamente a métrica da comparação V169; mantém score de encaixe 77,18 e geral 77,11, preço €300 mil. Diferença entre notas é contexto, não duplicata.
- 16 verificações unitárias de recorte/identidade/ano/função/nulos/zero observado. Comparação de 3.552 recortes do motor geral com V168: igualdade integral. KPIs 3.552/3.140/3.013/2.511/2.309 inalterados. Pacote de dados gzip SHA256 9bd366d74a7c9ffdeb64811b9e19315dcd0fd3af7ae60e7c806b751f662a6b0f idêntico.
- Prancheta e consulta em 320/390/1440 px, seleção por goleiro/CA, campo e modo atual, rótulos, taxa, retorno a gols/assistências nos atletas de linha, orçamento €3M, ausência de overflow e erro JS. Cache quente, 900 minutos e falha simulada do pacote wire confirmados nos três tamanhos; fallback integral.
- Não implica que as 185 notas estejam completas ou que a comparação tenha dados idênticos entre provedores. Não houve nova coleta nem ajuste de score.

Reproduzir keeper-card-v170.mjs, test-keeper170.mjs, patch.py, qa170.py, audit170.py e warmqa170.py com o dist local e o acervo de testes autorizado.
