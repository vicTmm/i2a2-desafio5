# Relatório Técnico — Clima Seguro

## 1. Resumo

O Clima Seguro é uma plataforma de comunicação preventiva e inteligência meteorológica para seguradoras.
O sistema monitora previsões climáticas com antecedência e aciona comunicações preventivas para mitigar riscos de sinistros patrimoniais e veiculares.

A solução adota uma arquitetura baseada em quatro agentes especializados, desacoplando a coleta de dados, a detecção de eventos severos, a aplicação determinística de regras de negócio e a geração assistida por IA de mensagens multicanal.
A experiência do usuário organiza-se em duas visões dedicadas: a visão Operação (para a equipe da seguradora) e o Portal do Segurado (para o cliente final). O despacho para SMS, WhatsApp e E-mail opera em modo simulado e auditável.

## 2. Objetivo

Transformar previsões meteorológicas complexas em orientações práticas e personalizadas de proteção para os segurados, reduzindo a sinistralidade e aumentando a percepção de valor do seguro.

A solução cumpre integralmente os requisitos funcionais e não funcionais estabelecidos para o Desafio 5, operando com dados meteorológicos reais (Open-Meteo API) e cenários climáticos controlados para homologação e auditoria.

## 3. Arquitetura e Fluxo de Agentes

O pipeline de inteligência meteorológica e tomada de decisão é composto por quatro agentes especializados:

1. **Agente Meteorológico:** Coleta a previsão climática para o horizonte selecionado (2, 3, 5 ou 7 dias) a partir de coordenadas geográficas precisas.
2. **Agente de Eventos:** Processa a série temporal meteorológica e detecta fenômenos críticos (chuva intensa, rajadas de vento, tempestades e granizo).
3. **Agente de Risco:** Executa o motor determinístico de regras de negócio (`risk_engine.py`), comparando valores previstos com os limiares de cada cobertura ativa.
4. **Agente de Comunicação:** Redige mensagens preventivas personalizadas para SMS, WhatsApp e E-mail através do Google Gemini (ou fallback local).

Fluxo operacional do pipeline:

```text
Segurado Cadastrado
  -> Coleta Meteorológica (Open-Meteo API / Cenário de Teste)
  -> Detecção de Eventos Severos (Precipitação, Vento, Códigos WMO)
  -> Matriz Determinística de Regras de Cobertura
  -> Geração de Mensagens Contextualizadas (Gemini / Contingência)
  -> Auditoria e Simulação de Despacho Operacional
```

## 4. Agentes Especializados

### 4.1. Agente Meteorológico

No modo ao vivo, o agente conecta-se à API Open-Meteo via HTTPS com parâmetros georreferenciados (latitude e longitude), evitando ambiguidades toponímicas.
No modo de simulação, carrega cenários pré-configurados com identificação explícita de dados de teste na interface.

### 4.2. Agente de Eventos

Analisa códigos meteorológicos WMO (*World Meteorological Organization*), volume de precipitação acumulada diária e rajadas máximas de vento.
Gera uma estrutura normalizada de eventos com data, tipo e severidade.

### 4.3. Agente de Risco (Motor Determinístico)

A decisão de notificação e a classificação do risco (**Baixo**, **Médio**, **Alto**) são 100% determinísticas e calculadas via código Python (`risk_engine.py`).
O modelo de linguagem (LLM) não toma decisões operacionais nem altera limiares de acionamento, garantindo total previsibilidade, conformidade e auditabilidade jurídica.

### 4.4. Agente de Comunicação

Utiliza o modelo Google Gemini para a redação contextualizada e humanizada das mensagens preventivas.
Em caso de indisponibilidade de conexão ou ausência de chave de API, ativa automaticamente o gerador local de contingência com templates pré-validados.

## 5. Design System e Interface do Usuário

A interface foi redesenhada seguindo os padrões do **Shadcn UI (Preset Zinc / Slate)**, priorizando clareza, sobriedade corporativa, contraste WCAG AA/AAA e eliminação total de emojis informais.

### 5.1. Visão 1: Operação (Administrador)

