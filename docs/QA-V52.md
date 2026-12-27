# V52 nomes comerciais
139 clubes do catálogo receberam nome comercial curto por ID e nome registrado. Os nomes completos continuam nos metadados e título acessível. Seletores e cartões usam a apresentação curta, sem alterar a base esportiva. Layout impõe uma linha na área clube+escudo com min-width:0 e reticências, inclusive nas regras móveis.

Teste unitário: SC Corinthians, Sport CR, CR Flamengo, CR Vasco da Gama; 139 IDs. Prévia em navegador: Sport CR no seletor, Yuri Alberto com SC Corinthians e nome registrado disponível no título; estilo calculado nowrap + ellipsis. Teste local multi-viewport preparado (scripts/test-club-display-v52.cjs) mas não executado porque o binário Chromium local está ausente. Não se declara verificação em todas as larguras.
