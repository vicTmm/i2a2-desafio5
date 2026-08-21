# Desafio 5 - Ferramenta Inteligente para Comunicação Proativa com o Segurado

Este repositório contém a solução do Desafio 5, cujo objetivo é desenvolver um protótipo baseado em Inteligência Artificial para realizar comunicação proativa com segurados a partir da análise de condições climáticas.

O projeto foi construído utilizando uma arquitetura baseada em Agentes Especialistas (Meteorologista, Analista de Risco e Comunicador) orquestrados em Python utilizando a API oficial `google-genai` e **Saídas Estruturadas (Pydantic)**. O projeto busca dados climáticos (via **Open-Meteo API**) e gera mensagens de prevenção. A interface foi construída com **Streamlit**.

## 🏗️ Arquitetura do Sistema

Abaixo a modelagem do fluxo de decisão adotada, visando resiliência e processamento autônomo (LLMs agentic flow):

```mermaid
graph TD
    A[app.py / Streamlit UI] -->|Inicia Análise| B[Orquestrador]
    B -->|Busca coordenadas| C[WeatherTool]
    C -->|API Externa| D((Open-Meteo API))
    D -.->|Clima atual e Previsão| C
    C -->|Contexto| E[Agente 1: Meteorologista]
    E -->|Relatório| F[Agente 2: Analista de Risco]
    
    %% Configuração de saída estruturada
    F -->|Schema JSON| G{Risco Detectado?}
    G -->|Sim| H[Agente 3: Comunicador]
    G -->|Não| I[Finaliza]
    
    H -->|Mensagem Preventiva| J[Log / Streamlit Output]
    I -->|Nenhuma ação| J
```

## 🛠️ Tecnologias e Boas Práticas Implementadas
- **Resiliência de Rede:** Utilização do `tenacity` para tentativas (retries) com backoff exponencial caso a API do Google caia.
- **Saídas Estruturadas JSON:** O Agente de Risco obedece um schema do Pydantic garantindo que a saída será sempre computável pelo backend `{"notificar": bool, "motivo": str}`.
- **Isolamento de Credenciais:** As chaves nunca sobem para o GitHub, utilizando o `.env` e variáveis de sistema via `python-dotenv`.
- **Tratamento Profissional de Logs:** Uso da biblioteca `logging` que salva os pensamentos dos agentes e os erros de retentativa em `app.log`.
- **Dockerização:** A aplicação possui um `Dockerfile`, pronta para ser executada em qualquer nuvem ou máquina sem conflito de versão (adotando Python 3.11-slim).

## 🚀 Como Executar

### Opção 1: Via Docker (Recomendado)
Para garantir que não haja conflitos de versão do Python:
```bash
docker build -t seguro-proativo .
docker run -p 8501:8501 --env-file .env seguro-proativo
```

### Opção 2: Local (Python)
1. Crie o arquivo `.env` na raiz do projeto contendo a variável: `GOOGLE_API_KEY=sua_chave_aqui`
2. Crie e ative o ambiente virtual: `python -m venv venv`
3. Instale as dependências: `pip install -r requirements.txt`
4. Rode a interface: `streamlit run app.py`

## 📝 Licença
Este projeto está licenciado sob a licença MIT - veja o arquivo LICENSE para detalhes.