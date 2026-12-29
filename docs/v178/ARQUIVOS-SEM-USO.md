# Arquivos sem uso pela V177

Levantamento de 28/12/2026 sobre o site montado (`/home/claude/baseline`). **Nada foi apagado.**

| Grupo | Arquivos | MB |
|---|---:|---:|
| Motores antigos (engine*) | 42 | 43.8 |
| Apps antigos (app*) | 72 | 16.3 |
| Dados .json/.gz | 44 | 10.0 |
| Shells antigos (shell*) | 28 | 5.3 |
| Outros módulos .mjs | 38 | 0.7 |
| Páginas .html | 16 | 0.2 |
| Folhas .css | 5 | 0.1 |
| **Total sem uso** | **245** | **76.5** |

O site inteiro tem 3410 arquivos e 255.7 MB. Do total sem uso, 83 arquivos (50.6 MB) estão no `tcc-dados`.

## Como foi provado

1. **Referência no código.** Partindo de `index.html`, segui todo nome de arquivo citado em HTML, CSS, JS e JSON: shell, motor, fallback e páginas ainda ligadas (metodologia, competições, calibração). Pasta citada no código conta inteira como usada.
2. **Nome montado na hora.** 41 arquivos cujo nome começa por um prefixo presente no código em uso ficaram fora da lista, porque a leitura não decide. Trate-os como usados.
3. **Fontes do motor.** 95 módulos que o navegador não pede, mas que geram o motor (`engine-fallback-src-v177.mjs`, `app-v177.mjs` e seus imports), também ficaram fora.
4. **Confronto com pedidos reais.** Percorri todas as abas, ficha, diálogos e as temporadas 2026, 2025 e 2023: 191 arquivos locais distintos foram pedidos e nenhum está na lista.

## Limites

- Prova que o site não usa os arquivos; não prova que ninguém os abre por link antigo. O README aponta para `qa-responsive-v108.html`, e as páginas `.html` podem ter sido citadas no artigo.
- Os scripts de `scripts/` e `docs/` não entraram na busca. Confira-os antes de remover algum arquivo de dados.
- Navegadores com a página da V177 aberta usam a V177; ao publicar a V178, mantenha a V177 inteira por um ciclo.
- O mapa vale para a V177. Refaça quando o motor V178 estiver montado.

## Lista: parte pública (162)

`app-v100.mjs`, `app-v101.mjs`, `app-v102.mjs`, `app-v103.mjs`, `app-v104.mjs`, `app-v105.mjs`, `app-v106.mjs`, `app-v107.mjs`, `app-v108.mjs`, `app-v109.mjs`, `app-v110.mjs`, `app-v111.mjs`, `app-v112.mjs`, `app-v113.mjs`, `app-v114.mjs`, `app-v115.mjs`, `app-v116.mjs`, `app-v117.mjs`, `app-v119.mjs`, `app-v122.mjs`, `app-v123.mjs`, `app-v124.mjs`, `app-v125.mjs`, `app-v126.mjs`, `app-v127.mjs`, `app-v128.mjs`, `app-v129.mjs`, `app-v130.mjs`, `app-v131.mjs`, `app-v132.mjs`, `app-v133.mjs`, `app-v134.mjs`, `app-v135.mjs`, `app-v136.mjs`, `app-v137.mjs`, `app-v139.mjs`, `app-v140.mjs`, `app-v141.mjs`, `app-v142.mjs`, `app-v143.mjs`, `app-v144.mjs`, `app-v145.mjs`, `app-v146.mjs`, `app-v147.mjs`, `app-v148.mjs`, `app-v149.mjs`, `app-v150.mjs`, `app-v151.mjs`, `app-v152.mjs`, `app-v153.mjs`, `app-v155.mjs`, `app-v157.mjs`, `app-v158.mjs`, `app-v159.mjs`, `app-v160.mjs`, `app-v161.mjs`, `app-v162.mjs`, `app-v163.mjs`, `app-v164.mjs`, `app-v165.mjs`, `app-v166.mjs`, `app-v168.mjs`, `app-v170.mjs`, `app-v171.mjs`, `app-v172.mjs`, `app-v173.mjs`, `app-v174.mjs`, `app-v175.mjs`, `app-v97.mjs`, `app-v98.mjs`, `app-v99.mjs`, `app.mjs`, `calibracao-v100.html`, `calibracao-v101.html`, `calibracao-v102.html`, `calibracao-v103.html`, `calibracao-v104.html`, `calibracao-v106.html`, `calibracao-v99.html`, `calibracao.html`, `career-series-v108.mjs`, `career-series.mjs`, `display-name-patches-v110.json`, `display-name-patches-v112.json`, `display-name-patches-v113.json`, `display-name-patches-v114.json`, `fotmob-evidence-v102.json`, `fotmob-ranking-v108.mjs`, `fotmob-ranking-v126.mjs`, `fotmob-ranking-v145.mjs`, `fotmob-ranking-v147.mjs`, `fotmob-ranking-v148.mjs`, `fotmob-ranking-v150.mjs`, `fotmob-role-lab-v104.html`, `fotmob-role-lab-v104.json`, `fotmob-role-lab-v104.mjs`, `global-role-score-v102.json`, `halftime-layout-v96.css`, `halftime-layout.css`, `historical-cbf-clubs-v117.json`, `historical-cbf-clubs-v117.mjs`, `historical-overlays-v117.mjs`, `historical-overlays.mjs`, `keeper-card-v171.mjs`, `keeper-fm-v171-data.mjs`, `latam-v116.mjs`, `latam-v119.mjs`, `latam-v99.html`, `latam-v99.mjs`, `latam.html`, `latam.mjs`, `lower-bra3-01-v110.json`, `lower-bra3-02-v110.json`, `lower-bra4-01-v110.json`, `lower-bra4-02-v110.json`, `lower-bra4-03-v110.json`, `lower-bra4-04-v110.json`, `lower-bra4-05-v110.json`, `percentile-readout-v174.css`, `photo-patches-v111.json`, `photo-patches-v112.json`, `photo-patches-v113.json`, `photo-patches-v114.json`, `profile-refactor-v107.css`, `profile-technical-v107.mjs`, `profile-technical-v108.mjs`, `profile-technical-v110.mjs`, `profile-technical-v133.mjs`, `profile-technical-v143.mjs`, `profile-technical-v144.mjs`, `profile-technical-v161.mjs`, `profile-technical-v162.mjs`, `profile-technical-with-historical.mjs`, `qa-responsive-v108.html`, `research-2027-h1-market-fallback-v122.json`, `research-2027-h1-market-fallback-v123.json`, `research-projection-v122.mjs`, `research-projection-v123.mjs`, `research-projection.mjs`, `score-contexto-v102.css`, `score-contexto-v102.html`, `score-contexto-v102.mjs`, `score-contexto-v103.html`, `score-contexto-v103.mjs`, `score-contexto-v104.html`, `score-contexto-v104.mjs`, `score-identity-overlay-v124.json`, `score-identity-overlay-v125.json`, `score-identity-v128-01.json`, `score-identity-v128-02.json`, `score-identity-v128-03.json`, `score-identity-v128-04.json`, `score-identity-v128-05.json`, `score-identity-v128-06.json`, `score-identity-v128-07.json`, `score-identity-v128-08.json`, `score-identity-v128-09.json`, `score-identity-v128-10.json`, `score-identity-v128-11.json`, `score-identity-v128-12.json`, `season-general-v139.mjs`, `short-score-v147.mjs`

## Lista: parte privada

Os 83 nomes ficam em `tcc-dados/docs/v178/arquivos-sem-uso.txt`.
