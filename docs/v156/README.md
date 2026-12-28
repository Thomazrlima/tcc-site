# V156 — aba Dados imediata
A aba Dados passa a integrar a representação rápida (snapshot) do aplicativo, obtida do navegador local com o motor integral V155 e os cinco KPIs validados (3.552 / 3.140 / 3.013 / 2.501 / 2.301). Não é um estimador, imagem de interface ou fonte paralela; é o HTML real da aba para a versão e preferências padrão. A chave de cache muda por versão, e configurações diferentes do padrão continuam carregando o motor. Links são mantidos. As demais abas e funções interativas usam o motor integral V155 quando necessário, sem alterar estatísticas, preços ou ranking. O pack de snapshot acrescenta apenas 3.212 bytes base64 (shell final +3,1 KiB). 
Em Chromium local, 390 px, 4 Mbit/s, latência 150 ms, CPU 4×, 3 execuções por fluxo e versão:
- Prancheta → Dados: mediana 12.562 ms V155 → 286 ms V156.
- URL direta ?view=sources: 13.209 ms → 1.830 ms.
- KPIs idênticos em 12 execuções, zero erros. Tempo de renderização **dessa aba** em laboratório, não tempo de carregamento de todo motor/filtragem nem medição de rede real do usuário.
A reprodução está em snapshot.py, bench.py, measurements.json e qa.py. Capturas 320/390/1440 px e verificações da transição ao perfil, cache e fallback. Nenhum novo dado nem score é publicado por esta alteração.
