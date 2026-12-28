# V169 — abertura imediata dos filtros, cálculo integral preservado
28/12/2026. O usuário relatou que a primeira ação demorava em torno de dez segundos. A medição local da V168 confirmou que abrir os filtros iniciava todo o motor de dados e bloqueava a interação. A V169 inclui no shell o HTML real do diálogo produzido pelo motor V168 em preferências padrão (mesmo estilo, dez ligas, atalhos e controles). Não é um formulário alternativo, não é imagem e não simula lista de resultados. A pessoa pode abrir, editar e cancelar imediatamente; ao aplicar, o rascunho passa ao motor integral, revalida orçamento, idades e ligas, restaura os controles e chama a ação real. A navegação durante o cálculo não perde o rascunho confirmado. Configurações salvas distintas, falha de pacote e contextos históricos mantêm o motor integral. Sem persistência de rascunho cancelado. Nunca mostrar um ranking fictício enquanto o motor está carregando.

Teste em Chromium local, 390px, 4 Mbit/s, latência 150 ms, CPU 4×, três execuções por versão, contexto frio. A abertura é medida do clique à disponibilidade do diálogo; aplicação do clique até motor pronto e filtros corretos persistidos. Pausa de três segundos simulando edição, excluída dos tempos de ação.

| Etapa (mediana) | V168 | V169 |
|---|---:|---:|
| Primeira visualização | 1,991 s | 1,910 s |
| Abrir filtros | 10,674 s | 0,240 s |
| Aplicar filtros e persistir | 0,382 s | 6,625 s |
| Soma abrir + aplicar | 11,056 s | 6,879 s |

Abertura 97,8% mais rápida, soma das ações 37,8% menor na simulação. O tempo de aplicação aumenta porque o motor deixa de bloquear a abertura. **A primeira filtragem ainda não é instantânea**; a amostra não mede a conexão real do usuário nem todos os fluxos. Shell +6 KiB minificado; motor V168, dados, notas, modelos, valores e APIs permanecem byte-idênticos. KPIs 3.552 / 3.140 / 3.013 / 2.511 / 2.309 preservados.

QA 320/390/1440: abrir antes de live:ready, preservar layout, todos/limpar ligas, orçamento inválido, idade inválida, nenhuma liga selecionada, cancelamento, atalhos, opção avançada, recalcular com 500 mil/900 min/A+B, persistir preferências, warm reload. Teste adicional: alteração dos pesos 60/25/15, recência 90 dias e posição confirmada preservadas. Navegação durante aplicação preserva a decisão; filtro de Jogadores testado com falha simulada de pacote e fallback integral. Zero erros de página. Não altera regras do score personalizado nem desempenho técnico. Reproduzir patch-shell.py, snapshot.py, qa169.py, qa-custom.py, qa-pending.py e bench.py; dados do motor arquivados internamente sem redistribuição de snapshot bruto.
