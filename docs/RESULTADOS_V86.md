# V86 — proposta de maior influência do contexto do clube

Em resposta à solicitação de maior peso do clube, testa-se uma família de sensibilidade definida antes de observar resultados. Para cada métrica, b é seu peso sob eixos iguais e w é o peso normalizado do score atual. O peso alternativo é proporcional a b × (w/b)^λ, normalizado para soma 1. λ=0 elimina o contexto; λ=1 reproduz o atual; λ=2 e 4 intensificam proporcionalmente as diferenças entre eixos, sem trocar métricas, liga, orçamento ou dados. Isso trata explicitamente a influência das necessidades observadas do clube e do titular, sem estabelecer novos pesos de liga universais.

Fixaram-se 82 clubes, nove funções, orçamento €3 milhões, candidatos externos a ambos os clubes, mesma idade e minutos, critérios essenciais e cobertura ≥70% em todas as intensidades. Há 3.321 pares por função; a lista potencial de cada par é mantida igual. O percentual abaixo é a frequência com que o primeiro candidato difere entre os dois clubes.

| Função | Sem contexto λ=0 | Atual λ=1 | Proposta λ=2 | Alta λ=4 |
|---|---:|---:|---:|---:|
| Centroavante | 0% | 52,8% | 65,3% | 74,9% |
| Ponta esquerda | 0% | 0,1% | 15,7% | 34,6% |
| Ponta direita | 0% | 5,8% | 48,0% | 69,3% |
| Meia central | 0% | 31,0% | 43,8% | 48,8% |
| Volante | 0% | 1,0% | 1,1% | 14,8% |
| Zagueiro | 0% | 0,6% | 21,9% | 62,5% |
| Lateral esquerdo | 0% | 1,1% | 1,2% | 13,8% |
| Lateral direito | 0% | 0,0% | 7,2% | 35,8% |
| Goleiro | 0% | 1,3% | 22,9% | 38,7% |

A hipótese λ=2 responde à intenção de tornar o contexto mais influente com moderação, mas o resultado apenas quantifica a alteração da decisão, não comprova eficácia desportiva. λ=4 altera 62,3% dos primeiros candidatos de ponta direita frente ao método atual; poderia amplificar ruído dos perfis. Não se recomenda escolher λ pela maior diversidade, pois diversidade não é objetivo preditivo. Proposta de pesquisa e de produto: λ=2 como política exploratória explícita sujeita a validação prospectiva ou avaliação de especialistas, mantendo o score atual em produção até existir evidência suficiente. O parâmetro não deve ser exposto como ajuste obrigatório ao usuário. Não se criam novas estimativas monetárias, tampouco se chama uma escolha normativa de resultado aprendido. A variação de λ não resolve os fatores das ligas; esse componente tem auditoria separada V82.

Reprodução: scripts/audit-context-weight-sensitivity-v86.mjs, docs/context-weight-sensitivity-v86.json. Resultados condicionados à cobertura de microestatísticas e escopos observados; nenhum teste sobre 2026 foi usado para escolher λ com base em desfecho futuro.
