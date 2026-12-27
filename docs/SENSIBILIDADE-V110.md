# Auditoria de diferenciação por clube (V110)
Foram testados 143 clubes de destino, cinco funções e dois orçamentos (300 mil e 3 milhões de euros), idade 18–35 e exposição mínima de 900 minutos. Para cada par, foi usada a interseção dos atletas pontuáveis nos dois destinos, excluídos os atletas vinculados a qualquer um dos clubes. Apenas pares com pelo menos dez atletas comuns foram computados. As métricas são diagnósticos de sensibilidade, e não objetivos de treinamento: um mesmo jogador pode legitimamente liderar em dois contextos.

- 88.795 pares função/orçamento/destino; 2.266 (2,55%) com top 10 na mesma sequência e 58.913 (66,35%) com líder igual.
- €300 mil: 38.030 pares, 1.906 (5,01%) sequência igual, 31.244 (82,16%) líder igual.
- €3 milhões: 50.765 pares, 360 (0,71%) sequência igual, 27.669 (54,51%) líder igual.
- Para goleiros até €3 milhões, o líder é igual em 1.129/1.129 pares da mesma liga e 8.991/9.024 pares interliga. A ordenação muda, mas o perfil discriminante ainda é fraco nas primeiras posições. Ponta-esquerda tem alta sobreposição da lista mesmo com mudanças na liderança (mediana 10 jogadores em comum). Zagueiros apresentam maior diversificação de top 10 (mediana 8 em comum).
- O score usa pesos e contexto de equipe, mas os sinais de produtividade comuns dominam, especialmente nos grupos com universo restrito. A associação dos rankings por Spearman permanece alta.

Próxima etapa: testar necessidade por dimensão, ajuste de força relativa e multiplicador do clube por função frente a uma linha de base neutra e à versão vigente. Calibrar com split temporal e atleta, usar erros futuros/intervalos e não otimizar apenas diferença de lista. A validação temporal de 2026 já foi vista, não é holdout cego. Os scripts e JSON são anexos reprodutíveis; as 88.795 comparações compartilham atletas e clubes e NÃO são observações independentes para inferência.
