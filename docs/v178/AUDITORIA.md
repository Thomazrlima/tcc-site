# Auditoria de consistência e funcionamento — V178

28/12/2026, sobre a V177 (`/home/claude/baseline`), em Chromium local: todas as abas, ficha, diálogos, estados vazios, falhas de rede e temporadas 2026, 2025 e históricas.

## Defeitos funcionais

Reproduzidos na V177. Os marcados com ✔ têm correção exata em `scripts/v178/correcoes-sugeridas.json`, testada em uma cópia com o motor refeito. **Ela não faz parte de `trocas.json`**: aplicar é decisão do motor.

### Graves

**B1. Ligas somem ao consultar temporada antiga ✔**
Passos: no Campo tático, escolha 2020, abra Filtros, feche e volte para 2026. A lista cai de 369 para 181 jogadores (5 de 10 ligas). Recarregar a página em 2025 e voltar para 2026 dá o mesmo resultado.
Causa: `readFilters()` grava só as ligas habilitadas na temporada; `restoreFilters()` e `persist()` tornam a perda permanente.
Correção: guardar todas as marcadas; `q()` já ignora as indisponíveis. Na cópia: volta com 10 ligas e 369 jogadores.

**B2. A exportação traz outra nota ✔**
Passos: Jogadores, 2025, Exportar lista. A tela mostra 86,90 para o primeiro da lista e o CSV traz 91.21.
Causa: `$('export').onclick` usa `r.fit` (índice sem ajuste por liga); a tela usa `r.calibrated.score`.
No mesmo arquivo: falta a coluna de clube, o decimal vem com ponto e temporadas antigas saem como "liga 2025".
Correção: exportar a nota exibida e o tipo dela, clube e vírgula decimal. **Muda o cabeçalho**: `score` vira `nota` e entram `clube` e `tipo_nota`.
Pendente: a coluna `recorte` ainda traz texto em inglês vindo dos dados.

### Médios

**B3. A faixa etária não volta atrás ✔** Escolha Sub-23 e depois "Idade dos critérios": continuam 92 jogadores, com idade 15–22. `marketAge.onchange` sobrescreve os limites e não guarda os anteriores.

**B4. Busca de 2025 depende de acento ✔** "Pelé" acha 1 jogador, "Pele" acha 0; "José" acha 8, "Jose" acha 2. `rank.mjs` e `goalkeeperRows()` comparam só com `toLowerCase()`. A temporada 2026 e as anteriores a 2025 já ignoram acento.

**B5. Falha do motor não tem segunda tentativa.** Com `engine-v177.mjs` bloqueado, aparece "Falha ao carregar. Atualize a página…" e nada mais responde. O shell só recorre ao fallback quando falha `engine-data-v154.json.gz`; a promessa rejeitada fica guardada. Sugestão: tentar o fallback também na falha de `import()`, limpar a promessa e oferecer um botão de nova tentativa.

**B6. Filtros aceitam valor inválido ✔** Minutos −5 e idade vazia são aceitos ("0–29 anos · ≥-5 min").

**B7. O endereço não acompanha a navegação.** Abrir `?view=players` e ir a Clubes mantém `?view=players`; recarregar volta para Jogadores e o botão Voltar do navegador sai do site. Sugestão: `history.pushState` ao navegar e ouvir `popstate`. `?view=` com board, players, clubs, compare e sources funciona; valor desconhecido abre o Campo tático.

### Leves

- **B8 ✔** O erro do filtro ("Selecione pelo menos uma competição.") continua lá ao reabrir o diálogo.
- **B9** Ao voltar da ficha, o foco do teclado cai no início da página.
- **B10** "Limpar simulação" e "Buscar do zero" executam a mesma função. A troca iguala o nome; o ideal é remover um dos botões.
- **B11** Três clubes aparecem com dois ids cada na lista: Brasil de Pelotas, CSA e Sampaio Corrêa.
- **B12** Os pesos personalizados não mudam a ordem de 2026, só a de 2025. A troca deixa isso claro no rótulo; pode valer esconder o controle em 2026.

### Só por leitura do código

`openProfile()` sai sem mensagem quando não há histórico nem registro, o que deixaria "Carregando histórico do jogador…" na tela. Não consegui reproduzir.

### Sem defeito encontrado

Ordenações do Campo tático (encaixe, nota geral, menor valor, diferença projetada), limite de três na comparação, comparação após recarregar, limpeza ao trocar de temporada, troca rápida de temporadas, orçamento em vários formatos, busca do shell igual à do motor em 11 consultas, queda do arquivo de histórico e de um pacote inicial.

## Inconsistências de texto

`scripts/v178/trocas.json` corrige as seguintes:

