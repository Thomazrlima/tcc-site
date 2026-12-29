# Glossário da interface

Vale para tela, tooltip, `aria-label`, exportação e metodologia. Chaves, ids e nomes de arquivo no código não mudam. Na dúvida, seguimos o termo do artigo.

## Termos

| Use | Significado | Não use |
|---|---|---|
| **Nota** | Resultado de 0 a 100 | score, pontuação |
| **Nota geral** | Média das notas válidas por função e destino (2026) | score geral |
| **Encaixe** | Nota do jogador para uma função em um clube | score de encaixe |
| **Índice ofensivo** | Medida de 2025: assistências, gols e continuidade | nota geral, score |
| **Jogador** | A pessoa, na interface | atleta |
| **Recorte** | Um jogador em uma liga e temporada, com sua exposição | registro, linha |
| **Valor de mercado** | Avaliação publicada e datada | preço, avaliação observada |
| **Projeção** | Próxima avaliação esperada até jun/27 | estimativa, previsão |
| **Diferença projetada** | Projeção menos valor de mercado | lucro, economia |
| **Orçamento** | Limite de valor de mercado escolhido pela pessoa | teto |
| **Filtros** | Escolhas de busca | critérios |
| **Perfil de jogo** | Indicadores coletivos do clube | estilo de jogo, perfil do clube |
| **Remover** | Tirar da vaga ou da comparação | retirar |

## Diferenças mantidas de propósito

- **Nota geral × encaixe × índice ofensivo**: três contas diferentes. Nunca troque uma pela outra nem compare os números.
- **Atleta**: fica em amostras estatísticas ("29 atletas não usados no treino") e em "recorte atleta–liga", a unidade do estudo.
- **Registro**: linha de uma fonte externa (súmula, cadastro, afastamento), não o recorte.
- **Função × setor**: função é a posição específica (Volante). Setor é o grupo (Goleiro, Defesa, Meio-campo, Ataque), mostrado quando não há função confirmada. O artigo chama o setor de "macroposição".
- **Posição observada × cadastro de posição**: a primeira vem das escalações; a segunda, do perfil da fonte.
- **Chances criadas (FotMob) × passes para finalização (ESPN) × passes-chave (API-Football)**: definições de provedores diferentes.
- **Conversão de finalizações × conversão de chutes não bloqueados**: o denominador muda.
- **Chutes sofridos/enfrentados**: ação do adversário. A ação do próprio jogador é "finalização".
- **Critérios**: fica em regra de estudo ("critérios acadêmicos").

## Métricas

Finalizações; Chutes no alvo (contagem); Precisão das finalizações (%); Bolas longas certas; Dribles certos; Afastamentos (não "cortes"); Saídas aéreas; Ações fora do gol; Grandes chances; Taxa de defesas; Jogos sem sofrer gols; Acerto de passes (%), que não é "Passes certos" (contagem).

Abreviações só em coluna estreita: Assist., Min., Def., % defesas.

## Formatos

| Item | Regra | Exemplo |
|---|---|---|
| Número | ponto de milhar, vírgula decimal, até 2 casas | 1.370 · 88,9 kg |
| Nota | sempre 2 casas | 67,32 |
| Moeda | euro, com espaço | € 300.000 · € 75 mil |
| Data | dd/mm/aaaa; mês abreviado em minúscula | 26/05/2026 · jul/2026 |
| Taxa | espaço antes da barra | 3,7 /90 |
| Por partida | por extenso | 15,3 /jogo |
| Percentual | sem espaço; nunca após valor ausente | 75,51% |
| Percentil na tela | “melhor que N%”; “mais que N%” quando ter mais não é ser melhor | melhor que 98% |
| Número ausente | travessão, nunca zero | — |
| Texto ausente | "Não disponível" | |
| Sem evidência para nota | "Sem nota" | |
| País | em português | Brasil |
| Liga | nome · país (fora do Brasil), nunca o código | Primera A · Colômbia |
| Clube | nome curto na tela, nome completo no tooltip e na exportação | Sport CR |
