# Relatório Técnico — Clima Seguro

## 1. Resumo

O Clima Seguro é um protótipo de comunicação preventiva para segurados.
O sistema analisa previsões meteorológicas antes que um possível sinistro ocorra.

O protótipo usa agentes especializados para separar coleta, análise, decisão e comunicação.
O envio de SMS, WhatsApp e e-mail é somente uma simulação.

## 2. Objetivo

O sistema transforma dados meteorológicos em orientações preventivas.
Cada orientação considera a cidade, a cobertura e o evento identificado.

A solução demonstra o fluxo completo pedido pelo Desafio 5.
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

Os cenários controlados permitem uma apresentação previsível.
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

## 8. Simulação do envio

O operador seleciona SMS, WhatsApp ou e-mail depois da geração das mensagens.
O sistema cria uma operação simulada sem chamar provedores externos.

O histórico registra o identificador, a data, o cliente, o canal, o destinatário mascarado e o status.
A interface informa que nenhuma mensagem real foi enviada.

## 9. Tecnologias

- Python organiza o fluxo e as regras.
- Streamlit fornece a interface.
- Open-Meteo fornece dados meteorológicos.
- Gemini gera as mensagens.
- Pydantic valida entradas e saídas.
- Tenacity adiciona novas tentativas para erros temporários.
- Docker fornece um ambiente reproduzível.
- GitHub Actions executa os testes.

## 10. Interface e demonstração

A interface usa um tema claro e responsivo.
O operador escolhe a fonte, o período da previsão e os clientes.

O modo ao vivo demonstra a integração externa.
O modo de demonstração garante exemplos para todos os eventos principais.

Cada resultado mostra os indicadores, a regra, os agentes e as mensagens.
Os indicadores separam riscos baixos, médios e altos.
O histórico mostra os envios simulados da sessão.

## 11. Qualidade e segurança

Os testes cobrem regras, cenários, períodos, mensagens, envio simulado, interface e pacote de entrega.
O cliente meteorológico usa timeout, novas tentativas e validação estrutural.

A interface mascara os telefones.
Os logs usam o identificador numérico do cliente.

As credenciais ficam em variáveis de ambiente.
O arquivo `.env` não faz parte do repositório.

## 12. Limites

As regras são adequadas para uma demonstração educacional.
Uma seguradora precisa aprovar as regras antes de um uso real.

A previsão cobre de 2 a 7 dias civis. Os dias mais distantes possuem maior incerteza.
O sistema não possui integração com canais reais.

## 13. Execução

1. Crie um ambiente virtual com Python 3.11 ou superior.
2. Instale os pacotes de `requirements.txt`.
3. Copie `.env.example` para `.env`.
4. Adicione `GOOGLE_API_KEY` para usar o Gemini.
5. Execute `python -m streamlit run app.py`.

## 14. Conclusão

O protótipo atende ao fluxo pedido pelo Desafio 5.
Ele consulta dados externos, identifica eventos, aplica regras, gera comunicações e simula o envio.

Os cenários controlados tornam a apresentação previsível.
A arquitetura de agentes mantém responsabilidades claras e facilita futuras mudanças.