- **Rótulo errado:** "Passes certos 84,1%" era acerto de passes; "Defesas" e "Chutes no alvo" davam nome a percentuais.
- **Nome repetido ou trocado:** score/nota, atleta/jogador, preço/valor de mercado, teto/orçamento, critérios/filtros, lucro/diferença projetada, estilo/perfil de jogo e seis métricas com dois ou três nomes.
- **Em inglês ou em código:** "Brazil", "BRA2", "COL1-C", "dated valuation, frozen 2026-07-06", nomes de campo.
- **Formato:** "88.9 kg", datas ISO e "€75 mil" nos gráficos, "—%" sem dado, eixo com marcas repetidas ("0 0 1 1 1"), "1 atletas", "defensor" em minúscula.
- **Defasado:** a aba Dados citava a auditoria da V172, e um texto de ajuda falava em "recorte 2025" com a tela em 2026.
- **Acessibilidade:** fechar filtros e o botão de jogador já selecionado não tinham nome.

`metodologia-v120.html` foi atualizada no próprio arquivo: versão, termos no trecho atual e 3.013/3.140 projeções (96,0%), onde constavam os números da V132 no presente. Não foi preciso criar uma página nova.

## Como aplicar

> **Aplicado.** `trocas.json` e `correcoes-sugeridas.json` já estão nas fontes da V178: `src/motor/` (motor e cópias `-v178` dos módulos) e `dist/index.html`. Os módulos antigos em `dist/` não mudaram, porque a V177 ainda é refeita deles. As entradas de `app-v177.mjs` foram ajustadas ao motor V178. As prévias saem de `scripts/v178/gerar-previas.py`. O restante desta seção é registro.

```bash
python3 scripts/v178/aplicar-trocas.py --raiz PASTA_DO_MOTOR --so app-v177.mjs --mapa app-v177.mjs=motor.mjs
python3 scripts/v178/aplicar-trocas.py --raiz dist --so index.html --so percentile-readout-v174.mjs --so profile-technical-v177.mjs --so club-fit.mjs
python3 -m unittest scripts/v178/test_aplicar_trocas.py
```

- O motor passa a importar `./rotulos-v178.mjs`, novo em `dist/`.
- As entradas de `app-v177.mjs` e `engine-fallback-src-v177.mjs` são iguais. Com fonte única, aplique só as do app.
- Se mudar os módulos no lugar for indesejado (versões antigas também os usam), copie-os para nomes `-v178`.

### Prévias do shell que precisam ser regeradas

Todas: Campo tático, Jogadores, Clubes, Dados, diálogo de filtros e índice de busca. O HTML pronto guarda, por exemplo, "Score geral" (5 vezes no Campo tático, 51 em Jogadores, 552 na busca), "Scores" e "V172" em Dados e "defensor"/"meio-campista" na busca. Sem isso, o texto antigo aparece primeiro e muda quando o motor assume. Clubes muda só no texto do seletor e nos setores; regenere junto.

O código do shell tem textos próprios, fora de `trocas.json`. Em `src/motor/shell.js`:

| Hoje | Trocar por |
|---|---|
| `rs.length+' atletas'` | contagem com "jogador"/"jogadores" |
| Nenhum jogador atende aos critérios. | Nenhum jogador atende aos filtros. |
| Confira os critérios. | Confira os filtros. |
| Informe um teto válido… | Informe um orçamento válido… |
| Carregando critérios e dados completos… | Carregando filtros e dados completos… |
| Carregando seus critérios. | Carregando seus filtros. |

## Verificação

- `montar-copia.py` refaz `engine-v177.mjs` e `engine-fallback-v177.mjs` byte a byte a partir das fontes; a cópia testada usa a mesma receita.
- Cópia com `trocas.json`: motor carrega sem erro de página; os 57 números da aba Dados são iguais (3.552, 3.140, 3.013, 2.511, 2.309).
- Exportação com filtros abertos, V177 × cópia: 3.030 linhas de 2026, 2.447 de 2025 e 2.572 de 2024. Só muda a coluna de função, de "defensor" para "Defesa" e equivalentes. A exportação não traz a projeção; ela foi conferida só pelos totais.
- Nenhum texto trocado é usado em comparação, chave ou busca no código (verificação pela árvore sintática).
- Sem rolagem horizontal em 320, 390 e 1366 px em Campo tático, Jogadores, Dados e ficha.
- "Ajustar critérios" → "Ajustar filtros" entrou depois dessa rodada: a contagem foi conferida, a tela não.
- Na cópia com as correções, reproduzi B1, B2, B3, B4, B6 e B8 corrigidos. Os KPIs não foram medidos nessa cópia.

## Decisões do autor

1. **Bolívia na metodologia.** A seção V152 diz que ela "permanece fora da extensão do modelo"; a seção financeira diz que a extensão foi ajustada, e o site mostra 119 projeções em 127 valores. Qual vale?
2. **Aba "Afastamentos".** A palavra também nomeia a métrica defensiva. "Lesões" seria mais claro, mas mais estreito que a fonte.
3. **"Macroposição".** Mantida nos textos de método; "setor" seria mais simples, mas o artigo usa macroposição.
4. **"Score" nas seções históricas da metodologia**, na fórmula "score linha" e no README: mantidos por registrarem versões anteriores.
5. **"Extremos" no elenco oficial do Sport.** É o termo da fonte; no resto do site é "Ponta".
6. **"Titularidade" × "continuidade".** É a mesma conta (titularidades ÷ jogos) com dois nomes. Mantidos, porque o segundo é componente do índice.
