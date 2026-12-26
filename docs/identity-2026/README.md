# V29 — reconciliação de identidade histórica (Séries A/B 2026)

A chave CBF do atleta permanece estável entre clubes/temporadas. A vinculação com o cadastro histórico usa a mesma liga, clube e temporada, nomes/alcunhas literais e concordância de jogos, titularidades e minutos. Para nomes abreviados ou de uma palavra exige-se concordância exata de jogos e amostra suficiente; nomes compostos exigem no mínimo 3 jogos e 90 min. Minutos regulamentares e totais CBF podem divergir dos minutos do provedor: tolerância máxima declarada no script. O relacionamento é unívoco; nomes sozinhos não autorizam uma junção. A posição histórica não é inferida como posição atual. A posição atual do XI vem do cruzamento V28 da súmula CBF com a formação publicada de uma partida, e não de uma suposta média tática.

## Fontes e rastreabilidade
- CBF: súmulas e cadastro, dados Série A/B 2020–26 (`league-strength/cbf-ab/player-seasons.csv`, acervo V25).
- Base histórica/API, `dist/historical-rosters/*.json` (manifestos V26–V28); evidência V27 em `season2026-version/identity-evidence.json`.
- Transfermarkt: identificador de perfil e retrato quando vínculo comprovado. Imagens de API-Sports, Transfermarkt, FotMob e Sport (Paulo Paiva/Flickr) são links externos, não novas fotos inventadas. A fonte de cada imagem consta da sobreposição.
- Evidência individual: `identity-evidence-2026.json`, candidaturas recusadas/ambíguas em `identity-rejected-2026.json`; regras e URLs de verificações manuais em `build_crosswalk.py`. Manifesto registra SHA-256. Não se distribuem estes dados brutos na repo pública de código.
- Perotti: CBF 419436, API histórica 78461, Transfermarkt 432959; Chapecoense 2025 (21 aparições, 611 min regulamentares CBF, 602 min base histórica, 4 gols, 0 assistências na fonte histórica); Sport 2026 (37 jogos, 2.886 minutos regulamentares, 15 gols, assistências indisponíveis). A ficha separa fontes e temporadas.

## Resultados auditados
40 clubes; 1.815 relações atleta-clube (1.695 IDs CBF distintos). 2.443 identidades históricas validadas; 905 referentes a atletas de 2026, mais 2 verificações manuais novas (907). 1.008 relações com ID/foto verificável por URL registrada (55,54%); 807 sem este vínculo. 717 relações com cadastro TCC (39,50%), comparado a 435 (23,97%): +282. XI observado 440/440 em 40 clubes; 301/440 slots com URL de foto (68,41%); 139 sem URL. URLs não equivalem a teste HTTP de todos os arquivos. Sport: 11/11 fotos efetivamente carregadas em teste no navegador (390px), 34/49 relações com URL, 25/49 com vínculo TCC (antes 12).
Sem dados de assistência de 2026, usa-se nulo e não zero. A existência do XI não comprova microestatísticas de estilo, nem autoriza avaliação econômica 2026; rankings históricos permanecem datados.
