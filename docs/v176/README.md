# V176 — Alinhamento do botão de ajuda dos indicadores

O seletor de resumo de Encaixe por clube herdava `justify-content: space-between`; isso deslocava o caractere “?” para a esquerda do círculo. A correção é localizada: no botão de ajuda dos percentis, flex centraliza o conteúdo nos dois eixos, preserva caixa circular 24 × 24, tooltip nativo e foco acessível. Nenhuma alteração no score, na posição, no preço, na projeção ou no motor V175.
Teste do perfil real em 320, 390 e 1440 px: medir o centro do texto e do botão, abrir/fechar explicação, verificar overflow e erros JS.
