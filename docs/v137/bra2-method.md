# Série B 2026 — complemento sobre a V136

Integrar apenas second/combined-fragment.json. São 32 candidates e 32 profiles adicionais, sem linhas novas e sem repetição dos 51 anteriores. Nunca substituir o fragmento da V136 por este. Ao usar o carregador de recuperação, atualizar versionamento e validar totais somados (120 candidatos e 74 perfis se este for o único acréscimo). Regenerar pacotes de inicialização correspondentes. Nada em dist foi modificado.

Na pasta serie-b-v135, com os mesmos arquivos de referência descritos no README anterior e dist da V136, executar

    python second/reconcile.py
    python second/recover.py
    TMPDIR="$PWD/runtime" node second/test.cjs

evidence.json registra URL e nascimento verificado por perfil público em 33 casos. William Pottker continuou bloqueado por múltiplos clubes. Os endereços CBF com outras séries na URL servem exclusivamente para conferir o nascimento do ID oficial. Não são usados para métricas de competição. Os 32 aprovados passam pelos filtros do primeiro fragmento, com FotMob 8814/2026, clube primário, jogos e minutos exatos da fonte técnica e pelo menos três indicadores coincidentes. Ver diagnostic-identities.json e metric-decisions.json. Os 89 bloqueados estão em remaining.json (48 clube primário divergente, 19 sem vínculo único, 9 temporada/jogos, 9 vários clubes, 3 seção estatística ausente e 1 coincidências insuficientes). Manter bloqueados enquanto faltar evidência. Não aplicar fragment.json intermediário.

Brandão tem ID CBF 656428, TM 1090830, FotMob 1550696, Ponte Preta 1134/8630. Nascimento 2004-06-25 também confirmado em https://www.cbf.com.br/futebol-brasileiro/atletas/campeonato-brasileiro/serie-d/2026/656428 . CBF 1778 minutos, FotMob 1871 em 27 jogos, 17 indicadores compatíveis, CF 22,9444.
Nicolas Careca já é BRA2|345401|37474 com FotMob 583766/581838. CBF 671 minutos, FotMob 882. Nota provisória 43,7165 em geral e W. O cadastro Centre-Forward não cria evidência técnica CF. O teste invoca rankFotmobV105 com e sem função e confirma CF sem cobertura. Não duplicar nem alterar sua nota. A tela específica relatada pelo usuário não foi reproduzida.

O teste preserva todos os vínculos anteriores, injeta o acréscimo no overlay V129 apenas em memória (inclusive pacotes gzip), mantém a V136 real ativa e abre index.html?view=sources. O total de 316 sobe para 348 em 774, de 314 para 346 em 435 a partir de 600 min e de 258 para 284 em 324 a partir de 900 min.
