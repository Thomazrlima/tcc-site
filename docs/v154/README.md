# V154 — carga inicial e interação mais leve, sem alteração metodológica

O gargalo identificado não era só a tela inicial: o primeiro clique que requeria o motor baixava 1.511.433 bytes de JavaScript e três pacotes gzip (3.003.689 bytes), além de imagens; com rede móvel simulada a interação completa demorava mais que 10s. Mantém-se a prancheta pré-renderizada e a pesquisa já utilizável enquanto o motor completo é preparado. Após 400ms da primeira tela interativa, carrega-se o pacote em baixa prioridade e prepara-se o motor; não há pré-busca especulativa com Save-Data, conexões 2G ou aba oculta. Ao solicitar o motor, ele sempre é carregado. Mantêm-se os controles e dados originais.

O motor V154 tem 603.751 bytes; os sete módulos de dados gerados passam por pacote JSON gzip lossless de 207.888 bytes (811.639 bytes juntos, 46,3% menor que o motor anterior). Três pacotes de startup agora contêm objetos JSON e não strings JSON duplamente escapadas; 2.941.265 bytes combinados, redução de 62.424 bytes. O novo pacote preserva o conteúdo de cada fonte, inclusive nulos e números; comparado após descompressão. SHA-256 validado antes de cache, cache de prancheta versionado; fallback explícito ao motor V153 original se o novo pacote falhar. Os arquivos originais ficam disponíveis. Nenhum dado, preço, score, multiplicador, recorte, vínculo ou filtro foi alterado. Build reproduzido de forma independente: 7/7 artefatos exatamente iguais por SHA-256.

## Teste controlado
Chromium + servidor local sem compressão HTTP adicional, contextos frios independentes, três repetições por versão e condição; primeiro clique no seletor de clube aproximadamente 2,5s após prancheta visível, medir performance.mark shell:interactive e intervalo live:start→live:ready. Mobile: viewport 390×844, 4 Mbit/s download, latência 150ms e CPU limitada 4×. Sem afirmar tempo de rede real do celular do usuário; teste em laboratório próprio.
| Métrica (mediana) | V153 | V154 | Delta |
|---|---:|---:|---:|
| Prancheta visível local | 70ms | 59ms | −15,7% |
| Primeiro clique local | 998ms | 718ms | −28,1% |
| Prancheta visível móvel simulada | 1,676s | 1,779s | +0,103s |
| Primeiro clique móvel simulado | 13,044s | 9,282s | −28,8% |

Primeiro clique móvel V154: 9,163/9,874/9,282s; ainda pode haver espera percebida e redes mais lentas. Cache de retorno a 320/390/1440: prancheta exibida a 85/57/81ms, motor pronto 1.007/709/950ms locais. Sem overflow; aplicação persiste filtro de 900min após reload. A falta intencional do novo pacote resultou em fallback com os mesmos 5 KPIs. Fluxo prancheta, clubes, jogadores, busca, ficha, filtros, temporada 2025 e retorno testados, além de notas ESPN e respectivos tooltips. Exatamente [3552,3140,3013,2501,2301] (recortes, preço, projeção, score e conjunto). Não houve erro de página nas provas. A contagem e fórmula permanecem V153; o release é exclusivamente técnico. 
Reprodução: scripts source/build-wire.py + wire.py, bench.py, logs agregados e warmqa.py/targeted154.py. O Git público conserva código de build e documentação; pacotes de dados de fornecedor não são adicionados ao repositório público indiscriminadamente. O ambiente autorizado com base V153 é necessário para reconstruir o binário nativo.
