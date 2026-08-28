# Relatório Técnico — Clima Seguro

**Desafio 5 — Ferramenta Inteligente para Comunicação Proativa com o Segurado**

**Data:** agosto de 2026

**Grupo:** InsurMinds Seguros

**Integrantes:** Victor Hugo Araujo, João Carlos Mendonça, Adriéli Zacharias e Bruno Veiga

## 1. Resumo

O Clima Seguro consiste em uma solução tecnológica de comunicação preventiva destinada a segurados.
O sistema analisa previsões meteorológicas antes que um possível sinistro ocorra.

A solução emprega agentes especializados para separar as etapas de coleta, análise, decisão e comunicação.
O envio de SMS, WhatsApp e e-mail é somente uma simulação.

## 2. Objetivo

O sistema transforma dados meteorológicos em orientações preventivas.
Cada orientação considera a cidade, a cobertura e o evento identificado.

A solução demonstra o fluxo completo estabelecido nos requisitos do Desafio 5.
Ela não se conecta a sistemas reais de seguradoras.

## 3. Arquitetura

O fluxo possui quatro agentes especializados:

1. O Agente meteorológico obtém uma previsão de 2, 3, 5 ou 7 dias.
2. O Agente de eventos identifica chuva, vento, tempestade e granizo.
3. O Agente de risco aplica regras para cada cobertura.
4. O Agente de comunicação cria mensagens para três canais.

Fluxo resumido:

```text
Cliente
  -> Agente meteorológico
  -> Agente de eventos
  -> Agente de risco
  -> Agente de comunicação
  -> envio simulado
```

Visão dos componentes:

```text
Interface Streamlit
  -> Orquestrador da análise
      -> Fonte meteorológica
          -> Open-Meteo (previsão atual)
          -> Cenários controlados (demonstração)
      -> Agente de eventos
      -> Motor determinístico de risco
      -> Agente de comunicação
          -> Gemini, quando configurado
          -> Gerador local de contingência
      -> Simulador de notificações
          -> SMS | WhatsApp | E-mail
```

O modelo de linguagem fica restrito à redação das mensagens. A classificação do risco e a decisão de recomendar uma comunicação permanecem em regras determinísticas, testáveis e auditáveis.

O orquestrador controla a sequência e registra o resumo de cada etapa.
A interface mostra esses registros para explicar a decisão.

## 4. Agentes

### 4.1. Agente meteorológico

Este agente consulta a Open-Meteo no modo ao vivo.
Ele usa latitude e longitude para evitar ambiguidades de localização.

No modo de demonstração, o agente usa um cenário controlado.
A interface sempre identifica esses dados como simulados.

### 4.2. Agente de eventos

Este agente interpreta códigos meteorológicos, chuva acumulada e vento máximo.
Ele cria uma lista de eventos com data e intensidade.

### 4.3. Agente de risco

Este agente usa regras determinísticas.
O modelo de linguagem não decide quem recebe uma notificação.

Essa separação torna a decisão previsível e auditável.

### 4.4. Agente de comunicação

Este agente usa o Gemini para redigir mensagens quando a chave está disponível.
Se o Gemini falhar, o agente usa mensagens locais de contingência.

O agente produz textos para SMS, WhatsApp e e-mail.
O SMS possui um limite de 160 caracteres.

## 5. Fontes de dados

A Open-Meteo fornece os dados meteorológicos ao vivo.
A consulta solicita temperatura, vento, chuva e códigos meteorológicos.

Os cenários controlados asseguram condições reproduzíveis para fins de avaliação.
As opções são granizo, chuva moderada, chuva intensa, vento moderado, vento forte e tempo seguro.

O usuário seleciona um período de 2, 3, 5 ou 7 dias.
O período padrão é de 3 dias.
Períodos maiores ajudam no planejamento, mas possuem maior incerteza.

## 6. Regras de negócio

### 6.1. Seguro automóvel

- O risco médio começa com 5 mm de chuva ou vento de 30 km/h.
- O risco alto começa com 10 mm de chuva ou vento de 40 km/h.
- A presença de granizo produz risco alto.

### 6.2. Seguro residencial

- O risco médio começa com 15 mm de chuva ou vento de 40 km/h.
- O risco alto começa com 30 mm de chuva ou vento de 60 km/h.

### 6.3. Seguro empresarial

- O risco médio começa com 10 mm de chuva ou vento de 35 km/h.
- O risco alto começa com 20 mm de chuva ou vento de 50 km/h.

Uma tempestade produz, no mínimo, risco médio.
Um seguro combinado recebe as regras de todas as suas coberturas.

## 7. Geração das mensagens

O Gemini recebe a cidade, a cobertura, o nível e o motivo do risco.
O sistema não envia o nome ou o telefone ao Gemini.

Depois da geração, o sistema adiciona o nome localmente aos canais adequados.
Essa abordagem reduz a exposição de dados pessoais.

As mensagens mudam conforme o nível de risco, o perigo e a cobertura.
As orientações diferenciam automóvel, residência, empresa e cobertura combinada.

Exemplo de SMS para seguro automóvel:

> Risco elevado em São Paulo, SP: vento de até 52.0 km/h. Guarde o veículo em local coberto e evite áreas alagáveis.

Exemplo de WhatsApp para seguro automóvel:

> Olá, Cliente Aurora. Identificamos vento de até 52.0 km/h em São Paulo, SP, com possível impacto em seu veículo. Guarde o veículo em local coberto e evite estacionar perto de árvores ou áreas alagáveis. Este é um alerta preventivo simulado.

Exemplo de e-mail para seguro automóvel:

