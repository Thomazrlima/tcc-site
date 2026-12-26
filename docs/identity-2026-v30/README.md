# V30 — cobertura adicional 2026 (26/12/2026)

O cruzamento V29 foi preservado. Nesta versão, foram reconciliados outros 139 IDs CBF, 71 deles titulares anteriormente sem retrato. Todas as 139 URLs adicionais responderam HTTP 200, retornaram arquivo de imagem válido e hashes distintos. Isto comprova a disponibilidade no momento do teste, não licença para republicação nem garantia futura. Não se baixam as fotos para o site; ele referencia as URLs.

## Fontes
- CBF: fichas oficiais de atleta consultadas individualmente pelo ID em 2026, com nome completo e nascimento; 81 confirmadas, incluindo 52 sem correspondência externa. A evidência de cada consulta consta de cbf-profiles.json.
- Salimt, snapshot fixado em commit 62ca05786a63f65ebf1220eaa8de6a4ef29abf69: https://github.com/salimt/football-datasets/blob/62ca05786a63f65ebf1220eaa8de6a4ef29abf69/datalake/transfermarkt/player_profiles/player_profiles.csv
- Dcaribou, coleção congelada em julho 2026: https://github.com/dcaribou/transfermarkt-datasets ; arquivo https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/players.csv.gz
- Evidência de nome/posição do XI de uma partida e números da súmula, preservada da V28; histórico de súmulas CBF e clubes 2020–25 da V29.
Os dois retratos provêm da mesma origem editorial Transfermarkt; não constituem duas confirmações independentes da data de nascimento. A CBF é a fonte independente.

## Regras
1. 67 novos vínculos por nome civil literal ou trecho truncado com confirmação do alias e clube atual/histórico.
2. 34 por clube, nome/alcunha composta ou três tokens de nome civil. 9 por nome composto único observado na escalação e nome civil corroborado ou alias exato no registro CBF e ambos os snapshots.
3. 29 por data de nascimento oficial CBF exata e nome civil/alias corroborado, rejeitando DOB conflitante. Uma única chave Transfermarkt para cada CBF; não se contam os perfis sem vínculo como reconciliações externas.
4. A chave TM externa só é promovida a chave canônica do TCC quando já existe no cadastro do próprio TCC. Não se inventa histórico, preço, assistência ou posição atual.
5. As URLs de fonte e os metadados validados foram preservados nos arquivos JSON, com hashes dos bytes das fotos (não as fotos) e do insumo tabular; a base original não foi substituída. As fichas oficiais sem vínculo permanecem metadados CBF, não novos vínculos externos.
6. Atualização no navegador preserva candidatos simulados e enriquece apenas titulares/suplentes originais com chave CBF.

| Métrica | V29 | V30 |
|---|---:|---:|
| Identidades externas reconciliadas | 907 | 1046 |
| Relações atleta–clube com identidade e foto | 1008/1815 | 1151/1815 |
| Titulares com URL | 301/440 | 372/440 |
| Relações vinculadas ao cadastro TCC | 717 | 783 |

Restam 68 titulares sem URL; 664 relações sem vínculo externo; 1032 sem TCC. As posições de 440 titulares seguem provenientes de uma partida observada. Não há validação nova de microestatísticas, notas ou projeções econômicas de 2026.