Projetada para a equipe técnica e operacional da seguradora:
- **Barra de Telemetria:** Monitora o status da conexão da API Open-Meteo, total de clientes monitorados e ambiente de execução.
- **Painel de Controle de Parâmetros:** Alternância entre previsão ao vivo e cenários controlados, controle deslizante de horizonte temporal (com alertas de incerteza para 5 e 7 dias) e filtros por cidade e cobertura.
- **Painel de Resultados e KPIs:** Métricas consolidadas (Total Analisados, Risco Alto, Risco Médio, Risco Baixo, Notificações Recomendadas e Erros).
- **Matriz Auditável de Decisão:** Tabela comparativa exibindo Variável Meteorológica, Valor Previsto, Operador de Comparação ($\ge, <, \in$), Limiar da Regra, Cobertura e Status do Gatilho.
- **Central de Comunicações Multicanal:** Visualização segregada de SMS (com contador e validação do limite de 160 caracteres), WhatsApp e E-mail.
- **Despacho em Lote e Histórico Auditável:** Disparo unitário ou em lote de simulações com geração de código de rastreio (`SIM-XXXX`) e registro de data/hora, canal e destinatário mascarado.

### 5.2. Visão 2: Portal do Segurado

Projetada exclusivamente para a experiência do segurado:
- **Card de Destaque Semântico:** Identifica de forma clara e tranquilizadora a situação na localidade do cliente (Condições Estáveis, Atenção Preventiva ou Alerta Crítico).
- **Indicadores Climatológicos Locais:** Precipitação máxima esperada, rajadas de vento e horizonte da previsão.
- **Avaliação de Risco e Impacto no Bem Segurado:** Parecer meteorológico contextualizado com recomendações específicas para o patrimônio coberto (Automóvel, Residência ou Empresa).
- **Resumo da Apólice e Assistência 24h:** Dados cadastrais mascarados, confirmação de apólice ativa e canal de suporte.
- **Segregação de Funções:** Total remoção de controles de despacho, simulações técnicas ou dados operacionais da visão do segurado.

## 6. Regras de Negócio por Cobertura

As regras determinísticas de acionamento estão estruturadas conforme a sensibilidade de cada cobertura:

| Seguro | Risco Médio | Risco Alto |
| :--- | :--- | :--- |
| **Automóvel** | $\ge 5{,}0\text{ mm}$ de chuva ou vento $\ge 30{,}0\text{ km/h}$ | $\ge 10{,}0\text{ mm}$, vento $\ge 40{,}0\text{ km/h}$ ou Granizo |
| **Residencial** | $\ge 15{,}0\text{ mm}$ de chuva ou vento $\ge 40{,}0\text{ km/h}$ | $\ge 30{,}0\text{ mm}$ ou vento $\ge 60{,}0\text{ km/h}$ |
| **Empresarial** | $\ge 10{,}0\text{ mm}$ de chuva ou vento $\ge 35{,}0\text{ km/h}$ | $\ge 20{,}0\text{ mm}$ ou vento $\ge 50{,}0\text{ km/h}$ |

- A ocorrência de tempestades severas (códigos WMO 95, 96, 99) eleva o risco para, no mínimo, nível Médio.
- Apólices combinadas avaliam e herdam cumulativamente as regras de todas as suas coberturas.

## 7. Segurança, Privacidade e LGPD

- **Minimização de Dados para LLM:** O nome do cliente, telefone e e-mail nunca são enviados ao provedor de IA externo (Gemini). O LLM recebe apenas localidade, tipo de cobertura e severidade climática. O cabeçalho personalizado é composto localmente no servidor.
- **Mascaramento de Dados Sensíveis:** Telefones (`(11) 9****-1234`) e e-mails (`a***@email.com`) são mascarados em toda a interface e nos logs de histórico.
- **Credenciais Seguras:** Chaves de API e segredos de ambiente são carregados via `.env` e explicitamente excluídos do controle de versão (`.gitignore`) e do pacote de entrega.

## 8. Qualidade e Testes Automatizados

A suíte de testes automatizados (`unittest`) cobre:
- Validação determinística do motor de regras de cobertura.
- Parsing e resiliência a falhas/timeouts da API Open-Meteo.
- Geração de mensagens locais e validação de limites de caracteres do SMS.
- Renderização de interface Streamlit para ambas as visões (Operação e Segurado).
- Integridade do pacote de entrega e exclusão de arquivos sensíveis.

## 9. Conclusão

O projeto Clima Seguro entrega uma solução completa, modular e pronta para demonstração executiva.
A arquitetura atende com rigor aos objetivos do Desafio 5, combinando a precisão de regras determinísticas de negócio com a versatilidade de agentes inteligentes e uma interface moderna, acessível e auditável.
