# V99 – tradução de desempenho entre ligas e cobertura financeira

## Objetivo e atribuição
Os coeficientes traduzem taxas suavizadas de gols e assistências por 90 minutos para a referência do Brasileirão Série A. Não são pesos financeiros, não demonstram causalidade nem medem força global da competição. Mudança de clube, qualidade dos companheiros, posição, seleção dos transferidos, idade e exposição continuam sendo confundidores.

## Fontes e reprodução
Dois estudos complementares: (1) amostra original TCC e vistas observadas ESPN com ≥90% dos jogos do clube, adicionando dados oficiais AUF de participação e gols 2020–25; 2026 permanece teste retrospectivo, separando coorte estrita e fases parciais; (2) snapshot Transfermarkt via salimt de outubro de 2025, arquivos player_performances.csv e player_profiles.csv, com hashes registrados no JSON. Usar somente 2020–2024 neste segundo teste evita a temporada 2025 ainda parcial. Apertura/Clausura mexicanos são mapeados para ano civil correto; fases regulares distintas são somadas; copas e play-offs são excluídos; dados duplicados são tratados por identificador, competição, temporada e clube, sem inferir zero a partir de lacuna. O perfil de posição é estático, uma limitação. Ambos exigem identidade persistente, no mínimo 450 minutos, sem misturar múltiplas ligas no ano e contextualizam idade, posição e taxa inicial; regressão Ridge, bootstrap agrupado no atleta. Primeiro estudo desenvolvimento até 2025, teste 2026; segundo desenvolvimento 2020–2023, teste 2024.

## Sensibilidade da Argentina
Na amostra original, multiplicador de assistências 1,158 (IC95% 1,058–1,277; 104 transições). No recorte ampliado, 0,999 (IC95% 0,891–1,163; 223). Na amostra independente Transfermarkt, 1,209 (0,965–1,479; 25 transferidos distintos). A divergência evidencia sensibilidade à seleção e à fonte, e não justifica a alegação de que a Argentina é mais forte em assistências. A atualização exploratória no site usa a maior amostra observada, preservando os coeficientes originais no arquivo de reprodução.

## Validação e decisão
No teste estrito de 2026, entre mudanças de liga do núcleo (92 incidências de gols), MAE por 90: fatores anteriores 0,04405; novos 0,04281; sem liga 0,04141. Em assistências (66), 0,04756; 0,04755; 0,04771. Melhora vs. fatores antigos modesta; sem superioridade robusta vs. modelo sem liga. Os pesos atualizados das cinco ligas comparáveis permanecem exploratórios; C/D utilizam fatores de gols independentes CBF, não assistências. Demais fatores estimados, mas não incorporados ao ranking combinado devido ao recorte de fases e baixa evidência em indicadores. No teste independente Transfermarkt (73 transferidos em 2024), MAE gols com/sem liga: 0,09295/0,09124; assistências: 0,07274/0,07840. Bolívia quatro transferidos distintos no desenvolvimento e um no teste, Equador sete e seis, Uruguai oito e dois. Não há suporte para promover esses coeficientes como definitivos.

## Cobertura financeira
Mais 10 vínculos de avaliação real, 9 Uruguai e 1 Série A, sem inferir data ou valor. Uruguai: 343/680 recentes (50,4%); Série A: 691/773 (89,4%), ainda 44 abaixo da meta de 95%; Série B: 526/797, sem nova ligação comprovada. Arquivos individuais de evidência e teste de integração preservados. Projeções não foram recalculadas; mudanças de referência se invalidam pelo filtro da projeção.

## Matriz de estimativas e evidência
| Liga | Gols (IC95%, n) | Assistências (IC95%, n) | Uso |
|---|---|---|---|
| Brasil A | 1.000 (1.000–1.000; 466; ampliado) | 1.000 (1.000–1.000; 444; ampliado) | Exploratório em uso |
| Brasil B | 0.947 (0.873–1.021; 399; ampliado) | 0.893 (0.822–0.958; 396; ampliado) | Exploratório em uso |
| Brasil C | 0.646 (0.528–0.769; 214; CBF) | 1.052 (0.880–1.224; 64; TM) | Gols CBF; assistência em estudo |
| Brasil D | 0.560 (0.440–0.685; 113; CBF) | 1.276 (1.096–1.457; 25; TM) | Gols CBF; assistência em estudo |
| Argentina | 0.937 (0.828–1.068; 270; ampliado) | 0.999 (0.891–1.163; 223; ampliado) | Exploratório em uso |
| México | 1.018 (0.871–1.176; 113; ampliado) | 0.976 (0.822–1.135; 96; ampliado) | Somente estudo |
| Colômbia | 0.935 (0.773–1.113; 84; ampliado) | 0.845 (0.687–1.012; 77; ampliado) | Somente estudo |
| Chile | 0.841 (0.718–0.953; 147; ampliado) | 0.872 (0.761–1.010; 136; ampliado) | Exploratório em uso |
| Peru | 0.742 (0.613–0.917; 66; ampliado) | 0.691 (0.556–0.862; 54; ampliado) | Exploratório em uso |
| Equador | 0.889 (0.763–1.037; 78; ampliado) | 1.103 (0.891–1.362; 7; TM) | Somente estudo |
| Bolívia | 0.973 (0.800–1.230; 4; TM) | 0.896 (0.772–1.015; 4; TM) | Somente estudo |
| Uruguai | 0.815 (0.706–0.965; 73; ampliado) | 0.771 (0.651–0.926; 8; TM) | Somente estudo |
