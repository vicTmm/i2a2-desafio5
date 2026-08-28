# ADR 0002: Adiar orquestração com LangGraph

- Status: aceito
- Data: 28/08/2026

## Contexto

O pipeline atual possui caminhos condicionais simples e quatro responsabilidades bem
separadas. Migrar apenas para exibir um framework aumentaria dependências e complexidade
sem resolver uma limitação atual do MVP.

## Decisão

Manter a orquestração Python atual. LangGraph será reconsiderado se o produto passar a
necessitar de ciclos reais de revisão pelo modelo, retomada de estado, aprovação humana
persistente ou diversos caminhos de recuperação.

## Consequências

- O protótipo permanece simples de executar e explicar.
- A arquitetura não finge autonomia que ainda não implementa.
- Uma evolução futura deverá preservar as validações determinísticas já existentes.
