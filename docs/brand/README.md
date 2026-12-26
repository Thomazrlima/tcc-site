# HALFTIME — Manual de marca v1.0

**Design aprovado: proposta 04, 26/12/2026.** Marca de inteligência de mercado no futebol, voltada à triagem de talentos e ao apoio à análise de contratação. A assinatura contém uma trajetória laranja, sugerindo o movimento de um passe ou deslocamento, e o nome *halftime* em lettering inclinado. A marca comunica ação e análise, sem prometer acerto ou sucesso financeiro.

## Assinatura

![Logo principal](../../dist/assets/brand/halftime-lockup.svg)

A composição original aprovada foi criada como imagem; os contornos foram rastreados em vetor com simplificação subpixel e duas cores planas. O lettering é parte do desenho, **não** deve ser recomposto com uma fonte. Preservar a inclinação, o movimento da seta, o ponto inicial e o ponto laranja do i. A trajetória e o nome formam uma única assinatura. Não esticar, girar, reaplicar efeitos, trocar a fonte ou inverter apenas partes da marca.

| Arquivo | Uso |
|---|---|
| `halftime-lockup.svg` | Logo principal em superfícies claras, com texto Ink e símbolo laranja |
| `halftime-lockup-dark.svg` | Logo de uso na interface escura, com texto Chalk |
| `halftime-lockup-mono.svg` / `halftime-lockup-white.svg` | Reprodução monocromática quando cores não estiverem disponíveis |
| `halftime-mark.svg` | Símbolo isolado para espaços restritos |
| `halftime-mark-dark.svg` | Ícone quadrado de aplicação, fundo Ink |
| `halftime-icon-16/32/48/180/192/512.png` | Favicon, ícone móvel, exportação e materiais digitais |

**Área de proteção:** usar a altura do ponto inicial da seta como unidade X (aproximadamente 0,20 × a altura do logo); manter ao menos 1X em torno da assinatura em peças livres, sem bordas, textos, fotos ou logotipos adjacentes. No cabeçalho compacto, garantir ao menos 4 px de respiro interno, mantendo as dimensões intrínsecas. **Tamanho mínimo:** assinatura horizontal 118 CSS px de largura em interfaces de uso contínuo; acima de 150 px preferencialmente em desktop. Para espaços menores, utilizar apenas o símbolo. O favicon deve permanecer identificável em 16 e 32 px.

## Paleta

| Token | Hex | Papel |
|---|---|---|
| Ink | `#17191D` | Marca, navegação escura, texto em fundo claro |
| Trajectory | `#F04421` | Logo, barra ativa, detalhe de marca |
| Action | `#FF714F` | Ação primária, foco e seleção em fundo escuro |
| Chalk | `#F9F7F3` | Texto principal em fundo escuro; base clara |
| Dark | `#111318` | Fundo da aplicação |
| Surface | `#1A1E25` | Cards / painéis |
| Divider | `#38424F` | Limites, linhas e divisores |
| Muted | `#A9B6C8` | Texto secundário |
| Data | `#89B7F5` | Métricas, barras e informações neutras |
| Positive | `#A9D99A` | Mercado abaixo da estimativa / status favorável, não economia garantida |
| Negative | `#FF9D9D` | Mercado acima da estimativa / sinal adverso |
| Warning | `#E6BD8B` | Cobertura parcial, atenção |
| Pitch | `#285846` / `#30654F` | Faixas do campo tático |

O laranja não indica necessariamente desempenho ruim. Verde e vermelho semânticos são reservados à direção da diferença de valor, acompanhados de texto e sinal. Não representar dados ausentes em vermelho, verde ou zero. Em fundos claros laranja de marca tem contraste de 3,53:1 contra Chalk; para texto pequeno adotar vermelho escuro `#BC3217` (5,44:1). Em Ink, laranja de ação tem 6,48:1. Chalk/Ink: 16,45:1. Muted/Surface aproximado superior a 8:1. Evitar combinações de baixo contraste e testar estados de foco.

## Tipografia e composição

- **Display / cabeçalhos:** DM Sans Bold (700), com espaçamento ligeiramente fechado.
- **Interface:** Inter Regular (400) e Bold (700); números tabulares. Nunca redesenhar o logo usando essas fontes.
- **Escala de tela:** títulos 29–42 px fluidos; títulos de seção 21–24 px; textos e botões 13–16 px; metadados em escala secundária de 10–12 px com alto contraste. A hierarquia de informações deve continuar legível e permitir zoom.
- **Ritmo:** grade de 4/8 px, superfícies com raio aproximado de 12 px, bordas discretas. A marca aparece como assinatura, sem competir com escudos, retratos, números e informações.
- **Fluxos:** campo de formação como entrada principal; mercado com filtros compactos em desktop e seletores acessíveis; perfil com recorte temporal e posição; comparação com colunas e unidades equivalentes; fonte e método acessíveis.
- **Gráficos:** título deve indicar medida e temporada; legenda identifica origem e unidade. Azul neutro para desempenho observado; não usar a cor da marca para inferir habilidade. Escudos e logos das divisões são identidades de terceiros, não parte do Halftime.

## Tom de voz e uso acadêmico

Texto direto, sem promessas. Usar “valor de mercado”, “valor estimado”, “mercado abaixo/acima da estimativa”, “encaixe exploratório”, “dados parciais” e “não disponível”. Não chamar o valor estimado de preço de contratação ou economia garantida. Perfil e comparação indicam temporada, jogos, minutos e fonte. Um índice não equivale a uma recomendação definitiva.

## Aplicação e arquivos

A folha `dist/halftime.css` contém os tokens e aplicação oficial. `dist/index.html` registra os ícones SVG e PNG e a assinatura para fundo escuro. `dist/assets/brand/` mantém os ativos e licenças SIL OFL das fontes. O [manual em PDF](Halftime-Manual-de-Marca.pdf) apresenta as variantes, proporções, paleta, tipografia e exemplos de interface. As alterações de marca não modificam a base ou a metodologia.

Criação: conceito visual aprovado pelo autor; vetor obtido dos contornos da proposta gerada. Nome e identidade têm caráter de projeto acadêmico; não foi realizada busca formal de registro de marca.
