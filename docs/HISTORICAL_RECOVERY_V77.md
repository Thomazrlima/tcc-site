# Recuperação histórica ESPN — protocolo V77 (em execução)

O recorte anterior de quatro ligas latino-americanas (Colômbia, Equador, Bolívia e México) contém temporadas em fonte legada e alternativas parciais do ESPN. O procedimento prioriza 2025 antes de 2024 e anos anteriores. O censo usa identificadores de clubes da própria ESPN na edição solicitada. No México, consultam-se também as equipes da temporada ESPN anterior: a convenção do provedor não é idêntica ao ano-calendário. Só entram partidas cujo identificador e ano solicitado, data efetiva no ano civil, dois clubes do campeonato e status concluído sejam verificáveis.

As partidas são deduplicadas pelo identificador, e a reconstrução da minutagem segue o protocolo V72 de eventos de substituição e disciplina, tempo regulamentar de até 90 minutos e verificação de soma da exposição da equipe. O placar deve ser conciliado com eventos de gol; não se inventam autor ou assistências ausentes. Quando a cobertura é incompleta, o recorte não se transforma em temporada integral. Dados legados e alternativos ficam preservados em arquivos e metadados separados.

A promoção da vista oficial a principal exige censo de agendas completo, ≥90% das partidas verificadas no campeonato e ≥90% em cada clube. Recortes de pelo menos 50% podem ser apresentados em vista separada com a cobertura explícita, sem ranking validado. Nomes não são chaves de jogador: ESPN ID persistente e vínculos Transfermarkt confirmados; preços somente datados no ano. Não gerar URL de retrato presumidamente válida a partir de um ID. Os valores originais preservados não serão substituídos por médias, projeções ou lacunas convertidas em zero.

1. `python scripts/collect-espn-historical-season-match-v77.py 2025`
2. `python scripts/audit-espn-historical-season-match-v77.py 2025`
3. `python scripts/build-historical-season-match-views-v77.py 2025` (somente quando a coleta e auditoria estiverem encerradas).

O protocolo pode ser repetido para outros anos quando as fontes tiverem disponibilidade real. A conclusão e a cobertura de 2025 ainda não estão declaradas neste checkpoint.
