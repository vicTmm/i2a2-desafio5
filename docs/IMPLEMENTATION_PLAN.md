# Plano de implementação

Este plano consolida a auditoria do projeto atual e a comparação com o repositório de referência.

## Concluído nesta etapa

- [x] Externalizar os limites de risco em `data/risk_rules.json`.
- [x] Registrar evidências auditáveis: cobertura, indicador, valor observado, operador e limite.
- [x] Exibir as evidências da classificação na aplicação.
- [x] Validar mensagens quanto a limite do SMS, conteúdo, simulação, orientação prática e promessas indevidas.
- [x] Usar mensagem segura de contingência quando o Gemini falhar ou sua resposta for reprovada.
- [x] Identificar claramente a origem da mensagem: Gemini ou modelo local.
- [x] Simular falhas controladas de notificação e registrar seus motivos.
- [x] Resumir entregas e falhas simuladas e exportar o histórico em CSV.
- [x] Acrescentar apólice fictícia e canal preferencial ao perfil do cliente.
- [x] Mostrar fonte, estado e horário da consulta meteorológica.
- [x] Ampliar testes para Gemini, validação, timeout e falha de notificação.
- [x] Adicionar badge do CI, diagrama Mermaid e roteiro de demonstração ao README.
- [x] Fixar as versões diretas validadas em `constraints.txt`.
- [x] Registrar decisões arquiteturais sobre IA, regras e LangGraph.
- [x] Atualizar e verificar visualmente o relatório PDF.
- [x] Regenerar o ZIP com os novos arquivos e sem credenciais.

## Trabalho visual em paralelo

- [ ] Reorganizar a interface em visões “Operação” e “Segurado”.
- [ ] Criar estados visuais consistentes de vazio, carregamento, erro e sucesso.
- [ ] Produzir capturas ou GIF final para o README após o redesign.
- [ ] Revisar responsividade, contraste e acessibilidade.

Responsável sugerido: Antigravity, usando o prompt fornecido durante a implementação.

## Próximas evoluções, após o MVP

- [ ] Persistir histórico de análises e notificações em SQLite ou banco equivalente.
- [ ] Adicionar métricas e logs estruturados com identificadores de correlação.
- [ ] Permitir edição visual das regras, com validação e trilha de auditoria.
- [ ] Adicionar mapa apenas se ele melhorar a demonstração de múltiplas regiões.
- [ ] Modelar incerteza e confiança por dia da previsão.
- [ ] Avaliar deploy público depois de definir plataforma, custos e gestão da chave do Gemini.
- [ ] Avaliar LangGraph somente quando houver ciclos reais de revisão, retomada de estado ou aprovação humana persistente.

## Decisões de escopo

- Integrações reais com SMS, WhatsApp ou e-mail não serão implementadas: o enunciado aceita explicitamente a simulação.
- O modelo generativo não decidirá risco ou elegibilidade; essas decisões permanecem determinísticas.
- A camada visual não deve alterar contratos, regras ou comportamento já testado do backend.
