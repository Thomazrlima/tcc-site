# Sport Club do Recife — auditoria de elencos V33

Universo: atletas relacionados nas partidas das Séries A e B, 2020–2026, conforme fontes de escalação disponíveis; não é todo o elenco contratual/inscrito, categorias de base ou todos os campeonatos. Todos os 315 registros do recorte têm URL de retrato após a correção: 2020 43/43, 2021 45/45, 2022 42/42, 2023 44/44, 2024 40/40, 2025 52/52, 2026 49/49. As 16 novas identidades/retratos foram validadas com resposta HTTP e inspeção visual, com duas fotos de ação identificadas por legenda do fotógrafo Paulo Paiva/SCR. URLs de fotos antigas podem expirar; são fontes externas, não re-hospedadas.

## Erros da fonte histórica
O ID de origem 43331 apontava para API-Football 0 e nome Vicente Belmar, com 576 registros espalhados entre clubes e posições diferentes. Não é prova de um jogador real. No Sport, corrigiram-se apenas os registros verificados nas súmulas: 2021, Victor Gabriel (já listado) e Juan Xavier (reserva); 2024, Dieguinho (registro duplicado, 24 minutos recuperados); 2025, Luiz Henrique (já listado) e Victor Hugo (três IDs distintos, camisa 55, cinco partidas relacionadas e um jogo iniciado/62 minutos, evidência mantida). Não reescrever o treino do TCC, nem transformar cadastro em participação. Arquivos brutos e trilha antes/depois mantidos no repositório privado.

## Metodologia
- Identidades de 2026 verificadas por nome civil, ID CBF e fontes individuais (Sofascore, Transfermarkt, FotMob e reportagens identificadas), com divergência de data documentada.
- Fotos: links externos da página individual, verificação HTTP, decodificação e inspeção visual; nenhum arquivo de imagem republicado.
- Histórico: escalação oficial de cada partida (data, clube, número) e registros brutos API-Football; remoção/união só de registros de ID zero ou duplicatas de camisa comprovada.
- Fontes, evidências e scripts reproduzíveis arquivados privadamente. Comparação usa recorte observado e preserva ausências.
