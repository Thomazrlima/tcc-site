# V136 — carregamento, coerência e cobertura

A V136 preserva os dados antigos e o modelo de score. O runtime aceitou 88 scores adicionais (37 A e 51 B), com identidade/clube/fase/explicitação da exposição e comparações de indicadores. O motivo estrutural era uma competição estadual em mainLeague apesar do bloco firstSeasonStats de Série A/B estar explicitamente identificado em statSeasons. Não igualar CBF e FotMob quando a exposição diverge.

- Série A: 347/750 (46,3%); entre ≥600 min 347/426 (81,5%). Série B: 316/774 (40,8%); ≥600 314/435 (72,2%).
- 22 novos vínculos financeiros datados, sem alteração dos anteriores: 2.906/3.054 (95,15%). 3.552 recortes, 2.255 scores, 2.018 com score+preço+projeção, 203 com score sem preço, 1.002 com preço sem score. 34 com score e preço sem projeção. Não confundir denominadores nem esconder lacunas.
- Felipe Vizeu e Wilinton Aponzá exibiram nota de encaixe 39,47 e 67,17 no contexto Sport na prévia. Outros casos ainda não têm prova técnica suficiente.
- Uruguai: FotMob indica hasDeepStats:false; AUF apresenta minutos/gols e ESPN não disponibilizou boxscore individual na amostra. Não há equivalência de indicadores para o score atual. Continuar consulta descritiva; não apresentar score artificial.
- Otimização: os 66 documentos JSON iniciais (26.139.178 bytes brutos) foram empacotados sem perda em três arquivos gzip (3.003.689 bytes). O app inicia as três requisições simultaneamente, decompõe arquivos na demanda e usa o original se o bundle falhar ou DecompressionStream não estiver disponível. Cada arquivo foi reconstruído byte a byte e tem SHA-256 no relatório. Não alegamos redução de 89% sobre o tráfego comprimido original; o ganho principal é eliminar a cascata de requisições. A recarga local até Sport CR levou 1,4 s em uma execução; confirmar produção.
- A tabela Dados foi computada pelo runtime, sem alterar os números para parecer completa.
