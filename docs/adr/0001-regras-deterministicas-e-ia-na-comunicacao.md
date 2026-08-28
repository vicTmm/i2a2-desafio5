# ADR 0001: Regras determinísticas e IA restrita à comunicação

- Status: aceito
- Data: 28/08/2026

## Contexto

Uma decisão de risco em seguros precisa ser reproduzível e explicável. Um modelo generativo
é útil para adaptar a linguagem, mas não deve decidir sozinho quem recebe um alerta.

## Decisão

O nível de risco e a elegibilidade serão calculados por regras explícitas carregadas de
`data/risk_rules.json`. O Gemini será usado somente para redigir as mensagens. Cada decisão
registrará os valores observados e os limites aplicados. A saída generativa passará por
verificações determinísticas e será substituída por um texto seguro se for reprovada.

## Consequências

- As decisões são reproduzíveis, testáveis e auditáveis.
- Uma falha da IA não interrompe a demonstração.
- Alterações nos limites exigem validação atuarial antes de uso real.
