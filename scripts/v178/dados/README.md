# Dados da V178

Duas correções de cálculo (zero observado e bolas longas do goleiro), a decisão do autor sobre o goleiro (gols evitados divide o peso com a % de defesas da FotMob, da classificação ou do perfil no mesmo recorte, inclusive em quem só tem o total da competição; sem o dado, fica com o peso inteiro e a janela avisa) e as funções de apresentação. Dados e listas por jogador ficam só no tcc-dados.

| Arquivo | Para quê |
|---|---|
| `aplicar.py` | Liga as correções ao motor, recalcula, confere e atualiza o manifesto. Pode repetir. |
| `corrigir.py` | Refaz percentis e notas a partir das fontes; para se não reproduzir o que estava publicado |
| `extrair.mjs` | Roda o código do motor sem navegador e salva índice, encaixes e jogadores |
| `comparar.py` | Antes e depois por jogador, goleiros e top 10 do Sport |
| `artigo.py` | Refaz os números do artigo que dependem da nota |
| `propostas.py`, `propostas-goleiro.py` | Medem mudanças de método, sem aplicar |
| `nota.py` | Fórmula da nota, reescrita e conferida contra o motor |
| `pe.py`, `test-apresentacao.mjs` | Pé dominante; testes das funções de tela |

    python3 scripts/v178/dados/aplicar.py --fontes CAMINHO/tcc/reproducao/halftime-v104
    node scripts/build-motor.mjs --fichas