> Assunto: Risco elevado: orientação para Automóvel
>
> Olá, Cliente Aurora. A previsão para São Paulo, SP indica vento de até 52.0 km/h, com possível impacto em seu veículo. Guarde o veículo em local coberto e evite estacionar perto de árvores ou áreas alagáveis. Este é um alerta preventivo simulado.

Exemplo para seguro residencial com chuva intensa:

> Olá, Cliente Horizonte. Há previsão de chuva intensa em Salvador, BA. Verifique calhas, ralos e pontos de entrada de água, retire objetos de áreas externas e evite contato com locais alagados. Este é um alerta preventivo simulado.

Exemplo para seguro empresarial com vento forte:

> Atenção para vento forte em Florianópolis, SC. Proteja fachadas, placas, estoques e equipamentos externos e restrinja o acesso às áreas expostas. Este é um alerta preventivo simulado.

Exemplo de tempo seguro:

> Não foram identificadas condições meteorológicas relevantes para a cobertura analisada. Nenhuma notificação preventiva é recomendada neste momento.

## 8. Simulação do envio

O usuário seleciona SMS, WhatsApp ou e-mail após a geração das mensagens.
O sistema cria uma operação simulada sem chamar provedores externos.

O histórico registra o identificador, a data, o cliente, o canal, o destinatário mascarado e o status.
A interface informa que nenhuma mensagem real foi enviada.
Para demonstrar recuperação operacional, o usuário também pode ativar uma falha controlada em um canal.
O motivo fica registrado e o histórico completo pode ser exportado em CSV.

### 8.1. Evidências demonstráveis na interface

Para fins de avaliação, o fluxo completo pode ser verificado nas seguintes áreas da aplicação:

1. **Nova análise:** seleção da fonte, do horizonte e dos clientes.
2. **Processamento:** indicação das etapas executadas pelos agentes.
3. **Resultado individual:** evento detectado, métricas meteorológicas, nível de risco e justificativa.
4. **Comunicações:** mensagens personalizadas para SMS, WhatsApp e e-mail.
5. **Envio simulado:** seleção dos canais e confirmação explícita de que nenhum provedor externo foi chamado.
6. **Histórico:** protocolo, horário, cliente, canal, destinatário mascarado e situação da simulação.

Essas evidências cobrem o percurso completo desde a obtenção dos dados até a geração e a simulação da comunicação.

## 9. Tecnologias

- Python 3.11 ou superior organiza o fluxo e as regras.
- Streamlit 1.x fornece a interface.
- Open-Meteo fornece dados meteorológicos.
- Google Gen AI 1.x permite usar o Gemini para redigir mensagens quando configurado.
- O gerador local de contingência mantém a demonstração funcional sem o Gemini.
- Pydantic 2.x valida entradas e saídas.
- Tenacity 9.x adiciona novas tentativas para erros temporários.
- Docker fornece um ambiente reproduzível.
- GitHub Actions executa os testes.

## 10. Interface e demonstração

A interface usa um tema claro e responsivo.
O usuário escolhe a fonte, o período da previsão e os clientes.

O modo ao vivo demonstra a integração externa.
O modo de demonstração garante exemplos para todos os eventos principais.

Cada resultado mostra os indicadores, a regra, os agentes e as mensagens.
As evidências da decisão comparam o valor meteorológico previsto ao limite configurado para a cobertura.
Os indicadores separam riscos baixos, médios e altos.
O histórico mostra os envios simulados da sessão.

## 11. Qualidade e segurança

Os testes cobrem regras, cenários, períodos, mensagens, envio simulado, interface e pacote de entrega.
O cliente meteorológico usa timeout, novas tentativas e validação estrutural.

As mensagens passam por verificações determinísticas de tamanho, conteúdo obrigatório,
orientação preventiva e ausência de promessa de cobertura. Uma resposta generativa reprovada
é substituída por uma mensagem local segura e tem sua origem identificada na interface.

A interface mascara os telefones.
Os logs usam o identificador numérico do cliente.

As credenciais ficam em variáveis de ambiente.
O arquivo `.env` não faz parte do repositório.

## 12. Limites

As regras foram definidas para validação conceitual da solução e para demonstração acadêmica.
Uma seguradora precisa aprovar as regras antes de um uso real.

A previsão cobre de 2 a 7 dias civis. Os dias mais distantes possuem maior incerteza.
O sistema não possui integração com canais reais.
O histórico existe somente durante a sessão do Streamlit.
Mapa climático, edição visual de regras e orquestração com LangGraph foram adiados porque
não são necessários para demonstrar o fluxo completo e aumentariam a complexidade do MVP.

## 13. Execução

1. Crie um ambiente virtual com Python 3.11 ou superior.
2. Instale os pacotes de `requirements.txt`.
3. Copie `.env.example` para `.env`.
4. Adicione `GOOGLE_API_KEY` para usar o Gemini.
5. Execute `python -m streamlit run app.py`.

## 14. Referências

- Documentação do Streamlit: https://docs.streamlit.io/
- Documentação da Open-Meteo: https://open-meteo.com/en/docs
- Documentação da API Gemini: https://ai.google.dev/gemini-api/docs
- Documentação do Pydantic: https://docs.pydantic.dev/

## 15. Conclusão

A solução desenvolvida atende ao fluxo estabelecido pelo Desafio 5.
Ele consulta dados externos, identifica eventos, aplica regras, gera comunicações e simula o envio.

Os cenários controlados asseguram a reprodutibilidade da avaliação.
A arquitetura de agentes mantém responsabilidades claras e facilita futuras mudanças.
