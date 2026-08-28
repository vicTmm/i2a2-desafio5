# Clima Seguro

[![Testes](https://github.com/vicTmm/i2a2-desafio5/actions/workflows/tests.yml/badge.svg)](https://github.com/vicTmm/i2a2-desafio5/actions/workflows/tests.yml)

Repositório público: https://github.com/vicTmm/i2a2-desafio5

O Clima Seguro identifica riscos climáticos para clientes de uma seguradora.
O sistema usa quatro agentes especializados e regras explícitas para calcular o risco.

O Gemini redige o alerta, mas não participa da decisão.
Se a chave da API não existir, o sistema cria uma mensagem local.

A interface identifica a origem de cada texto como `Gemini`, `modelo local` ou
`modelo local (contingência de validação)`. Para demonstrar o requisito de IA
Generativa, execute a apresentação com uma chave válida e confirme a indicação
`Texto: Gemini` no resultado.

## Fluxo

```text
Cliente
  ↓
Agente meteorológico → Open-Meteo ou cenário controlado
  ↓
Agente de eventos → chuva, vento, tempestade e granizo
  ↓
Agente de risco → regras por cobertura
  ↓
Agente de comunicação → Gemini ou modelo local
  ↓
SMS, WhatsApp e e-mail simulados
```

```mermaid
flowchart LR
    A[Open-Meteo ou cenário] --> B[Agente meteorológico]
    B --> C[Agente de eventos]
    C --> D[Agente de risco]
    D -->|risco baixo| E[Encerramento sem mensagem]
    D -->|risco médio ou alto| F[Agente de comunicação]
    F --> G[Validação de segurança]
    G -->|aprovada| H[Envio simulado]
    G -->|reprovada| I[Template seguro de contingência]
    I --> H
```

O protótipo não envia mensagens reais.
A interface identifica todos os alertas como simulações.

## Modos de análise

O modo `Previsão atual` consulta a previsão atual da cidade com a Open-Meteo.
Esse modo demonstra a integração com uma API pública.
O usuário seleciona um horizonte de 2, 3, 5 ou 7 dias.
O horizonte padrão é de 3 dias.

O modo `Simulação` usa dados controlados.
Esse modo permite demonstrar chuva intensa, granizo, vento forte e tempo seguro.

A interface identifica os cenários controlados como dados simulados.

## Regras iniciais

| Seguro | Risco médio | Risco alto |
|---|---|---|
| Automóvel | 5 mm de chuva ou vento de 30 km/h | 10 mm, vento de 40 km/h ou granizo |
| Residencial | 15 mm de chuva ou vento de 40 km/h | 30 mm ou vento de 60 km/h |
| Empresarial | 10 mm de chuva ou vento de 35 km/h | 20 mm ou vento de 50 km/h |

Uma tempestade produz, no mínimo, risco médio.
As regras ficam em `risk_engine.py` e podem mudar conforme a política da seguradora.
Os limites são carregados de `data/risk_rules.json`, sem necessidade de alterar o motor.
Cada decisão apresenta cobertura, valor previsto, limite aplicado e nível resultante.

## Pré-requisitos

- Python 3.11 ou superior.
- `pip` disponível no terminal.
- Acesso à internet para usar a previsão atual.

## Instalação

1. Clone o repositório:

   ```bash
   git clone https://github.com/vicTmm/i2a2-desafio5.git
   cd i2a2-desafio5
   ```

2. Crie um ambiente virtual:

   ```bash
   python -m venv .venv
   ```

3. Ative o ambiente virtual no Windows:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   No Linux ou macOS, use este comando:

   ```bash
   source .venv/bin/activate
   ```

4. Instale as dependências:

   ```bash
   python -m pip install -r requirements.txt
   ```

   Para reproduzir exatamente as versões validadas durante o desenvolvimento:

   ```bash
   python -m pip install -r requirements.txt -c constraints.txt
   ```

5. Copie `.env.example` para `.env`.

6. Adicione `GOOGLE_API_KEY` ao arquivo `.env` para usar o Gemini.

   Esta chave é opcional. Sem a chave, o sistema gera as mensagens com o modelo local.

## Execução

1. Ative o ambiente virtual.

2. Inicie a aplicação:

   ```bash
   python -m streamlit run app.py
   ```

3. Abra `http://localhost:8501` no navegador.

4. Selecione `Simulação` para demonstrar os cenários controlados.

5. Depois da análise, selecione os canais e use `Simular envio`.

6. Para demonstrar tratamento de erros, marque `Demonstrar falha controlada no primeiro canal`.

7. Exporte o histórico em CSV ao final da simulação.

O histórico registra a operação simulada. O sistema não envia mensagens reais.

## Testes

Execute os testes com este comando:

```bash
python -m unittest discover -v
```

## Entregáveis

O relatório editável fica em `docs/RELATORIO_TECNICO.md`.
O relatório PDF fica em `dist/Relatorio_Tecnico_Clima_Seguro.pdf`.
O código compactado fica em `dist/clima-seguro-codigo-fonte.zip`.

Gere novamente os dois arquivos antes da entrega:

```bash
pip install -r requirements-dev.txt
python scripts/generate_report.py
python scripts/build_delivery.py
```

## Docker

Crie e inicie o contêiner:

```bash
docker build -t clima-seguro .
docker run --rm -p 8501:8501 --env-file .env clima-seguro
```

## Estrutura

- `app.py`: interface Streamlit.
- `crew_orchestrator.py`: fluxo de análise e geração do alerta.
- `agents/specialized_agents.py`: quatro agentes especializados.
- `domain.py`: modelos de entrada e saída.
- `risk_engine.py`: regras determinísticas.
- `tools/weather_tool.py`: cliente da Open-Meteo.
- `tools/scenario_tool.py`: cenários controlados para demonstração.
- `tests/`: testes unitários.

## Privacidade

A base local contém somente clientes fictícios para demonstração.
A aplicação não usa dados pessoais reais.
A interface mascara os telefones.
O sistema não envia nomes ou telefones ao Gemini.
Os logs usam somente o identificador numérico do cliente.

## Limites do protótipo

- As regras precisam de aprovação atuarial antes do uso em produção.
- A previsão cobre de 2 a 7 dias civis.
- Os dias mais distantes possuem maior incerteza meteorológica.
- O projeto não possui integração com SMS ou WhatsApp.
- A base de clientes é um arquivo JSON local.

## Licença

Este projeto está licenciado sob a licença MIT. Consulte o arquivo [LICENSE](LICENSE).
